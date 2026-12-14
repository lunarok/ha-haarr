"""Tests for Radarr: releases, missing movies, queue, calendar, buttons, actions."""

from __future__ import annotations

from collections.abc import Callable
from datetime import date, datetime, timedelta
from typing import Any

from freezegun.api import FrozenDateTimeFactory
from homeassistant.config_entries import SOURCE_USER, ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util
import pytest
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    async_capture_events,
    async_fire_time_changed,
)
from pytest_homeassistant_custom_component.test_util.aiohttp import (
    AiohttpClientMocker,
)

from custom_components.haarr.calendar import release_event
from custom_components.haarr.const import CONF_APP_TYPE, DOMAIN
from custom_components.haarr.radarr import (
    Release,
    missing_movies,
    parse_releases,
    upcoming_movies,
)
from custom_components.haarr.websocket import card_data

from .conftest import (
    API_KEY,
    RADARR_URL,
    URLS,
    entry_data,
    load_fixture,
    mock_radarr,
)

RADARR = URLS["radarr"]
NOW = "2026-12-14T12:00:00+00:00"


def test_parse_releases() -> None:
    movies = load_fixture("radarr_calendar.json")
    releases = parse_releases(movies)
    assert [(r.title, r.release_type, r.day.isoformat()) for r in releases] == [
        ("Example Movie", "cinema", "2026-11-20"),
        ("Example Movie", "digital", "2026-12-14"),
        ("another film", "cinema", "2026-12-16"),
        ("Example Movie", "physical", "2027-01-20"),
    ]
    window = parse_releases(movies, date(2026, 12, 14), date(2026, 12, 17))
    assert [r.release_type for r in window] == ["digital", "cinema"]
    assert releases[0].poster == "https://image.example.com/movie1.jpg"
    assert releases[0].label == "Example Movie (2026)"
    assert Release("T", None, None, "cinema", date(2026, 1, 1), False, "").label == "T"
    # A plain date is read too.
    assert parse_releases([{"title": "D", "inCinemas": "2026-12-20"}])[0].day == (
        date(2026, 12, 20)
    )


def test_upcoming_movies() -> None:
    releases = parse_releases(load_fixture("radarr_calendar.json"), date(2026, 12, 1))
    assert upcoming_movies(releases) == [
        {
            "title": "Example Movie",
            "year": 2026,
            "release_type": "digital",
            "date": "2026-12-14",
        },
        {
            "title": "another film",
            "year": 2027,
            "release_type": "cinema",
            "date": "2026-12-16",
        },
    ]
    detailed = upcoming_movies(releases, details=True)
    assert detailed[0]["poster"] == "https://image.example.com/movie1.jpg"
    assert detailed[1]["poster"] is None


def test_missing_movies() -> None:
    assert missing_movies(load_fixture("radarr_movies.json")) == [
        {"title": "Example Movie", "year": 2026},
        {"title": "Zulu Classic", "year": 1990},
    ]


def test_release_event() -> None:
    release = Release(
        "Example Movie", 2026, 1, "digital", date(2026, 12, 14), False, "Overview"
    )
    event = release_event(release, "fr")
    assert event.summary == "Example Movie (2026) - numérique"
    assert event.start == date(2026, 12, 14)
    assert event.end == date(2026, 12, 15)
    assert event.description == "Overview"
    assert release_event(release, "de").summary == "Example Movie (2026) - digital"
    cinema = Release("X", None, None, "cinema", date(2026, 12, 14), False, "")
    assert release_event(cinema).summary == "X - in cinemas"
    assert release_event(cinema).description is None


@pytest.fixture
async def radarr_entry(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    make_entry: Callable[..., MockConfigEntry],
    freezer: FrozenDateTimeFactory,
) -> MockConfigEntry:
    """Set up a Radarr entry at a fixed time."""
    await hass.config.async_set_time_zone("Europe/Paris")
    freezer.move_to(NOW)
    mock_radarr(aioclient_mock)
    entry = make_entry("radarr")
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


def _entity_id(
    hass: HomeAssistant, entry: MockConfigEntry, domain: str, key: str
) -> str:
    entity_id = er.async_get(hass).async_get_entity_id(
        domain, DOMAIN, f"{entry.entry_id}_{key}"
    )
    assert entity_id
    return entity_id


async def test_sensors(hass: HomeAssistant, radarr_entry: MockConfigEntry) -> None:
    assert radarr_entry.state is ConfigEntryState.LOADED

    def state(key: str, domain: str = "sensor") -> Any:
        return hass.states.get(_entity_id(hass, radarr_entry, domain, key))

    upcoming = state("upcoming_movies")
    assert upcoming.state == "2"
    assert upcoming.attributes["movies"][0]["release_type"] == "digital"
    assert state("upcoming_releases").state == "1"
    wanted = state("wanted")
    assert wanted.state == "2"
    assert wanted.attributes["movies"][1] == {"title": "Zulu Classic", "year": 1990}
    queue = state("queue")
    assert queue.state == "1"
    assert queue.attributes["items"] == [
        {
            "movie": "Example Movie",
            "year": 2026,
            "title": "Example.Movie.2026.1080p",
            "progress": 60.0,
            "time_left": "00:20:00",
            "estimated_completion": "2026-12-14T12:20:00Z",
            "status": "downloading",
        }
    ]
    assert state("movies").state == "5"
    assert state("version").state == "5.28.0.10274"
    calendar = state("calendar", "calendar")
    assert calendar.attributes["message"] == "Example Movie (2026) - digital"
    assert calendar.state == "on"
    # Free space sensors exist per root folder (disabled by default).
    registry = er.async_get(hass)
    assert registry.async_get_entity_id(
        "sensor", DOMAIN, f"{radarr_entry.entry_id}_free_space_/tv"
    )


async def test_card_data(hass: HomeAssistant, radarr_entry: MockConfigEntry) -> None:
    data = card_data(hass, radarr_entry)
    assert data["app_type"] == "radarr"
    radarr = data["radarr"]
    assert [m["title"] for m in radarr["upcoming"]] == ["Example Movie", "another film"]
    assert radarr["upcoming"][0]["poster"] == "https://image.example.com/movie1.jpg"
    assert radarr["upcoming_releases"] == 1
    assert radarr["wanted_total"] == 2
    assert radarr["queue_total"] == 1
    assert radarr["movies_count"] == 5
    assert radarr["disk_space"][0]["path"] == "/tv"
    assert data["entities"]["button.search_missing"]


async def test_calendar_events(
    hass: HomeAssistant,
    radarr_entry: MockConfigEntry,
    aioclient_mock: AiohttpClientMocker,
) -> None:
    entity_id = _entity_id(hass, radarr_entry, "calendar", "calendar")
    start = dt_util.as_local(datetime(2026, 12, 15, tzinfo=dt_util.UTC))
    end = dt_util.as_local(datetime(2026, 12, 31, tzinfo=dt_util.UTC))
    result = await hass.services.async_call(
        "calendar",
        "get_events",
        {"start_date_time": start, "end_date_time": end},
        target={"entity_id": entity_id},
        blocking=True,
        return_response=True,
    )
    events = result[entity_id]["events"]
    assert [e["summary"] for e in events] == ["another film (2027) - in cinemas"]
    assert events[0]["start"] == "2026-12-16"


async def test_calendar_events_failed(
    hass: HomeAssistant,
    radarr_entry: MockConfigEntry,
    aioclient_mock: AiohttpClientMocker,
) -> None:
    entity_id = _entity_id(hass, radarr_entry, "calendar", "calendar")
    aioclient_mock.clear_requests()
    aioclient_mock._mocks = [
        m for m in aioclient_mock._mocks if str(m.url) != f"{RADARR}/calendar"
    ]
    aioclient_mock.get(f"{RADARR}/calendar", status=500)
    with pytest.raises(HomeAssistantError):
        await hass.services.async_call(
            "calendar",
            "get_events",
            {
                "start_date_time": dt_util.now(),
                "end_date_time": dt_util.now() + timedelta(days=1),
            },
            target={"entity_id": entity_id},
            blocking=True,
            return_response=True,
        )


async def test_buttons(
    hass: HomeAssistant,
    radarr_entry: MockConfigEntry,
    aioclient_mock: AiohttpClientMocker,
) -> None:
    aioclient_mock.post(f"{RADARR}/command", json={"id": 1, "name": "x"})
    for key in ("search_missing", "rss_sync"):
        await hass.services.async_call(
            "button",
            "press",
            {"entity_id": _entity_id(hass, radarr_entry, "button", key)},
            blocking=True,
        )
    names = [call[2]["name"] for call in aioclient_mock.mock_calls if call[0] == "POST"]
    assert names == ["MissingMoviesSearch", "RssSync"]


@pytest.mark.parametrize(
    ("data", "body"),
    [
        ({"command": "missing_movies_search"}, {"name": "MissingMoviesSearch"}),
        (
            {"command": "movies_search", "movie_id": 4},
            {"name": "MoviesSearch", "movieIds": [4]},
        ),
        (
            {"command": "refresh_movie", "movie_id": 4},
            {"name": "RefreshMovie", "movieIds": [4]},
        ),
        (
            {"command": "rescan_movie", "movie_id": 4},
            {"name": "RescanMovie", "movieId": 4},
        ),
    ],
)
async def test_run_command(
    hass: HomeAssistant,
    radarr_entry: MockConfigEntry,
    aioclient_mock: AiohttpClientMocker,
    data: dict[str, Any],
    body: dict[str, Any],
) -> None:
    aioclient_mock.post(
        f"{RADARR}/command", json={"id": 9, "name": body["name"], "status": "queued"}
    )
    result = await hass.services.async_call(
        DOMAIN,
        "run_command",
        {"config_entry_id": radarr_entry.entry_id, **data},
        blocking=True,
        return_response=True,
    )
    assert result == {"id": 9, "name": body["name"], "status": "queued"}
    posted = next(call for call in aioclient_mock.mock_calls if call[0] == "POST")
    assert posted[2] == body


@pytest.mark.parametrize(
    ("data", "key"),
    [
        ({"command": "movies_search"}, "movie_id_required"),
        ({"command": "rss_sync", "movie_id": 4}, "movie_id_not_used"),
        ({"command": "series_search", "series_id": 4}, "command_not_allowed"),
        ({"command": "refresh_series", "series_id": 4}, "command_not_allowed"),
    ],
)
async def test_run_command_refused(
    hass: HomeAssistant,
    radarr_entry: MockConfigEntry,
    data: dict[str, Any],
    key: str,
) -> None:
    with pytest.raises(ServiceValidationError) as err:
        await hass.services.async_call(
            DOMAIN,
            "run_command",
            {"config_entry_id": radarr_entry.entry_id, **data},
            blocking=True,
        )
    assert err.value.translation_key == key


async def test_get_upcoming(hass: HomeAssistant, radarr_entry: MockConfigEntry) -> None:
    result = await hass.services.async_call(
        DOMAIN,
        "get_upcoming",
        {"config_entry_id": radarr_entry.entry_id, "days": 30},
        blocking=True,
        return_response=True,
    )
    assert result["count"] == 2
    assert [m["title"] for m in result["movies"]] == ["Example Movie", "another film"]
    assert result["releases"][0] == {
        "title": "Example Movie",
        "year": 2026,
        "release_type": "digital",
        "date": "2026-12-14",
        "has_file": False,
    }


async def test_download_completed_event(
    hass: HomeAssistant,
    radarr_entry: MockConfigEntry,
    aioclient_mock: AiohttpClientMocker,
    freezer: FrozenDateTimeFactory,
) -> None:
    events = async_capture_events(hass, "haarr_download_completed")
    aioclient_mock._mocks = [
        m for m in aioclient_mock._mocks if str(m.url) != f"{RADARR}/queue"
    ]
    aioclient_mock.get(f"{RADARR}/queue", json={"totalRecords": 0, "records": []})
    aioclient_mock.get(f"{RADARR}/movie/1", json={"id": 1, "hasFile": True})
    freezer.tick(16 * 60)
    async_fire_time_changed(hass)
    await hass.async_block_till_done(wait_background_tasks=True)
    assert len(events) == 1
    assert events[0].data == {
        "config_entry_id": radarr_entry.entry_id,
        "application": radarr_entry.title,
        "movie": "Example Movie",
        "year": 2026,
        "release": "Example.Movie.2026.1080p",
    }


async def test_user_flow(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker
) -> None:
    mock_radarr(aioclient_mock)
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {
            CONF_APP_TYPE: "radarr",
            "url": RADARR_URL,
            "api_key": API_KEY,
            "verify_ssl": True,
        },
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "Radarr"
    assert result["data"] == entry_data("radarr")
    await hass.async_block_till_done()
    # Radarr has the same calendar options as Sonarr.
    entry = result["result"]
    options = await hass.config_entries.options.async_init(entry.entry_id)
    schema_keys = {str(key) for key in options["data_schema"].schema}
    assert {"horizon_days", "upcoming_days", "max_items"} <= schema_keys
    assert "languages" not in schema_keys


async def test_old_version_refused(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker
) -> None:
    aioclient_mock.get(
        f"{RADARR}/system/status",
        json={**load_fixture("radarr_status.json"), "version": "4.7.5"},
    )
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {
            CONF_APP_TYPE: "radarr",
            "url": RADARR_URL,
            "api_key": API_KEY,
            "verify_ssl": True,
        },
    )
    assert result["errors"] == {"base": "unsupported_version"}
