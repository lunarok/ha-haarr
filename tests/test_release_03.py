"""Tests for the 0.3 features: statistics, applications, free space,
run_command, test_indexers and events."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import entity_registry as er
import pytest
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    async_capture_events,
)
from pytest_homeassistant_custom_component.test_util.aiohttp import (
    AiohttpClientMocker,
)

from custom_components.haarr.const import DOMAIN
from custom_components.haarr.events import added_items
from custom_components.haarr.prowlarr import applications, indexer_stats

from .conftest import URLS, load_fixture, mock_prowlarr, mock_sonarr

PROWLARR = URLS["prowlarr"]
SONARR = URLS["sonarr"]


async def _setup(
    hass: HomeAssistant, make_entry: Callable[..., MockConfigEntry], app: str
) -> MockConfigEntry:
    entry = make_entry(app)
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


def _entity_id(hass: HomeAssistant, entry: MockConfigEntry, key: str) -> str | None:
    return er.async_get(hass).async_get_entity_id(
        "sensor", DOMAIN, f"{entry.entry_id}_{key}"
    )


def _remock(aioclient_mock: AiohttpClientMocker, url: str, **kwargs: Any) -> None:
    """Replace the answer of one address, keeping the others."""
    aioclient_mock._mocks = [
        mock for mock in aioclient_mock._mocks if str(mock.url) != url
    ]
    aioclient_mock.get(url, **kwargs)


def test_added_items() -> None:
    assert added_items(None, [1, 2], lambda x: x) == []
    assert added_items([1], [1, 2, 3], lambda x: x) == [2, 3]


def test_indexer_stats() -> None:
    stats = indexer_stats(load_fixture("prowlarr_indexerstats.json"))
    assert stats["queries"] == 40
    assert stats["grabs"] == 4
    assert stats["failed_queries"] == 2
    assert stats["failed_grabs"] == 1
    # Weighted by queries: (400 * 30 + 200 * 10) / 40.
    assert stats["average_response_time"] == 350
    assert [i["name"] for i in stats["indexers"]] == ["alpha tracker", "Zeta Tracker"]
    assert indexer_stats({})["average_response_time"] is None


def test_applications() -> None:
    assert applications(load_fixture("prowlarr_applications.json")) == [
        {"name": "Radarr", "implementation": "Radarr", "sync_level": "addOnly"},
        {"name": "Sonarr", "implementation": "Sonarr", "sync_level": "fullSync"},
    ]


async def test_prowlarr_sensors(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    make_entry: Callable[..., MockConfigEntry],
) -> None:
    mock_prowlarr(aioclient_mock)
    entry = await _setup(hass, make_entry, "prowlarr")

    state = hass.states.get(_entity_id(hass, entry, "applications"))
    assert state.state == "2"
    assert state.attributes["applications"][1]["sync_level"] == "fullSync"
    # The API key of an application never reaches an attribute.
    assert "secret" not in str(state.attributes)

    registry = er.async_get(hass)
    for key in ("queries", "grabs", "failed_queries", "failed_grabs"):
        entity_id = _entity_id(hass, entry, key)
        assert (
            registry.async_get(entity_id).disabled_by
            is er.RegistryEntryDisabler.INTEGRATION
        )
        registry.async_update_entity(entity_id, disabled_by=None)
    registry.async_update_entity(
        _entity_id(hass, entry, "average_response_time"), disabled_by=None
    )
    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert hass.states.get(_entity_id(hass, entry, "queries")).state == "40"
    assert hass.states.get(_entity_id(hass, entry, "failed_grabs")).state == "1"
    state = hass.states.get(_entity_id(hass, entry, "average_response_time"))
    assert float(state.state) == 350


async def test_prowlarr_optional_refused(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    make_entry: Callable[..., MockConfigEntry],
) -> None:
    aioclient_mock.get(f"{PROWLARR}/indexerstats", status=500)
    aioclient_mock.get(f"{PROWLARR}/applications", status=404)
    mock_prowlarr(aioclient_mock)
    entry = await _setup(hass, make_entry, "prowlarr")
    assert entry.state is ConfigEntryState.LOADED
    assert hass.states.get(_entity_id(hass, entry, "applications")).state == "unknown"


async def test_free_space_sensors(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    make_entry: Callable[..., MockConfigEntry],
) -> None:
    mock_sonarr(aioclient_mock)
    entry = await _setup(hass, make_entry, "sonarr")
    registry = er.async_get(hass)
    ids = {
        key: _entity_id(hass, entry, f"{key}_/tv")
        for key in ("free_space", "free_space_percent")
    }
    for entity_id in ids.values():
        assert registry.async_get(entity_id).disabled_by is not None
        registry.async_update_entity(entity_id, disabled_by=None)
    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()

    state = hass.states.get(ids["free_space"])
    assert float(state.state) == 500  # GB
    assert state.attributes["friendly_name"].endswith("Free space /tv")
    assert float(hass.states.get(ids["free_space_percent"]).state) == 25.0

    # A folder that disappears makes its sensors unavailable.
    _remock(aioclient_mock, f"{SONARR}/rootfolder", json=[])
    await entry.runtime_data.coordinators["library"].async_refresh()
    await hass.async_block_till_done()
    assert hass.states.get(ids["free_space"]).state == "unavailable"


async def test_run_command(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    make_entry: Callable[..., MockConfigEntry],
) -> None:
    mock_sonarr(aioclient_mock)
    entry = await _setup(hass, make_entry, "sonarr")
    aioclient_mock.post(
        f"{SONARR}/command", json={"id": 9, "name": "SeriesSearch", "status": "queued"}
    )

    response = await hass.services.async_call(
        DOMAIN,
        "run_command",
        {"config_entry_id": entry.entry_id, "command": "series_search", "series_id": 3},
        blocking=True,
        return_response=True,
    )
    assert response == {"id": 9, "name": "SeriesSearch", "status": "queued"}
    assert aioclient_mock.mock_calls[-1][2] == {"name": "SeriesSearch", "seriesId": 3}

    await hass.services.async_call(
        DOMAIN,
        "run_command",
        {"config_entry_id": entry.entry_id, "command": "rss_sync"},
        blocking=True,
    )
    assert aioclient_mock.mock_calls[-1][2] == {"name": "RssSync"}

    for data, key in (
        ({"command": "application_indexer_sync"}, "command_not_allowed"),
        ({"command": "DeleteEverything"}, "command_not_allowed"),
        ({"command": "series_search"}, "series_id_required"),
        ({"command": "rss_sync", "series_id": 3}, "series_id_not_used"),
    ):
        with pytest.raises(ServiceValidationError) as err:
            await hass.services.async_call(
                DOMAIN,
                "run_command",
                {"config_entry_id": entry.entry_id, **data},
                blocking=True,
            )
        assert err.value.translation_key == key


async def test_test_indexers(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    make_entry: Callable[..., MockConfigEntry],
) -> None:
    mock_prowlarr(aioclient_mock)
    entry = await _setup(hass, make_entry, "prowlarr")
    aioclient_mock.post(
        f"{PROWLARR}/indexer/testall",
        status=400,
        json=[
            {"id": 1, "isValid": True},
            {
                "id": 2,
                "isValid": False,
                "validationFailures": [{"errorMessage": "Timeout"}],
            },
        ],
    )
    response = await hass.services.async_call(
        DOMAIN,
        "test_indexers",
        {"config_entry_id": entry.entry_id},
        blocking=True,
        return_response=True,
    )
    assert response == {
        "tested": 2,
        "failed": [{"name": "My custom name", "errors": ["Timeout"]}],
    }


async def test_prowlarr_events(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    make_entry: Callable[..., MockConfigEntry],
) -> None:
    mock_prowlarr(aioclient_mock)
    new_indexer = async_capture_events(hass, "haarr_new_public_indexer")
    failed = async_capture_events(hass, "haarr_indexer_failed")
    health = async_capture_events(hass, "haarr_health_issue")
    entry = await _setup(hass, make_entry, "prowlarr")
    # Nothing on the first refresh.
    assert not new_indexer
    assert not failed
    assert not health

    schema = load_fixture("prowlarr_schema.json")
    schema.append(
        {
            "name": "Brand New",
            "definitionName": "brandnew",
            "privacy": "public",
            "language": "en-US",
            "protocol": "torrent",
            "indexerUrls": ["https://new.example.com/"],
        }
    )
    _remock(aioclient_mock, f"{PROWLARR}/indexer/schema", json=schema)
    statuses = load_fixture("prowlarr_indexerstatus.json")
    statuses.append({"id": 4, "indexerId": 3, "disabledTill": "2099-01-01T00:00:00Z"})
    _remock(aioclient_mock, f"{PROWLARR}/indexerstatus", json=statuses)
    health_items = load_fixture("health.json")
    health_items.append(
        {"source": "ApplicationStatusCheck", "type": "error", "message": "Sonarr down"}
    )
    _remock(aioclient_mock, f"{PROWLARR}/health", json=health_items)

    runtime = entry.runtime_data
    await runtime.status.async_refresh()
    for coordinator in runtime.coordinators.values():
        await coordinator.async_refresh()
    await hass.async_block_till_done()

    assert [e.data["name"] for e in new_indexer] == ["Brand New"]
    assert new_indexer[0].data["config_entry_id"] == entry.entry_id
    assert new_indexer[0].data["url"] == "https://new.example.com/"
    assert [e.data["name"] for e in failed] == ["Disabled Indexer"]
    assert [e.data["source"] for e in health] == ["ApplicationStatusCheck"]
    assert health[0].data["application"] == "Prowlarr"


async def test_download_completed_event(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    make_entry: Callable[..., MockConfigEntry],
) -> None:
    mock_sonarr(aioclient_mock)
    entry = await _setup(hass, make_entry, "sonarr")
    events = async_capture_events(hass, "haarr_download_completed")
    library = entry.runtime_data.coordinators["library"]

    # The second item left the queue too, but has no episode: no event.
    _remock(
        aioclient_mock,
        f"{SONARR}/queue",
        json={"page": 1, "pageSize": 100, "totalRecords": 0, "records": []},
    )
    aioclient_mock.get(
        f"{SONARR}/episode/5", json={"id": 5, "title": "Second", "hasFile": True}
    )
    await library.async_refresh()
    await hass.async_block_till_done()
    assert len(events) == 1
    assert events[0].data == {
        "config_entry_id": entry.entry_id,
        "application": "Sonarr",
        "series": "Example Show",
        "episode": "S02E02",
        "title": "Second",
        "release": "Example.Show.S02E02.1080p",
    }


async def test_download_not_imported(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    make_entry: Callable[..., MockConfigEntry],
) -> None:
    mock_sonarr(aioclient_mock)
    entry = await _setup(hass, make_entry, "sonarr")
    events = async_capture_events(hass, "haarr_download_completed")
    _remock(
        aioclient_mock,
        f"{SONARR}/queue",
        json={"page": 1, "pageSize": 100, "totalRecords": 0, "records": []},
    )
    aioclient_mock.get(f"{SONARR}/episode/5", status=500)
    await entry.runtime_data.coordinators["library"].async_refresh()
    await hass.async_block_till_done()
    assert events == []
