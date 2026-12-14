"""Tests for adding a public indexer to Prowlarr (haarr.add_indexer)."""

from __future__ import annotations

from collections.abc import Callable
import json

from homeassistant.core import Context, HomeAssistant
from homeassistant.exceptions import (
    HomeAssistantError,
    ServiceValidationError,
    Unauthorized,
)
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry, MockUser
from pytest_homeassistant_custom_component.test_util.aiohttp import (
    AiohttpClientMocker,
)

from custom_components.haarr.const import DOMAIN
from custom_components.haarr.prowlarr import find_definition, new_indexer

from .conftest import URLS, load_fixture, mock_prowlarr

PROWLARR = URLS["prowlarr"]
DEFINITION = {
    "id": 0,
    "name": "Zeta Public",
    "definitionName": "zetapublic",
    "privacy": "public",
    "indexerUrls": ["https://zeta.example.com/", "https://zeta2.example.com/"],
    "enable": False,
    "fields": [
        {"name": "definitionFile", "value": "zetapublic"},
        {"name": "baseUrl", "type": "select"},
        "not a field",
    ],
}


def test_find_definition() -> None:
    definitions = load_fixture("prowlarr_schema.json")
    assert find_definition(definitions, "ZetaPublic")["name"] == "Zeta Public"
    assert find_definition(definitions, "alpha public")["definitionName"] == (
        "alphapublic"
    )
    assert find_definition(definitions, "missing") is None


def test_new_indexer() -> None:
    body = new_indexer(DEFINITION, 3)
    assert "id" not in body
    assert body["enable"] is True
    assert body["appProfileId"] == 3
    assert body["priority"] == 25
    assert body["tags"] == []
    assert body["fields"] == [
        {"name": "definitionFile", "value": "zetapublic"},
        {"name": "baseUrl", "type": "select", "value": "https://zeta.example.com/"},
    ]
    # The definition itself is left untouched.
    assert DEFINITION["fields"][1] == {"name": "baseUrl", "type": "select"}


async def _setup(
    hass: HomeAssistant,
    make_entry: Callable[..., MockConfigEntry],
    aioclient_mock: AiohttpClientMocker,
) -> MockConfigEntry:
    mock_prowlarr(aioclient_mock)
    aioclient_mock.get(f"{PROWLARR}/appprofile", json=[{"id": 4}, {"id": 1}])
    entry = make_entry("prowlarr")
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


async def test_add_indexer(
    hass: HomeAssistant,
    make_entry: Callable[..., MockConfigEntry],
    aioclient_mock: AiohttpClientMocker,
) -> None:
    entry = await _setup(hass, make_entry, aioclient_mock)
    aioclient_mock.post(f"{PROWLARR}/indexer", json={"id": 42, "name": "Zeta Public"})
    reads = aioclient_mock.call_count
    result = await hass.services.async_call(
        DOMAIN,
        "add_indexer",
        {"config_entry_id": entry.entry_id, "name": "zetapublic"},
        blocking=True,
        return_response=True,
    )
    assert result == {"id": 42, "name": "Zeta Public"}
    _method, url, data, _ = next(
        call for call in aioclient_mock.mock_calls if call[0] == "POST"
    )
    assert str(url) == f"{PROWLARR}/indexer"
    body = data if isinstance(data, dict) else json.loads(data)
    assert body["definitionName"] == "zetapublic"
    assert body["enable"] is True
    assert body["appProfileId"] == 1
    # The lists are read again.
    await hass.async_block_till_done()
    assert aioclient_mock.call_count > reads + 4


@pytest.mark.parametrize(
    ("name", "key"),
    [
        ("nothing", "indexer_not_found"),
        ("privateone", "indexer_not_public"),
        ("Semi One", "indexer_not_public"),
        ("alreadyadded", "indexer_already_added"),
    ],
)
async def test_add_indexer_refused(
    hass: HomeAssistant,
    make_entry: Callable[..., MockConfigEntry],
    aioclient_mock: AiohttpClientMocker,
    name: str,
    key: str,
) -> None:
    entry = await _setup(hass, make_entry, aioclient_mock)
    with pytest.raises(ServiceValidationError) as err:
        await hass.services.async_call(
            DOMAIN,
            "add_indexer",
            {"config_entry_id": entry.entry_id, "name": name},
            blocking=True,
        )
    assert err.value.translation_key == key


async def test_add_indexer_no_profile(
    hass: HomeAssistant,
    make_entry: Callable[..., MockConfigEntry],
    aioclient_mock: AiohttpClientMocker,
) -> None:
    mock_prowlarr(aioclient_mock)
    aioclient_mock.get(f"{PROWLARR}/appprofile", json=[])
    entry = make_entry("prowlarr")
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    with pytest.raises(ServiceValidationError) as err:
        await hass.services.async_call(
            DOMAIN,
            "add_indexer",
            {"config_entry_id": entry.entry_id, "name": "zetapublic"},
            blocking=True,
        )
    assert err.value.translation_key == "no_app_profile"


@pytest.mark.parametrize(
    ("answer", "message"),
    [
        (
            [{"propertyName": "", "errorMessage": "Unable to connect to indexer"}],
            "Unable to connect to indexer",
        ),
        ({"message": "Bad request"}, "Bad request"),
    ],
)
async def test_add_indexer_validation_failed(
    hass: HomeAssistant,
    make_entry: Callable[..., MockConfigEntry],
    aioclient_mock: AiohttpClientMocker,
    answer: object,
    message: str,
) -> None:
    entry = await _setup(hass, make_entry, aioclient_mock)
    aioclient_mock.post(f"{PROWLARR}/indexer", status=400, json=answer)
    with pytest.raises(HomeAssistantError) as err:
        await hass.services.async_call(
            DOMAIN,
            "add_indexer",
            {"config_entry_id": entry.entry_id, "name": "zetapublic"},
            blocking=True,
        )
    assert err.value.translation_key == "indexer_refused"
    assert err.value.translation_placeholders["error"] == message


async def test_add_indexer_connection_failed(
    hass: HomeAssistant,
    make_entry: Callable[..., MockConfigEntry],
    aioclient_mock: AiohttpClientMocker,
) -> None:
    entry = await _setup(hass, make_entry, aioclient_mock)
    aioclient_mock.post(f"{PROWLARR}/indexer", status=500)
    with pytest.raises(HomeAssistantError) as err:
        await hass.services.async_call(
            DOMAIN,
            "add_indexer",
            {"config_entry_id": entry.entry_id, "name": "zetapublic"},
            blocking=True,
        )
    assert err.value.translation_key == "action_failed"


async def test_add_indexer_admin_only(
    hass: HomeAssistant,
    make_entry: Callable[..., MockConfigEntry],
    aioclient_mock: AiohttpClientMocker,
    hass_read_only_user: MockUser,
) -> None:
    entry = await _setup(hass, make_entry, aioclient_mock)
    with pytest.raises(Unauthorized):
        await hass.services.async_call(
            DOMAIN,
            "add_indexer",
            {"config_entry_id": entry.entry_id, "name": "zetapublic"},
            blocking=True,
            context=Context(user_id=hass_read_only_user.id),
        )
