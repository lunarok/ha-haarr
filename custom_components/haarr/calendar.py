"""Calendar of the HAarr integration: upcoming Sonarr episodes."""

from __future__ import annotations

from datetime import datetime, timedelta

from homeassistant.components.calendar import (
    CalendarEntity,
    CalendarEntityDescription,
    CalendarEvent,
)
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import HaarrConfigEntry
from .api import ArrError, SonarrClient
from .const import DOMAIN, AppType
from .entity import HaarrEntity
from .sonarr import CalendarCoordinator, Episode, async_fetch_episodes

PARALLEL_UPDATES = 0

CALENDAR = CalendarEntityDescription(key="calendar", translation_key="calendar")


async def async_setup_entry(
    hass: HomeAssistant,
    entry: HaarrConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the calendar of a Sonarr application."""
    if entry.runtime_data.app_type is AppType.SONARR:
        coordinator = entry.runtime_data.coordinators["calendar"]
        assert isinstance(coordinator, CalendarCoordinator)
        async_add_entities([SonarrCalendar(coordinator, CALENDAR)])


def to_event(episode: Episode) -> CalendarEvent:
    """Return the calendar event of an episode."""
    assert episode.air_date is not None
    summary = episode.label
    if episode.title:
        summary = f"{summary} - {episode.title}"
    return CalendarEvent(
        start=episode.air_date,
        end=episode.air_date + timedelta(minutes=episode.runtime),
        summary=summary,
        description=episode.overview or None,
    )


class SonarrCalendar(HaarrEntity[CalendarCoordinator], CalendarEntity):
    """Upcoming episodes: one event per episode."""

    @property
    def event(self) -> CalendarEvent | None:
        """Return the episode airing now or next."""
        future = self.coordinator.data.future_episodes
        return to_event(future[0]) if future else None

    async def async_get_events(
        self, hass: HomeAssistant, start_date: datetime, end_date: datetime
    ) -> list[CalendarEvent]:
        """Read the episodes of a period from Sonarr."""
        client = self.coordinator.client
        assert isinstance(client, SonarrClient)
        try:
            # Read a little earlier to get the episodes airing at the start.
            episodes = await async_fetch_episodes(
                client, start_date - timedelta(hours=4), end_date
            )
        except ArrError as err:
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key="action_failed",
                translation_placeholders={
                    "name": self.coordinator.config_entry.title,
                    "error": str(err),
                },
            ) from err
        events = [to_event(episode) for episode in episodes if episode.air_date]
        return [
            event
            for event in events
            if event.end_datetime_local > start_date
            and event.start_datetime_local < end_date
        ]
