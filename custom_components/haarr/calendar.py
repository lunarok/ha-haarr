"""Calendars of the HAarr integration: Sonarr episodes and Radarr releases."""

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
from .api import ArrError, RadarrClient, SonarrClient
from .const import DOMAIN
from .entity import HaarrEntity
from .radarr import Release, ReleaseCalendarCoordinator, async_fetch_releases
from .sonarr import CalendarCoordinator, Episode, async_fetch_episodes

PARALLEL_UPDATES = 0

CALENDAR = CalendarEntityDescription(key="calendar", translation_key="calendar")
RELEASES = CalendarEntityDescription(key="calendar", translation_key="releases")


async def async_setup_entry(
    hass: HomeAssistant,
    entry: HaarrConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the calendar of a Sonarr or Radarr application."""
    coordinator = entry.runtime_data.coordinators.get("calendar")
    if isinstance(coordinator, CalendarCoordinator):
        async_add_entities([SonarrCalendar(coordinator, CALENDAR)])
    elif isinstance(coordinator, ReleaseCalendarCoordinator):
        async_add_entities([RadarrCalendar(coordinator, RELEASES)])


def _failed(entry: HaarrConfigEntry, err: ArrError) -> HomeAssistantError:
    return HomeAssistantError(
        translation_domain=DOMAIN,
        translation_key="action_failed",
        translation_placeholders={"name": entry.title, "error": str(err)},
    )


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
            raise _failed(self.coordinator.config_entry, err) from err
        events = [to_event(episode) for episode in episodes if episode.air_date]
        return [
            event
            for event in events
            if event.end_datetime_local > start_date
            and event.start_datetime_local < end_date
        ]


# Release types in event titles, in the language of Home Assistant.
RELEASE_LABELS: dict[str, dict[str, str]] = {
    "en": {"cinema": "in cinemas", "digital": "digital", "physical": "physical"},
    "fr": {"cinema": "au cinéma", "digital": "numérique", "physical": "physique"},
}


def release_event(release: Release, language: str = "en") -> CalendarEvent:
    """Return the all-day event of a movie release."""
    labels = RELEASE_LABELS.get(
        language.split("-", maxsplit=1)[0].lower(), RELEASE_LABELS["en"]
    )
    kind = labels.get(release.release_type, release.release_type)
    return CalendarEvent(
        start=release.day,
        end=release.day + timedelta(days=1),
        summary=f"{release.label} - {kind}",
        description=release.overview or None,
    )


class RadarrCalendar(HaarrEntity[ReleaseCalendarCoordinator], CalendarEntity):
    """Movie releases: one all-day event per release (cinema, digital, physical)."""

    @property
    def event(self) -> CalendarEvent | None:
        """Return the release of today or the next one."""
        future = self.coordinator.data.future_releases
        return release_event(future[0], self.hass.config.language) if future else None

    async def async_get_events(
        self, hass: HomeAssistant, start_date: datetime, end_date: datetime
    ) -> list[CalendarEvent]:
        """Read the releases of a period from Radarr."""
        client = self.coordinator.client
        assert isinstance(client, RadarrClient)
        try:
            releases = await async_fetch_releases(
                client, start_date - timedelta(days=1), end_date
            )
        except ArrError as err:
            raise _failed(self.coordinator.config_entry, err) from err
        return [
            event
            for event in (
                release_event(release, hass.config.language) for release in releases
            )
            if event.end_datetime_local > start_date
            and event.start_datetime_local < end_date
        ]
