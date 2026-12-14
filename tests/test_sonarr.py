"""Tests for the Sonarr entities, calendar, buttons and action."""

from __future__ import annotations

from collections.abc import Callable
from datetime import datetime

from freezegun.api import FrozenDateTimeFactory
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.test_util.aiohttp import (
    AiohttpClientMocker,
)

from custom_components.haarr.const import DOMAIN
from custom_components.haarr.sonarr import Episode, episode_code

from .conftest import URLS, mock_sonarr

BASE = URLS["sonarr"]
NOW = "2026-12-14T12:00:00+00:00"


def test_episode_code() -> None:
    assert episode_code(1, 2) == "S01E02"
    assert episode_code(None, 2) == ""
    assert episode_code("x", 2) == ""


def test_episode_without_series() -> None:
    episode = Episode.from_api({"seriesTitle": "Plain", "airDateUtc": None})
    assert episode.series == "Plain"
    assert episode.air_date is None
    assert episode.runtime == 30
    assert episode.as_dict()["air_date"] is None


@pytest.fixture
async def sonarr_entry(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    make_entry: Callable[..., MockConfigEntry],
    freezer: FrozenDateTimeFactory,
) -> MockConfigEntry:
    """Set up a Sonarr entry at a fixed time."""
    await hass.config.async_set_time_zone("Europe/Paris")
    freezer.move_to(NOW)
    entry = make_entry("sonarr")
    entry.add_to_hass(hass)
    mock_sonarr(aioclient_mock)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


def _entity_id(hass: HomeAssistant, domain: str, entry: MockConfigEntry, key: str):
    return er.async_get(hass).async_get_entity_id(
        domain, DOMAIN, f"{entry.entry_id}_{key}"
    )


async def test_sensors(hass: HomeAssistant, sonarr_entry: MockConfigEntry) -> None:
    state = hass.states.get(_entity_id(hass, "sensor", sonarr_entry, "upcoming_series"))
    assert state.state == "3"
    assert state.attributes["series"] == [
        {
            "series": "Another Series",
            "next_episode": "S01E07",
            "title": "Airing",
            "date": "2026-12-14",
            "episodes": 2,
        },
        {
            "series": "Example Show",
            "next_episode": "S02E03",
            "title": "Third",
            "date": "2026-12-16",
            "episodes": 3,
        },
        {
            "series": "Third Show",
            "next_episode": "S05E01",
            "title": "Premiere",
            "date": "2027-02-17",
            "episodes": 1,
        },
    ]

    # Today in Paris: the episode aired this morning and the one airing now.
    state = hass.states.get(
        _entity_id(hass, "sensor", sonarr_entry, "upcoming_episodes")
    )
    assert state.state == "2"

    state = hass.states.get(_entity_id(hass, "sensor", sonarr_entry, "wanted"))
    assert state.state == "4"
    assert state.attributes["series"] == [
        {"series": "Old Series", "missing": 2, "episodes": ["S03E02", "S03E01"]},
        {"series": "Example Show", "missing": 2, "episodes": ["S02E01", "S02E02"]},
    ]

    state = hass.states.get(_entity_id(hass, "sensor", sonarr_entry, "queue"))
    assert state.state == "2"
    assert state.attributes["items"][0] == {
        "series": "Example Show",
        "episode": "S02E02",
        "title": "Example.Show.S02E02.1080p",
        "progress": 75.0,
        "time_left": "00:10:00",
        "estimated_completion": "2026-12-14T12:10:00Z",
        "status": "downloading",
    }
    assert state.attributes["items"][1]["progress"] == 0.0
    assert state.attributes["items"][1]["status"] == "queued"

    state = hass.states.get(_entity_id(hass, "sensor", sonarr_entry, "series"))
    assert state.state == "3"


async def test_max_items(hass: HomeAssistant, sonarr_entry: MockConfigEntry) -> None:
    hass.config_entries.async_update_entry(
        sonarr_entry, options={**sonarr_entry.options, "max_items": 1}
    )
    await hass.config_entries.async_reload(sonarr_entry.entry_id)
    await hass.async_block_till_done()
    state = hass.states.get(_entity_id(hass, "sensor", sonarr_entry, "upcoming_series"))
    assert len(state.attributes["series"]) == 1
    assert state.state == "3"


async def test_calendar(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    sonarr_entry: MockConfigEntry,
) -> None:
    entity_id = _entity_id(hass, "calendar", sonarr_entry, "calendar")
    state = hass.states.get(entity_id)
    assert state.state == "on"  # an episode is airing now
    assert state.attributes["message"] == "Another Series S01E07 - Airing"

    response = await hass.services.async_call(
        "calendar",
        "get_events",
        {
            "entity_id": entity_id,
            "start_date_time": datetime.fromisoformat("2026-12-14T12:15:00+00:00"),
            "end_date_time": datetime.fromisoformat("2026-12-17T00:00:00+00:00"),
        },
        blocking=True,
        return_response=True,
    )
    events = response[entity_id]["events"]
    assert [event["summary"] for event in events] == [
        "Another Series S01E07 - Airing",
        "Example Show S02E03 - Third",
    ]
    assert events[1]["description"] == "Overview of Third"

    aioclient_mock.clear_requests()
    aioclient_mock.get(f"{BASE}/calendar", status=500)
    with pytest.raises(HomeAssistantError):
        await hass.services.async_call(
            "calendar",
            "get_events",
            {"entity_id": entity_id, "duration": {"days": 1}},
            blocking=True,
            return_response=True,
        )


async def test_calendar_no_event(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    sonarr_entry: MockConfigEntry,
    freezer: FrozenDateTimeFactory,
) -> None:
    aioclient_mock.clear_requests()
    mock_sonarr(aioclient_mock)
    freezer.move_to("2027-06-01T00:00:00+00:00")
    await sonarr_entry.runtime_data.coordinators["calendar"].async_refresh()
    await hass.async_block_till_done()
    entity_id = _entity_id(hass, "calendar", sonarr_entry, "calendar")
    assert hass.states.get(entity_id).state == "off"


async def test_buttons(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    sonarr_entry: MockConfigEntry,
) -> None:
    aioclient_mock.post(f"{BASE}/command", json={"id": 1})
    for key, command in (
        ("search_missing", "MissingEpisodeSearch"),
        ("rss_sync", "RssSync"),
    ):
        await hass.services.async_call(
            "button",
            "press",
            {"entity_id": _entity_id(hass, "button", sonarr_entry, key)},
            blocking=True,
        )
        assert aioclient_mock.mock_calls[-1][2] == {"name": command}


async def test_action_get_upcoming(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    sonarr_entry: MockConfigEntry,
) -> None:
    response = await hass.services.async_call(
        DOMAIN,
        "get_upcoming",
        {"config_entry_id": sonarr_entry.entry_id, "days": 30},
        blocking=True,
        return_response=True,
    )
    assert response["count"] == 3
    assert response["episodes"][0]["series"] == "Another Series"
    _method, url, _body, _headers = aioclient_mock.mock_calls[-1]
    assert url.query["start"] == "2026-12-14T12:00:00Z"
    assert url.query["end"] == "2027-01-13T12:00:00Z"
    assert dt_util.parse_datetime(response["episodes"][1]["air_date"])

    aioclient_mock.clear_requests()
    aioclient_mock.get(f"{BASE}/calendar", exc=TimeoutError())
    with pytest.raises(HomeAssistantError):
        await hass.services.async_call(
            DOMAIN,
            "get_upcoming",
            {"config_entry_id": sonarr_entry.entry_id},
            blocking=True,
            return_response=True,
        )


async def test_options(hass: HomeAssistant, sonarr_entry: MockConfigEntry) -> None:
    result = await hass.config_entries.options.async_init(sonarr_entry.entry_id)
    schema_keys = {str(key) for key in result["data_schema"].schema}
    assert {"calendar_interval", "horizon_days", "upcoming_days", "max_items"} <= (
        schema_keys
    )


async def test_optional_endpoints_refused(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    make_entry: Callable[..., MockConfigEntry],
) -> None:
    """Free space and indexer status are optional: refusals must not stop setup."""
    aioclient_mock.get(f"{BASE}/rootfolder", status=404)
    aioclient_mock.get(f"{BASE}/diskspace", status=500)
    aioclient_mock.get(f"{BASE}/indexerstatus", status=404)
    mock_sonarr(
        aioclient_mock,
        health=[
            {
                "source": "IndexerStatusCheck",
                "type": "warning",
                "message": "Indexers unavailable due to failures: Example",
            }
        ],
    )
    entry = make_entry("sonarr")
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    assert entry.state is ConfigEntryState.LOADED
    assert entry.runtime_data.coordinators["library"].data.disk_space == []
    assert entry.runtime_data.status.data.failing_since is None
    state = hass.states.get(_entity_id(hass, "sensor", entry, "series"))
    assert state.state != "unavailable"


async def test_optional_endpoint_auth_error(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    make_entry: Callable[..., MockConfigEntry],
) -> None:
    """A refused API key on an optional endpoint still asks for a new key."""
    aioclient_mock.get(f"{BASE}/rootfolder", status=401)
    mock_sonarr(aioclient_mock)
    entry = make_entry("sonarr")
    entry.add_to_hass(hass)
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.state is ConfigEntryState.SETUP_ERROR
