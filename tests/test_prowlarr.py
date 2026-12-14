"""Tests for the Prowlarr entities, buttons and action."""

from __future__ import annotations

from collections.abc import Callable

from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers import entity_registry as er
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.test_util.aiohttp import (
    AiohttpClientMocker,
)

from custom_components.haarr.const import DOMAIN
from custom_components.haarr.prowlarr import UnaddedFilter, unadded_indexers

from .conftest import URLS, load_fixture, mock_prowlarr, mock_sonarr

BASE = URLS["prowlarr"]


def _names(flt: UnaddedFilter) -> list[str]:
    return [
        item["name"]
        for item in unadded_indexers(
            load_fixture("prowlarr_indexers.json"),
            load_fixture("prowlarr_schema.json"),
            flt,
        )
    ]


def test_unadded_filter_default() -> None:
    # Sorted case-insensitively; added ones are matched on name and definition.
    assert _names(UnaddedFilter()) == ["alpha public", "Usenet Index", "Zeta Public"]


def test_unadded_filter_options() -> None:
    flt = UnaddedFilter.from_options(
        {"languages": ["", "DE"], "exclude_adult": False, "include_semi_private": True}
    )
    assert flt.languages == ("de",)
    assert _names(flt) == ["German One"]
    everything = _names(UnaddedFilter(languages=(), exclude_adult=False))
    assert "Adult One" in everything
    assert "Semi One" not in everything
    assert "Semi One" in _names(UnaddedFilter(include_semi_private=True))


def test_unadded_item_shape() -> None:
    items = unadded_indexers(
        [], load_fixture("prowlarr_schema.json"), UnaddedFilter(languages=("fr",))
    )
    assert items == [
        {
            "name": "alpha public",
            "definition_name": "alphapublic",
            "url": "https://alpha.example.com/",
            "language": "fr-FR",
            "protocol": "torrent",
            "privacy": "public",
        }
    ]


@pytest.fixture
async def prowlarr_entry(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    make_entry: Callable[..., MockConfigEntry],
) -> MockConfigEntry:
    """Set up a Prowlarr entry."""
    entry = make_entry("prowlarr")
    entry.add_to_hass(hass)
    mock_prowlarr(aioclient_mock)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


def _entity_id(hass: HomeAssistant, domain: str, entry: MockConfigEntry, key: str):
    return er.async_get(hass).async_get_entity_id(
        domain, DOMAIN, f"{entry.entry_id}_{key}"
    )


async def test_sensors(hass: HomeAssistant, prowlarr_entry: MockConfigEntry) -> None:
    state = hass.states.get(
        _entity_id(hass, "sensor", prowlarr_entry, "unadded_indexers")
    )
    assert state.state == "3"
    assert [i["name"] for i in state.attributes["indexers"]] == [
        "alpha public",
        "Usenet Index",
        "Zeta Public",
    ]
    assert state.attributes["indexers"][1]["url"] == "https://usenet.example.com/"

    state = hass.states.get(
        _entity_id(hass, "sensor", prowlarr_entry, "active_indexers")
    )
    assert state.state == "2"

    state = hass.states.get(
        _entity_id(hass, "sensor", prowlarr_entry, "failing_indexers")
    )
    assert state.state == "2"
    assert state.attributes["indexers"] == [
        {
            "name": "#99",
            "disabled_till": "2099-01-01T00:00:00Z",
            "most_recent_failure": None,
            "initial_failure": None,
        },
        {
            "name": "My custom name",
            "disabled_till": "2099-01-01T00:00:00Z",
            "most_recent_failure": "2026-12-14T10:00:00Z",
            "initial_failure": "2026-12-14T09:00:00Z",
        },
    ]


async def test_buttons(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    prowlarr_entry: MockConfigEntry,
) -> None:
    aioclient_mock.post(f"{BASE}/indexer/testall", status=400, json=[{"id": 2}])
    aioclient_mock.post(f"{BASE}/command", json={"id": 7})

    calls = aioclient_mock.call_count
    await hass.services.async_call(
        "button",
        "press",
        {"entity_id": _entity_id(hass, "button", prowlarr_entry, "test_all_indexers")},
        blocking=True,
    )
    assert aioclient_mock.call_count > calls

    await hass.services.async_call(
        "button",
        "press",
        {"entity_id": _entity_id(hass, "button", prowlarr_entry, "sync_applications")},
        blocking=True,
    )
    method, url, body, _headers = aioclient_mock.mock_calls[-1]
    assert (method, str(url)) == ("POST", f"{BASE}/command")
    assert body == {"name": "ApplicationIndexerSync"}

    calls = aioclient_mock.call_count
    await hass.services.async_call(
        "button",
        "press",
        {"entity_id": _entity_id(hass, "button", prowlarr_entry, "refresh")},
        blocking=True,
    )
    await hass.async_block_till_done()
    assert aioclient_mock.call_count >= calls + 4


async def test_button_error(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    prowlarr_entry: MockConfigEntry,
) -> None:
    aioclient_mock.post(f"{BASE}/command", status=500)
    with pytest.raises(HomeAssistantError) as err:
        await hass.services.async_call(
            "button",
            "press",
            {
                "entity_id": _entity_id(
                    hass, "button", prowlarr_entry, "sync_applications"
                )
            },
            blocking=True,
        )
    assert err.value.translation_key == "action_failed"


async def test_action_get_unadded_indexers(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    prowlarr_entry: MockConfigEntry,
) -> None:
    response = await hass.services.async_call(
        DOMAIN,
        "get_unadded_indexers",
        {"config_entry_id": prowlarr_entry.entry_id, "languages": ["de"]},
        blocking=True,
        return_response=True,
    )
    assert response["count"] == 1
    assert response["indexers"][0]["name"] == "German One"

    aioclient_mock.clear_requests()
    aioclient_mock.get(f"{BASE}/indexer", exc=TimeoutError())
    aioclient_mock.get(f"{BASE}/indexer/schema", json=[])
    with pytest.raises(HomeAssistantError) as err:
        await hass.services.async_call(
            DOMAIN,
            "get_unadded_indexers",
            {"config_entry_id": prowlarr_entry.entry_id},
            blocking=True,
            return_response=True,
        )
    assert err.value.translation_key == "action_failed"


async def test_action_validation(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    prowlarr_entry: MockConfigEntry,
    make_entry: Callable[..., MockConfigEntry],
) -> None:
    async def call(entry_id: str) -> None:
        await hass.services.async_call(
            DOMAIN,
            "get_unadded_indexers",
            {"config_entry_id": entry_id},
            blocking=True,
            return_response=True,
        )

    with pytest.raises(ServiceValidationError) as err:
        await call("missing")
    assert err.value.translation_key == "entry_not_found"

    sonarr = make_entry("sonarr")
    sonarr.add_to_hass(hass)
    with pytest.raises(ServiceValidationError) as err:
        await call(sonarr.entry_id)
    assert err.value.translation_key == "entry_not_loaded"

    mock_sonarr(aioclient_mock, health=[])
    assert await hass.config_entries.async_setup(sonarr.entry_id)
    await hass.async_block_till_done()
    with pytest.raises(ServiceValidationError) as err:
        await call(sonarr.entry_id)
    assert err.value.translation_key == "wrong_entry_app"


async def test_options_reload(
    hass: HomeAssistant, prowlarr_entry: MockConfigEntry
) -> None:
    result = await hass.config_entries.options.async_init(prowlarr_entry.entry_id)
    result = await hass.config_entries.options.async_configure(
        result["flow_id"],
        {
            "status_interval": 15,
            "unadded_interval": 12,
            "languages": ["de"],
            "exclude_adult": True,
            "include_semi_private": False,
        },
    )
    await hass.async_block_till_done()
    coordinator = prowlarr_entry.runtime_data.coordinators["unadded"]
    assert coordinator.update_interval.total_seconds() == 12 * 3600
    assert [i["name"] for i in coordinator.data] == ["German One"]
