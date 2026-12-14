"""The HAarr integration: Prowlarr, Sonarr, Radarr and other *arr applications."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from datetime import timedelta

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_API_KEY, CONF_URL, CONF_VERIFY_SSL, Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.typing import ConfigType

from .api import CLIENTS, ArrClient
from .card import async_register_card
from .const import (
    CONF_APP_TYPE,
    CONF_CALENDAR_INTERVAL,
    CONF_STATUS_INTERVAL,
    CONF_UNADDED_INTERVAL,
    DEFAULT_CALENDAR_INTERVAL,
    DEFAULT_STATUS_INTERVAL,
    DEFAULT_UNADDED_INTERVAL,
    DOMAIN,
    AppType,
)
from .coordinator import HaarrCoordinator, StatusCoordinator
from .issues import async_delete_health_issues
from .prowlarr import IndexersCoordinator, UnaddedIndexersCoordinator
from .radarr import MovieLibraryCoordinator, ReleaseCalendarCoordinator
from .services import async_setup_services
from .sonarr import CalendarCoordinator, LibraryCoordinator
from .websocket import async_setup_websocket

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

PLATFORMS: list[Platform] = [
    Platform.BINARY_SENSOR,
    Platform.BUTTON,
    Platform.CALENDAR,
    Platform.SENSOR,
]


@dataclass(slots=True)
class HaarrData:
    """Objects kept for the lifetime of a config entry."""

    app_type: AppType
    client: ArrClient
    status: StatusCoordinator
    coordinators: dict[str, HaarrCoordinator] = field(default_factory=dict)


type HaarrConfigEntry = ConfigEntry[HaarrData]


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Set up the HAarr integration: its actions, card and websocket commands."""
    async_setup_services(hass)
    async_setup_websocket(hass)
    await async_register_card(hass)
    return True


def create_client(hass: HomeAssistant, data: dict) -> ArrClient:
    """Create the API client of an entry from its data."""
    app_type = AppType(data[CONF_APP_TYPE])
    return CLIENTS[app_type](
        async_get_clientsession(hass, verify_ssl=data.get(CONF_VERIFY_SSL, True)),
        data[CONF_URL],
        data[CONF_API_KEY],
    )


async def async_setup_entry(hass: HomeAssistant, entry: HaarrConfigEntry) -> bool:
    """Set up one *arr application from a config entry."""
    app_type = AppType(entry.data[CONF_APP_TYPE])
    client = create_client(hass, dict(entry.data))
    status_interval = timedelta(
        minutes=entry.options.get(CONF_STATUS_INTERVAL, DEFAULT_STATUS_INTERVAL)
    )
    status = StatusCoordinator(hass, entry, client, "status", status_interval)
    await status.async_config_entry_first_refresh()

    coordinators: dict[str, HaarrCoordinator] = {}
    if app_type is AppType.PROWLARR:
        coordinators["unadded"] = UnaddedIndexersCoordinator(
            hass,
            entry,
            client,
            "unadded indexers",
            timedelta(
                hours=entry.options.get(CONF_UNADDED_INTERVAL, DEFAULT_UNADDED_INTERVAL)
            ),
        )
        coordinators["indexers"] = IndexersCoordinator(
            hass, entry, client, "indexers", status_interval
        )
    elif app_type in (AppType.SONARR, AppType.RADARR):
        library, calendar = (
            (LibraryCoordinator, CalendarCoordinator)
            if app_type is AppType.SONARR
            else (MovieLibraryCoordinator, ReleaseCalendarCoordinator)
        )
        coordinators["library"] = library(
            hass, entry, client, "library", status_interval
        )
        coordinators["calendar"] = calendar(
            hass,
            entry,
            client,
            "calendar",
            timedelta(
                minutes=entry.options.get(
                    CONF_CALENDAR_INTERVAL, DEFAULT_CALENDAR_INTERVAL
                )
            ),
        )
    await asyncio.gather(
        *(c.async_config_entry_first_refresh() for c in coordinators.values())
    )
    entry.runtime_data = HaarrData(
        app_type=app_type, client=client, status=status, coordinators=coordinators
    )
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: HaarrConfigEntry) -> bool:
    """Unload a config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def async_remove_entry(hass: HomeAssistant, entry: HaarrConfigEntry) -> None:
    """Clean up the repairs of a removed entry."""
    async_delete_health_issues(hass, entry)
