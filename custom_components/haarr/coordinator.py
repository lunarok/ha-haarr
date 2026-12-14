"""Data update coordinators of the HAarr integration."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import TYPE_CHECKING, Any

from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .api import ArrAuthError, ArrClient, ArrError
from .const import (
    CONF_IGNORED_HEALTH_CHECKS,
    CONF_INDEXER_FAILURE_DAYS,
    DEFAULT_IGNORED_HEALTH_CHECKS,
    DEFAULT_INDEXER_FAILURE_DAYS,
    DOMAIN,
    INDEXER_FAILURE_CHECKS,
    LOGGER,
)
from .events import EVENT_HEALTH_ISSUE, added_items, async_fire
from .issues import async_update_health_issues

if TYPE_CHECKING:
    from . import HaarrConfigEntry


class HaarrCoordinator[DataT](DataUpdateCoordinator[DataT]):
    """Base coordinator: maps client errors to Home Assistant errors."""

    config_entry: HaarrConfigEntry

    def __init__(
        self,
        hass: HomeAssistant,
        entry: HaarrConfigEntry,
        client: ArrClient,
        name: str,
        update_interval: timedelta,
    ) -> None:
        """Initialise the coordinator."""
        super().__init__(
            hass,
            LOGGER,
            config_entry=entry,
            name=f"{entry.title} {name}",
            update_interval=update_interval,
        )
        self.client = client

    async def _async_update_data(self) -> DataT:
        """Fetch the data, translating client errors."""
        try:
            return await self._async_fetch()
        except ArrAuthError as err:
            raise ConfigEntryAuthFailed(
                translation_domain=DOMAIN,
                translation_key="invalid_auth",
                translation_placeholders={"name": self.config_entry.title},
            ) from err
        except ArrError as err:
            raise UpdateFailed(
                translation_domain=DOMAIN,
                translation_key="update_failed",
                translation_placeholders={
                    "name": self.config_entry.title,
                    "error": str(err),
                },
            ) from err

    async def _async_fetch(self) -> DataT:
        """Fetch the data from the application."""
        raise NotImplementedError  # pragma: no cover


@dataclass(slots=True)
class StatusData:
    """System status and health of an application.

    ``problems`` keeps the warnings and errors the user must act on: the
    ignored checks are left out, and an indexer failure only counts once the
    oldest disabled indexer has been failing for ``indexer_failure_days``.
    """

    status: dict[str, Any] = field(default_factory=dict)
    health: list[dict[str, Any]] = field(default_factory=list)
    ignored: tuple[str, ...] = ()
    indexer_failure_days: float = 0
    failing_since: datetime | None = None

    @property
    def version(self) -> str | None:
        """Return the application version."""
        return self.status.get("version")

    @property
    def problems(self) -> list[dict[str, Any]]:
        """Return the health checks that need attention (warning or error)."""
        return [item for item in self.health if self._is_problem(item)]

    def _is_problem(self, item: dict[str, Any]) -> bool:
        if str(item.get("type", "")).lower() not in ("warning", "error"):
            return False
        source = str(item.get("source") or "")
        if source in self.ignored:
            return False
        if source in INDEXER_FAILURE_CHECKS and self.indexer_failure_days > 0:
            return self.failing_since is not None and (
                dt_util.utcnow() - self.failing_since
                >= timedelta(days=self.indexer_failure_days)
            )
        return True


def oldest_failure(statuses: list[dict[str, Any]]) -> datetime | None:
    """Return when the longest failing, still disabled, indexer began failing."""
    now = dt_util.utcnow()
    starts: list[datetime] = []
    for status in statuses:
        till = _parse(status.get("disabledTill"))
        start = _parse(status.get("initialFailure"))
        if till is not None and till > now and start is not None:
            starts.append(start)
    return min(starts, default=None)


def _parse(value: Any) -> datetime | None:
    parsed = dt_util.parse_datetime(value) if isinstance(value, str) else None
    return dt_util.as_utc(parsed) if parsed else None


class StatusCoordinator(HaarrCoordinator[StatusData]):
    """Read ``/system/status`` and ``/health``; keep repairs in sync."""

    async def _async_fetch(self) -> StatusData:
        status, health = await asyncio.gather(
            self.client.async_get_system_status(), self.client.async_get_health()
        )
        options = self.config_entry.options
        data = StatusData(
            status=status,
            health=health,
            ignored=tuple(
                options.get(CONF_IGNORED_HEALTH_CHECKS, DEFAULT_IGNORED_HEALTH_CHECKS)
            ),
            indexer_failure_days=float(
                options.get(CONF_INDEXER_FAILURE_DAYS, DEFAULT_INDEXER_FAILURE_DAYS)
            ),
        )
        if data.indexer_failure_days > 0 and any(
            item.get("source") in INDEXER_FAILURE_CHECKS for item in health
        ):
            try:
                statuses = await self.client.async_get_indexer_status()
            except ArrAuthError:
                raise
            except ArrError as err:
                # Not every application serves this endpoint.
                LOGGER.debug("%s: no indexer status: %s", self.config_entry.title, err)
            else:
                data.failing_since = oldest_failure(statuses)
        async_update_health_issues(self.hass, self.config_entry, data.problems)
        for item in added_items(
            self.data.problems if self.data else None, data.problems, _problem_key
        ):
            async_fire(
                self.hass,
                self.config_entry,
                EVENT_HEALTH_ISSUE,
                {
                    "source": item.get("source"),
                    "type": item.get("type"),
                    "message": item.get("message"),
                },
            )
        return data


def _problem_key(item: dict[str, Any]) -> tuple[Any, Any]:
    return item.get("source"), item.get("message")
