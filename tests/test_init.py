"""Tests for the setup, entities, repairs and diagnostics of HAarr."""

from __future__ import annotations

from collections.abc import Callable

from freezegun.api import FrozenDateTimeFactory
from homeassistant.config_entries import SOURCE_REAUTH, ConfigEntryState
from homeassistant.const import STATE_OFF, STATE_ON, STATE_UNAVAILABLE
from homeassistant.core import HomeAssistant
from homeassistant.helpers import (
    device_registry as dr,
    entity_registry as er,
    issue_registry as ir,
)
from homeassistant.setup import async_setup_component
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    async_fire_time_changed,
)
from pytest_homeassistant_custom_component.components.diagnostics import (
    get_diagnostics_for_config_entry,
)
from pytest_homeassistant_custom_component.test_util.aiohttp import (
    AiohttpClientMocker,
)

from custom_components.haarr.const import DOMAIN

from .conftest import API_KEY, URLS, mock_prowlarr, mock_sonarr

# The fixtures describe an indexer failing since that morning: a later date would
# pass the 3-day threshold and open a second repair.
NOW = "2026-12-14T12:00:00+00:00"


async def test_setup_component(hass: HomeAssistant) -> None:
    assert await async_setup_component(hass, DOMAIN, {})


async def test_setup_unload_and_entities(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    make_entry: Callable[..., MockConfigEntry],
    entity_registry: er.EntityRegistry,
    device_registry: dr.DeviceRegistry,
    issue_registry: ir.IssueRegistry,
    freezer: FrozenDateTimeFactory,
) -> None:
    freezer.move_to(NOW)
    entry = make_entry("prowlarr")
    entry.add_to_hass(hass)
    mock_prowlarr(aioclient_mock)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.state is ConfigEntryState.LOADED

    [device] = dr.async_entries_for_config_entry(device_registry, entry.entry_id)
    assert (DOMAIN, entry.entry_id) in device.identifiers
    assert device.model == "Prowlarr"
    assert device.sw_version == "2.3.0.5236"

    health_id = entity_registry.async_get_entity_id(
        "binary_sensor", DOMAIN, f"{entry.entry_id}_health"
    )
    state = hass.states.get(health_id)
    assert state.state == STATE_ON
    assert len(state.attributes["messages"]) == 4
    assert state.attributes["messages"][0]["wiki_url"].startswith("https://")
    assert state.attributes["messages"][2]["wiki_url"] is None

    version_id = entity_registry.async_get_entity_id(
        "sensor", DOMAIN, f"{entry.entry_id}_version"
    )
    assert hass.states.get(version_id).state == "2.3.0.5236"

    # One repair for the error; none for the notice, the ignored Allowed Hosts
    # check and the indexer failing for less than 3 days.
    issues = [i for i in issue_registry.issues.values() if i.domain == DOMAIN]
    assert len(issues) == 1
    assert (
        issues[0]
        .translation_placeholders["message"]
        .startswith("Indexers have no definition")
    )

    assert await hass.config_entries.async_unload(entry.entry_id)
    assert entry.state is ConfigEntryState.NOT_LOADED

    await hass.config_entries.async_remove(entry.entry_id)
    await hass.async_block_till_done()
    assert not [i for i in issue_registry.issues.values() if i.domain == DOMAIN]


async def test_health_recovers(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    make_entry: Callable[..., MockConfigEntry],
    issue_registry: ir.IssueRegistry,
    freezer: FrozenDateTimeFactory,
) -> None:
    freezer.move_to(NOW)
    entry = make_entry("sonarr")
    entry.add_to_hass(hass)
    mock_sonarr(aioclient_mock)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert len(issue_registry.issues) == 1

    aioclient_mock.clear_requests()
    mock_sonarr(aioclient_mock, health=[])
    freezer.tick(901)
    async_fire_time_changed(hass)
    await hass.async_block_till_done(wait_background_tasks=True)

    assert hass.states.get("binary_sensor.sonarr_health").state == STATE_OFF
    assert not issue_registry.issues

    # The application goes away: entities become unavailable.
    aioclient_mock.clear_requests()
    aioclient_mock.get(f"{URLS['sonarr']}/system/status", exc=TimeoutError())
    aioclient_mock.get(f"{URLS['sonarr']}/health", exc=TimeoutError())
    freezer.tick(901)
    async_fire_time_changed(hass)
    await hass.async_block_till_done(wait_background_tasks=True)
    assert hass.states.get("binary_sensor.sonarr_health").state == STATE_UNAVAILABLE


async def test_setup_not_ready(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    make_entry: Callable[..., MockConfigEntry],
) -> None:
    entry = make_entry("sonarr")
    entry.add_to_hass(hass)
    aioclient_mock.get(f"{URLS['sonarr']}/system/status", exc=TimeoutError())
    aioclient_mock.get(f"{URLS['sonarr']}/health", json=[])
    await hass.config_entries.async_setup(entry.entry_id)
    assert entry.state is ConfigEntryState.SETUP_RETRY


async def test_setup_auth_failed_starts_reauth(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    make_entry: Callable[..., MockConfigEntry],
) -> None:
    entry = make_entry("sonarr")
    entry.add_to_hass(hass)
    aioclient_mock.get(f"{URLS['sonarr']}/system/status", status=401)
    aioclient_mock.get(f"{URLS['sonarr']}/health", status=401)
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.state is ConfigEntryState.SETUP_ERROR
    flows = hass.config_entries.flow.async_progress()
    assert len(flows) == 1
    assert flows[0]["context"]["source"] == SOURCE_REAUTH


async def test_diagnostics(
    hass: HomeAssistant,
    hass_client,
    aioclient_mock: AiohttpClientMocker,
    make_entry: Callable[..., MockConfigEntry],
) -> None:
    entry = make_entry("sonarr")
    entry.add_to_hass(hass)
    mock_sonarr(aioclient_mock)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    diag = await get_diagnostics_for_config_entry(hass, hass_client, entry)
    text = str(diag)
    assert API_KEY not in text
    assert "192.0.2.10" not in text
    assert "/config" not in text
    assert diag["app_type"] == "sonarr"
    status = diag["coordinators"]["status"]
    assert status["data"]["status"]["version"] == "4.0.20.3014"


async def test_diagnostics_prowlarr_hides_indexer_settings(
    hass: HomeAssistant,
    hass_client,
    aioclient_mock: AiohttpClientMocker,
    make_entry: Callable[..., MockConfigEntry],
) -> None:
    entry = make_entry("prowlarr")
    entry.add_to_hass(hass)
    mock_prowlarr(aioclient_mock)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    diag = await get_diagnostics_for_config_entry(hass, hass_client, entry)
    assert "secret-indexer-key" not in str(diag)
    indexers = diag["coordinators"]["indexers"]["data"]
    assert indexers["indexers"][0] == {
        "id": 1,
        "name": "Already Added",
        "definitionName": "alreadyadded",
        "enable": True,
        "privacy": "public",
    }
    assert len(diag["coordinators"]["unadded"]["data"]) == 3
