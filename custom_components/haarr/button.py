"""Buttons of the HAarr integration."""

from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable
from dataclasses import dataclass

from homeassistant.components.button import ButtonEntity, ButtonEntityDescription
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import HaarrConfigEntry
from .api import ArrError, ProwlarrClient, RadarrClient, SonarrClient
from .const import DOMAIN, AppType
from .coordinator import StatusCoordinator
from .entity import HaarrEntity

PARALLEL_UPDATES = 1


async def _refresh(entry: HaarrConfigEntry) -> None:
    data = entry.runtime_data
    await asyncio.gather(
        data.status.async_request_refresh(),
        *(c.async_request_refresh() for c in data.coordinators.values()),
    )


def _prowlarr(entry: HaarrConfigEntry) -> ProwlarrClient:
    client = entry.runtime_data.client
    assert isinstance(client, ProwlarrClient)
    return client


def _library(entry: HaarrConfigEntry) -> SonarrClient | RadarrClient:
    client = entry.runtime_data.client
    assert isinstance(client, SonarrClient | RadarrClient)
    return client


async def _search_missing(entry: HaarrConfigEntry) -> None:
    await _library(entry).async_search_missing()


async def _rss_sync(entry: HaarrConfigEntry) -> None:
    await _library(entry).async_rss_sync()


async def _test_all_indexers(entry: HaarrConfigEntry) -> None:
    await _prowlarr(entry).async_test_all_indexers()
    await entry.runtime_data.coordinators["indexers"].async_request_refresh()


async def _sync_applications(entry: HaarrConfigEntry) -> None:
    await _prowlarr(entry).async_sync_applications()


@dataclass(frozen=True, kw_only=True)
class HaarrButtonEntityDescription(ButtonEntityDescription):
    """Describe a HAarr button and what it does."""

    press_fn: Callable[[HaarrConfigEntry], Awaitable[None]]


REFRESH = HaarrButtonEntityDescription(
    key="refresh",
    translation_key="refresh",
    entity_category=EntityCategory.CONFIG,
    press_fn=_refresh,
)

APP_BUTTONS: dict[AppType, tuple[HaarrButtonEntityDescription, ...]] = {
    AppType.PROWLARR: (
        HaarrButtonEntityDescription(
            key="test_all_indexers",
            translation_key="test_all_indexers",
            press_fn=_test_all_indexers,
        ),
        HaarrButtonEntityDescription(
            key="sync_applications",
            translation_key="sync_applications",
            press_fn=_sync_applications,
        ),
    ),
    AppType.SONARR: (
        HaarrButtonEntityDescription(
            key="search_missing",
            translation_key="search_missing",
            press_fn=_search_missing,
        ),
        HaarrButtonEntityDescription(
            key="rss_sync",
            translation_key="rss_sync",
            press_fn=_rss_sync,
        ),
    ),
    AppType.RADARR: (
        HaarrButtonEntityDescription(
            key="search_missing",
            translation_key="search_missing_movies",
            press_fn=_search_missing,
        ),
        HaarrButtonEntityDescription(
            key="rss_sync",
            translation_key="rss_sync",
            press_fn=_rss_sync,
        ),
    ),
}


async def async_setup_entry(
    hass: HomeAssistant,
    entry: HaarrConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the buttons of an application."""
    descriptions = [REFRESH, *APP_BUTTONS.get(entry.runtime_data.app_type, ())]
    async_add_entities(
        HaarrButton(entry.runtime_data.status, description)
        for description in descriptions
    )


class HaarrButton(HaarrEntity[StatusCoordinator], ButtonEntity):
    """A button that refreshes the data or starts a task in the application."""

    entity_description: HaarrButtonEntityDescription

    async def async_press(self) -> None:
        """Run the action of the button."""
        try:
            await self.entity_description.press_fn(self.coordinator.config_entry)
        except ArrError as err:
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key="action_failed",
                translation_placeholders={
                    "name": self.coordinator.config_entry.title,
                    "error": str(err),
                },
            ) from err
