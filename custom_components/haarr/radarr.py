"""Radarr: upcoming movie releases, missing movies, queue, movies and calendar."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from typing import Any

from homeassistant.util import dt as dt_util

from .api import RadarrClient
from .const import (
    CONF_HORIZON_DAYS,
    CONF_MAX_ITEMS,
    CONF_UPCOMING_DAYS,
    DEFAULT_HORIZON_DAYS,
    DEFAULT_MAX_ITEMS,
    DEFAULT_UPCOMING_DAYS,
)
from .coordinator import HaarrCoordinator
from .events import EVENT_DOWNLOAD_COMPLETED, async_fire
from .sonarr import optional_dict, optional_list, poster_url, root_folder_space

# Release dates of a Radarr movie, in the order of a movie's life.
RELEASE_TYPES: dict[str, str] = {
    "inCinemas": "cinema",
    "digitalRelease": "digital",
    "physicalRelease": "physical",
}


def _release_day(value: Any) -> date | None:
    """Return the day of a Radarr release date.

    Radarr stores release days at midnight UTC: the UTC day is the release day,
    whatever the time zone of Home Assistant.
    """
    if not isinstance(value, str):
        return None
    parsed = dt_util.parse_datetime(value)
    if parsed is not None:
        return dt_util.as_utc(parsed).date()
    return dt_util.parse_date(value)


@dataclass(frozen=True, slots=True)
class Release:
    """One release of a movie: in cinemas, digital or physical."""

    title: str
    year: int | None
    movie_id: int | None
    release_type: str
    day: date
    has_file: bool
    overview: str
    poster: str | None = None

    @property
    def label(self) -> str:
        """Return ``Title (2026)``."""
        return f"{self.title} ({self.year})" if self.year else self.title

    def as_dict(self) -> dict[str, Any]:
        """Return the release for an attribute or an action response."""
        return {
            "title": self.title,
            "year": self.year,
            "release_type": self.release_type,
            "date": self.day.isoformat(),
            "has_file": self.has_file,
        }


def movie_title(movie: dict[str, Any]) -> str:
    """Return the title of a movie resource."""
    return str(movie.get("title") or movie.get("originalTitle") or "?")


def _year(movie: dict[str, Any]) -> int | None:
    year = movie.get("year")
    return year if isinstance(year, int) and year > 0 else None


def releases_of(movie: dict[str, Any]) -> list[Release]:
    """Return the releases of a movie resource, one per known date."""
    releases = []
    for key, release_type in RELEASE_TYPES.items():
        day = _release_day(movie.get(key))
        if day is None:
            continue
        releases.append(
            Release(
                title=movie_title(movie),
                year=_year(movie),
                movie_id=movie.get("id"),
                release_type=release_type,
                day=day,
                has_file=bool(movie.get("hasFile")),
                overview=str(movie.get("overview") or ""),
                poster=poster_url(movie),
            )
        )
    return releases


def parse_releases(
    movies: list[dict[str, Any]], start: date | None = None, end: date | None = None
) -> list[Release]:
    """Return the releases of the movies between two days, sorted by day."""
    releases = [
        release
        for movie in movies
        for release in releases_of(movie)
        if (start is None or release.day >= start)
        and (end is None or release.day < end)
    ]
    releases.sort(key=lambda r: (r.day, r.title.lower(), r.release_type))
    return releases


def upcoming_movies(
    releases: list[Release], *, details: bool = False
) -> list[dict[str, Any]]:
    """Return one row per movie: its next release, sorted by day.

    With ``details`` (for the card), the poster is added.
    """
    movies: dict[Any, dict[str, Any]] = {}
    for release in releases:
        key = release.movie_id if release.movie_id is not None else release.label
        if key in movies:
            continue
        movies[key] = {
            "title": release.title,
            "year": release.year,
            "release_type": release.release_type,
            "date": release.day.isoformat(),
        }
        if details:
            movies[key]["poster"] = release.poster
    return list(movies.values())


def missing_movies(movies: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Return the monitored movies released but without a file, by title."""
    missing = [
        {"title": movie_title(movie), "year": _year(movie)}
        for movie in movies
        if movie.get("monitored")
        and movie.get("isAvailable")
        and not movie.get("hasFile")
    ]
    missing.sort(key=lambda m: m["title"].lower())
    return missing


def _queue_item(record: dict[str, Any]) -> dict[str, Any]:
    size = record.get("size") or 0
    left = record.get("sizeleft") or 0
    progress = round((size - left) / size * 100, 1) if size else 0.0
    movie = record.get("movie") or {}
    return {
        "movie": movie_title(movie) if movie else None,
        "year": _year(movie),
        "title": record.get("title"),
        "progress": progress,
        "time_left": record.get("timeleft"),
        "estimated_completion": record.get("estimatedCompletionTime"),
        "status": record.get("trackedDownloadState") or record.get("status"),
    }


@dataclass(slots=True)
class MovieLibraryData:
    """Missing movies, queue, movie count and free space."""

    wanted_total: int = 0
    wanted: list[dict[str, Any]] = field(default_factory=list)
    queue_total: int = 0
    queue: list[dict[str, Any]] = field(default_factory=list)
    movies_count: int = 0
    disk_space: list[dict[str, Any]] = field(default_factory=list)
    # Queue record id -> the download, to notice the ones that completed.
    downloads: dict[int, dict[str, Any]] = field(default_factory=dict)

    @property
    def queue_complete(self) -> bool:
        """Return True when every queue record was read (none beyond the page)."""
        return len(self.downloads) >= self.queue_total


class MovieLibraryCoordinator(HaarrCoordinator[MovieLibraryData]):
    """Read the movies, the queue and the free space (15 min)."""

    client: RadarrClient

    async def _async_fetch(self) -> MovieLibraryData:
        max_items = int(
            self.config_entry.options.get(CONF_MAX_ITEMS, DEFAULT_MAX_ITEMS)
        )
        movies, queue, folders, disks = await asyncio.gather(
            self.client.async_get_movies(),
            self.client.async_get_queue(max_items),
            optional_list("root folders", self.client.async_get_root_folders()),
            optional_list("disk space", self.client.async_get_disk_space()),
        )
        records = [r for r in queue.get("records") or [] if isinstance(r, dict)]
        wanted = missing_movies(movies)
        data = MovieLibraryData(
            wanted_total=len(wanted),
            wanted=wanted,
            queue_total=int(queue.get("totalRecords") or len(records)),
            queue=[_queue_item(record) for record in records],
            movies_count=len(movies),
            disk_space=root_folder_space(folders, disks),
            downloads={
                record["id"]: {
                    "movie": _queue_item(record)["movie"],
                    "year": _queue_item(record)["year"],
                    "release": record.get("title"),
                    "movie_id": record.get("movieId"),
                }
                for record in records
                if isinstance(record.get("id"), int)
            },
        )
        await self._async_fire_completed(data)
        return data

    async def _async_fire_completed(self, data: MovieLibraryData) -> None:
        """Fire an event for each download that left the queue and was imported."""
        previous = self.data
        if previous is None or not previous.queue_complete or not data.queue_complete:
            return
        for record_id, download in previous.downloads.items():
            if record_id in data.downloads or download.get("movie_id") is None:
                continue
            movie = await optional_dict(
                self.client.async_get_movie(download["movie_id"])
            )
            if movie.get("hasFile"):
                async_fire(
                    self.hass,
                    self.config_entry,
                    EVENT_DOWNLOAD_COMPLETED,
                    {
                        "movie": download["movie"] or movie_title(movie),
                        "year": download["year"],
                        "release": download["release"],
                    },
                )


@dataclass(slots=True)
class ReleaseCalendarData:
    """Movie releases from today to the horizon."""

    releases: list[Release] = field(default_factory=list)
    upcoming_days: int = DEFAULT_UPCOMING_DAYS

    @property
    def future_releases(self) -> list[Release]:
        """Return the releases from today on."""
        today = dt_util.now().date()
        return [release for release in self.releases if release.day >= today]

    @property
    def movies(self) -> list[dict[str, Any]]:
        """Return the upcoming movies (next release of each)."""
        return upcoming_movies(self.future_releases)

    @property
    def upcoming_releases(self) -> int:
        """Return the releases from today to the end of the period."""
        today = dt_util.now().date()
        end = today + timedelta(days=self.upcoming_days)
        return sum(1 for release in self.releases if today <= release.day < end)

    def as_diagnostics(self) -> dict[str, Any]:
        """Return the data for the diagnostics."""
        return {
            "upcoming_days": self.upcoming_days,
            "releases": [release.as_dict() for release in self.releases],
        }


async def async_fetch_releases(
    client: RadarrClient, start: datetime, end: datetime
) -> list[Release]:
    """Read the releases between two instants (whole days)."""
    movies = await client.async_get_calendar(start, end)
    return parse_releases(movies, start.date(), end.date() + timedelta(days=1))


class ReleaseCalendarCoordinator(HaarrCoordinator[ReleaseCalendarData]):
    """Read the releases from today to the horizon (hourly)."""

    client: RadarrClient

    async def _async_fetch(self) -> ReleaseCalendarData:
        options = self.config_entry.options
        horizon = int(options.get(CONF_HORIZON_DAYS, DEFAULT_HORIZON_DAYS))
        upcoming_days = int(options.get(CONF_UPCOMING_DAYS, DEFAULT_UPCOMING_DAYS))
        start = dt_util.start_of_local_day()
        releases = await async_fetch_releases(
            self.client, start, start + timedelta(days=horizon)
        )
        return ReleaseCalendarData(releases=releases, upcoming_days=upcoming_days)
