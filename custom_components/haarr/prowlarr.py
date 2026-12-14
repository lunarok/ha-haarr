"""Prowlarr: public indexers not added yet, active and failing indexers."""

from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Iterable, Mapping
from dataclasses import dataclass, field
from typing import Any

from homeassistant.util import dt as dt_util

from .api import ArrAuthError, ArrError, ProwlarrClient
from .const import (
    CONF_EXCLUDE_ADULT,
    CONF_INCLUDE_SEMI_PRIVATE,
    CONF_LANGUAGES,
    DEFAULT_LANGUAGES,
    LOGGER,
)
from .coordinator import HaarrCoordinator
from .events import (
    EVENT_INDEXER_FAILED,
    EVENT_NEW_PUBLIC_INDEXER,
    added_items,
    async_fire,
)

ADULT_CATEGORIES = range(6000, 7000)


@dataclass(frozen=True, slots=True)
class UnaddedFilter:
    """Which indexer definitions count as "public, not added yet"."""

    languages: tuple[str, ...] = tuple(DEFAULT_LANGUAGES)
    exclude_adult: bool = True
    include_semi_private: bool = False

    @classmethod
    def from_options(cls, options: Mapping[str, Any]) -> UnaddedFilter:
        """Build the filter from config entry options or action data."""
        return cls(
            languages=tuple(
                str(lang).strip().lower()
                for lang in options.get(CONF_LANGUAGES, DEFAULT_LANGUAGES)
                if str(lang).strip()
            ),
            exclude_adult=options.get(CONF_EXCLUDE_ADULT, True),
            include_semi_private=options.get(CONF_INCLUDE_SEMI_PRIVATE, False),
        )


def _category_ids(definition: Mapping[str, Any]) -> Iterable[int]:
    capabilities = definition.get("capabilities") or {}
    for category in capabilities.get("categories") or []:
        if isinstance(category, dict) and isinstance(category.get("id"), int):
            yield category["id"]


def unadded_indexers(
    added: Iterable[Mapping[str, Any]],
    definitions: Iterable[Mapping[str, Any]],
    flt: UnaddedFilter,
) -> list[dict[str, str]]:
    """Return the public indexer definitions not added yet, sorted by name.

    A definition is kept when it is public (or semi-private if asked), absent
    from the added indexers (compared on ``definitionName`` and ``name``), in
    one of the languages, has a site address and, if asked, no adult
    category (6000-6999).
    """
    known = {i.get("definitionName") for i in added} | {i.get("name") for i in added}
    known.discard(None)
    privacies = {"public", "semiPrivate"} if flt.include_semi_private else {"public"}
    result: list[dict[str, str]] = []
    for definition in definitions:
        if definition.get("privacy") not in privacies:
            continue
        if definition.get("definitionName") in known or definition.get("name") in known:
            continue
        language = str(definition.get("language") or "")
        if flt.languages and not language.lower().startswith(flt.languages):
            continue
        urls = [url for url in definition.get("indexerUrls") or [] if url]
        if not urls:
            continue
        if flt.exclude_adult and any(
            cat in ADULT_CATEGORIES for cat in _category_ids(definition)
        ):
            continue
        result.append(
            {
                "name": definition.get("name")
                or definition.get("definitionName")
                or "",
                "url": urls[0],
                "language": language,
                "protocol": str(definition.get("protocol") or ""),
                "privacy": str(definition.get("privacy")),
            }
        )
    result.sort(key=lambda item: item["name"].lower())
    return result


async def async_fetch_unadded(
    client: ProwlarrClient, flt: UnaddedFilter
) -> list[dict[str, str]]:
    """Read Prowlarr and return the filtered list."""
    added, definitions = await asyncio.gather(
        client.async_get_indexers(), client.async_get_indexer_schema()
    )
    return unadded_indexers(added, definitions, flt)


class UnaddedIndexersCoordinator(HaarrCoordinator[list[dict[str, str]]]):
    """Public indexers not added yet (read once a day by default)."""

    client: ProwlarrClient

    async def _async_fetch(self) -> list[dict[str, str]]:
        indexers = await async_fetch_unadded(
            self.client, UnaddedFilter.from_options(self.config_entry.options)
        )
        for item in added_items(self.data, indexers, lambda i: i["name"]):
            async_fire(self.hass, self.config_entry, EVENT_NEW_PUBLIC_INDEXER, item)
        return indexers


def indexer_stats(stats: dict[str, Any]) -> dict[str, Any]:
    """Sum the statistics of every indexer (``/indexerstats``).

    The average response time is weighted by the number of queries.
    """
    per_indexer = [
        {
            "name": item.get("indexerName") or f"#{item.get('indexerId')}",
            "queries": int(item.get("numberOfQueries") or 0),
            "grabs": int(item.get("numberOfGrabs") or 0),
            "failed_queries": int(item.get("numberOfFailedQueries") or 0),
            "failed_grabs": int(item.get("numberOfFailedGrabs") or 0),
            "average_response_time": int(item.get("averageResponseTime") or 0),
        }
        for item in stats.get("indexers") or []
        if isinstance(item, dict)
    ]
    per_indexer.sort(key=lambda item: str(item["name"]).lower())
    queries = sum(item["queries"] for item in per_indexer)
    return {
        "queries": queries,
        "grabs": sum(item["grabs"] for item in per_indexer),
        "failed_queries": sum(item["failed_queries"] for item in per_indexer),
        "failed_grabs": sum(item["failed_grabs"] for item in per_indexer),
        "average_response_time": round(
            sum(i["average_response_time"] * i["queries"] for i in per_indexer)
            / queries
        )
        if queries
        else None,
        "indexers": per_indexer,
    }


def applications(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Return the synchronised applications: name, type and sync level."""
    result = [
        {
            "name": item.get("name"),
            "implementation": item.get("implementationName")
            or item.get("implementation"),
            "sync_level": item.get("syncLevel"),
        }
        for item in items
    ]
    result.sort(key=lambda item: str(item["name"]).lower())
    return result


async def _optional[T](coro: Awaitable[T], default: T) -> T:
    """Return an optional answer, or ``default`` if the application refuses it."""
    try:
        return await coro
    except ArrAuthError:
        raise
    except ArrError as err:
        LOGGER.debug("Optional Prowlarr data not available: %s", err)
        return default


@dataclass(slots=True)
class IndexersData:
    """Added indexers, failing ones, statistics and synchronised applications."""

    indexers: list[dict[str, Any]] = field(default_factory=list)
    failing: list[dict[str, Any]] = field(default_factory=list)
    stats: dict[str, Any] | None = None
    applications: list[dict[str, Any]] | None = None

    def as_diagnostics(self) -> dict[str, Any]:
        """Return a summary without the indexer settings (they hold secrets)."""
        return {
            "indexers": [
                {
                    key: indexer.get(key)
                    for key in ("id", "name", "definitionName", "enable", "privacy")
                }
                for indexer in self.indexers
            ],
            "failing": self.failing,
            "stats": self.stats,
            "applications": self.applications,
        }

    @property
    def active(self) -> int:
        """Return the number of enabled indexers."""
        return sum(1 for indexer in self.indexers if indexer.get("enable"))


def _is_future(value: Any, now: Any) -> bool:
    parsed = dt_util.parse_datetime(value) if isinstance(value, str) else None
    return parsed is not None and dt_util.as_utc(parsed) > now


class IndexersCoordinator(HaarrCoordinator[IndexersData]):
    """Enabled indexers and indexers disabled after failures."""

    client: ProwlarrClient

    async def _async_fetch(self) -> IndexersData:
        indexers, statuses, stats, apps = await asyncio.gather(
            self.client.async_get_indexers(),
            self.client.async_get_indexer_status(),
            _optional(self.client.async_get_indexer_stats(), None),
            _optional(self.client.async_get_applications(), None),
        )
        names = {indexer.get("id"): indexer.get("name") for indexer in indexers}
        now = dt_util.utcnow()
        failing = [
            {
                "name": names.get(status.get("indexerId"))
                or f"#{status.get('indexerId')}",
                "disabled_till": status.get("disabledTill"),
                "most_recent_failure": status.get("mostRecentFailure"),
                "initial_failure": status.get("initialFailure"),
            }
            for status in statuses
            if _is_future(status.get("disabledTill"), now)
        ]
        failing.sort(key=lambda item: str(item["name"]).lower())
        for item in added_items(
            self.data.failing if self.data else None, failing, lambda i: i["name"]
        ):
            async_fire(self.hass, self.config_entry, EVENT_INDEXER_FAILED, item)
        return IndexersData(
            indexers=indexers,
            failing=failing,
            stats=indexer_stats(stats) if stats is not None else None,
            applications=applications(apps) if apps is not None else None,
        )
