"""Data update coordinators of the HAarr integration."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from datetime import timedelta
from typing import TYPE_CHECKING, Any

from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import ArrAuthError, ArrClient, ArrError
from .const import DOMAIN, LOGGER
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
    """System status and health of an application."""

    status: dict[str, Any] = field(default_factory=dict)
    health: list[dict[str, Any]] = field(default_factory=list)

    @property
    def version(self) -> str | None:
        """Return the application version."""
        return self.status.get("version")

    @property
    def problems(self) -> list[dict[str, Any]]:
        """Return the health checks that need attention (warning or error)."""
        return [
            item
            for item in self.health
            if str(item.get("type", "")).lower() in ("warning", "error")
        ]


class StatusCoordinator(HaarrCoordinator[StatusData]):
    """Read ``/system/status`` and ``/health``; keep repairs in sync."""

    async def _async_fetch(self) -> StatusData:
        status, health = await asyncio.gather(
            self.client.async_get_system_status(), self.client.async_get_health()
        )
        data = StatusData(status=status, health=health)
        async_update_health_issues(self.hass, self.config_entry, data.problems)
        return data
