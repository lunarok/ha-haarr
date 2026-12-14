"""Sonarr: upcoming series, wanted episodes, queue, series and calendar."""

from __future__ import annotations

import asyncio
from collections.abc import Awaitable
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any

from homeassistant.util import dt as dt_util

from .api import ArrAuthError, ArrError, SonarrClient
from .const import (
    CONF_HORIZON_DAYS,
    CONF_MAX_ITEMS,
    CONF_UPCOMING_DAYS,
    DEFAULT_HORIZON_DAYS,
    DEFAULT_MAX_ITEMS,
    DEFAULT_UPCOMING_DAYS,
    LOGGER,
)
from .coordinator import HaarrCoordinator
from .events import EVENT_DOWNLOAD_COMPLETED, async_fire

# Missing episodes read to group them by series.
WANTED_PAGE_SIZE = 250
DEFAULT_RUNTIME = 30  # minutes, when the series does not say


def episode_code(season: Any, number: Any) -> str:
    """Return ``S01E02``."""
    try:
        return f"S{int(season):02d}E{int(number):02d}"
    except TypeError, ValueError:
        return ""


def poster_url(series: dict[str, Any]) -> str | None:
    """Return the public address of the poster of a series, if Sonarr has one.

    The remote address (TheTVDB artwork) is used: the local one needs the API key.
    """
    for image in series.get("images") or []:
        if isinstance(image, dict) and image.get("coverType") == "poster":
            url = image.get("remoteUrl")
            if isinstance(url, str) and url.startswith("https://"):
                return url
    return None


@dataclass(frozen=True, slots=True)
class Episode:
    """An episode, as used by the sensors, the calendar and the actions."""

    series: str
    series_id: int | None
    code: str
    title: str
    air_date: datetime | None
    runtime: int
    has_file: bool
    overview: str
    poster: str | None = None

    @classmethod
    def from_api(cls, item: dict[str, Any]) -> Episode:
        """Build an episode from a Sonarr episode resource."""
        series = item.get("series") or {}
        air = item.get("airDateUtc")
        return cls(
            series=str(series.get("title") or item.get("seriesTitle") or "?"),
            series_id=item.get("seriesId"),
            code=episode_code(item.get("seasonNumber"), item.get("episodeNumber")),
            title=str(item.get("title") or ""),
            air_date=dt_util.parse_datetime(air) if isinstance(air, str) else None,
            runtime=int(series.get("runtime") or DEFAULT_RUNTIME),
            has_file=bool(item.get("hasFile")),
            overview=str(item.get("overview") or ""),
            poster=poster_url(series),
        )

    @property
    def label(self) -> str:
        """Return ``Series S01E02``."""
        return f"{self.series} {self.code}".strip()

    def as_dict(self) -> dict[str, Any]:
        """Return the episode for an attribute or an action response."""
        return {
            "series": self.series,
            "episode": self.code,
            "title": self.title,
            "air_date": self.air_date.isoformat() if self.air_date else None,
            "has_file": self.has_file,
        }


def parse_episodes(items: list[dict[str, Any]]) -> list[Episode]:
    """Parse and sort episodes by air date."""
    episodes = [Episode.from_api(item) for item in items]
    episodes.sort(key=lambda ep: (ep.air_date is None, ep.air_date or dt_util.utcnow()))
    return episodes


def upcoming_series(
    episodes: list[Episode], *, details: bool = False
) -> list[dict[str, Any]]:
    """Group episodes by series: next episode, its local date, episode count.

    Sorted by the date of the next episode, as the former template did. With
    ``details`` (for the card), the air instant and the poster are added.
    """
    grouped: dict[str, dict[str, Any]] = {}
    for episode in episodes:
        entry = grouped.get(episode.series)
        if entry is None:
            local = dt_util.as_local(episode.air_date) if episode.air_date else None
            grouped[episode.series] = {
                "series": episode.series,
                "next_episode": episode.code,
                "title": episode.title,
                "date": local.date().isoformat() if local else None,
                "episodes": 1,
            }
            if details:
                grouped[episode.series] |= {
                    "air_date": episode.air_date.isoformat()
                    if episode.air_date
                    else None,
                    "poster": episode.poster,
                }
        else:
            entry["episodes"] += 1
    return list(grouped.values())


def wanted_by_series(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Group missing episodes by series, in air date order."""
    grouped: dict[str, dict[str, Any]] = {}
    for episode in parse_episodes(records):
        entry = grouped.setdefault(
            episode.series, {"series": episode.series, "missing": 0, "episodes": []}
        )
        entry["missing"] += 1
        entry["episodes"].append(episode.code)
    return list(grouped.values())


def _queue_item(record: dict[str, Any]) -> dict[str, Any]:
    size = record.get("size") or 0
    left = record.get("sizeleft") or 0
    progress = round((size - left) / size * 100, 1) if size else 0.0
    episode = record.get("episode") or {}
    series = record.get("series") or {}
    return {
        "series": series.get("title"),
        "episode": episode_code(
            episode.get("seasonNumber"), episode.get("episodeNumber")
        ),
        "title": record.get("title"),
        "progress": progress,
        "time_left": record.get("timeleft"),
        "estimated_completion": record.get("estimatedCompletionTime"),
        "status": record.get("trackedDownloadState") or record.get("status"),
    }


def root_folder_space(
    folders: list[dict[str, Any]], disks: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    """Return the free and total space of each root folder, in bytes.

    The total comes from the disk that holds the folder (longest matching path).
    """
    result: list[dict[str, Any]] = []
    for folder in folders:
        path = str(folder.get("path") or "")
        if not path:
            continue
        disk = max(
            (
                d
                for d in disks
                if (mount := str(d.get("path") or ""))
                and (path == mount or path.startswith(mount.rstrip("/") + "/"))
            ),
            key=lambda d: len(str(d.get("path"))),
            default=None,
        )
        free = folder.get("freeSpace")
        if free is None and disk is not None:
            free = disk.get("freeSpace")
        total = disk.get("totalSpace") if disk is not None else None
        result.append(
            {
                "path": path,
                "free": free,
                "total": total,
                "free_percent": round(free / total * 100, 1)
                if isinstance(free, int | float) and total
                else None,
            }
        )
    return result


async def optional_list(
    name: str, coro: Awaitable[list[dict[str, Any]]]
) -> list[dict[str, Any]]:
    """Return an optional list, or nothing if the application refuses it.

    Free space is a bonus for the card: it must never make the entry fail.
    """
    try:
        return await coro
    except ArrAuthError:
        raise
    except ArrError as err:
        LOGGER.debug("Optional %s not available: %s", name, err)
        return []


async def optional_dict(coro: Awaitable[dict[str, Any]]) -> dict[str, Any]:
    """Return an optional object, or an empty one if the application refuses it."""
    try:
        return await coro
    except ArrAuthError:
        raise
    except ArrError as err:
        LOGGER.debug("Optional item not available: %s", err)
        return {}


@dataclass(slots=True)
class LibraryData:
    """Wanted episodes, queue, series count and free space."""

    wanted_total: int = 0
    wanted: list[dict[str, Any]] = field(default_factory=list)
    queue_total: int = 0
    queue: list[dict[str, Any]] = field(default_factory=list)
    series_count: int = 0
    disk_space: list[dict[str, Any]] = field(default_factory=list)
    # Queue record id -> the download, to notice the ones that completed.
    downloads: dict[int, dict[str, Any]] = field(default_factory=dict)

    @property
    def queue_complete(self) -> bool:
        """Return True when every queue record was read (none beyond the page)."""
        return len(self.downloads) >= self.queue_total


def _download(record: dict[str, Any]) -> dict[str, Any]:
    item = _queue_item(record)
    return {
        "series": item["series"],
        "episode": item["episode"],
        "release": item["title"],
        "episode_id": record.get("episodeId"),
    }


class LibraryCoordinator(HaarrCoordinator[LibraryData]):
    """Read the wanted episodes, the queue, the series and the space (15 min)."""

    client: SonarrClient

    async def _async_fetch(self) -> LibraryData:
        max_items = int(
            self.config_entry.options.get(CONF_MAX_ITEMS, DEFAULT_MAX_ITEMS)
        )
        wanted, queue, series, folders, disks = await asyncio.gather(
            self.client.async_get_wanted_missing(WANTED_PAGE_SIZE),
            self.client.async_get_queue(max_items),
            self.client.async_get_series(),
            optional_list("root folders", self.client.async_get_root_folders()),
            optional_list("disk space", self.client.async_get_disk_space()),
        )
        records = [r for r in queue.get("records") or [] if isinstance(r, dict)]
        data = LibraryData(
            wanted_total=int(wanted.get("totalRecords") or 0),
            wanted=wanted_by_series(
                [r for r in wanted.get("records") or [] if isinstance(r, dict)]
            ),
            queue_total=int(queue.get("totalRecords") or len(records)),
            queue=[_queue_item(record) for record in records],
            series_count=len(series),
            disk_space=root_folder_space(folders, disks),
            downloads={
                record["id"]: _download(record)
                for record in records
                if isinstance(record.get("id"), int)
            },
        )
        await self._async_fire_completed(data)
        return data

    async def _async_fire_completed(self, data: LibraryData) -> None:
        """Fire an event for each download that left the queue and was imported."""
        previous = self.data
        if previous is None or not previous.queue_complete or not data.queue_complete:
            return
        for record_id, download in previous.downloads.items():
            if record_id in data.downloads or download.get("episode_id") is None:
                continue
            episode = await optional_dict(
                self.client.async_get_episode(download["episode_id"])
            )
            if episode.get("hasFile"):
                async_fire(
                    self.hass,
                    self.config_entry,
                    EVENT_DOWNLOAD_COMPLETED,
                    {
                        "series": download["series"],
                        "episode": download["episode"],
                        "title": episode.get("title"),
                        "release": download["release"],
                    },
                )


@dataclass(slots=True)
class CalendarData:
    """Episodes airing from now to the horizon."""

    episodes: list[Episode] = field(default_factory=list)
    upcoming_days: int = DEFAULT_UPCOMING_DAYS

    @property
    def future_episodes(self) -> list[Episode]:
        """Return the episodes not finished airing yet."""
        now = dt_util.utcnow()
        return [
            ep
            for ep in self.episodes
            if ep.air_date and ep.air_date + timedelta(minutes=ep.runtime) > now
        ]

    @property
    def series(self) -> list[dict[str, Any]]:
        """Return the upcoming series."""
        return upcoming_series(self.future_episodes)

    @property
    def upcoming_episodes(self) -> int:
        """Return the episodes airing from today to the end of the period."""
        start = dt_util.start_of_local_day()
        end = start + timedelta(days=self.upcoming_days)
        return sum(
            1 for ep in self.episodes if ep.air_date and start <= ep.air_date < end
        )

    def as_diagnostics(self) -> dict[str, Any]:
        """Return the data for the diagnostics."""
        return {
            "upcoming_days": self.upcoming_days,
            "episodes": [episode.as_dict() for episode in self.episodes],
        }


async def async_fetch_episodes(
    client: SonarrClient, start: datetime, end: datetime
) -> list[Episode]:
    """Read the calendar between two instants."""
    return parse_episodes(await client.async_get_calendar(start, end))


class CalendarCoordinator(HaarrCoordinator[CalendarData]):
    """Read the calendar from the start of today to the horizon (hourly)."""

    client: SonarrClient

    async def _async_fetch(self) -> CalendarData:
        options = self.config_entry.options
        horizon = int(options.get(CONF_HORIZON_DAYS, DEFAULT_HORIZON_DAYS))
        upcoming_days = int(options.get(CONF_UPCOMING_DAYS, DEFAULT_UPCOMING_DAYS))
        start = dt_util.start_of_local_day()
        episodes = await async_fetch_episodes(
            self.client, start, dt_util.now() + timedelta(days=horizon)
        )
        return CalendarData(episodes=episodes, upcoming_days=upcoming_days)
