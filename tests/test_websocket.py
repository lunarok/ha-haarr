"""Tests for the card data websocket commands and the card file."""

from __future__ import annotations

from collections.abc import Callable
import re

from freezegun.api import FrozenDateTimeFactory
from homeassistant.components.frontend import DATA_EXTRA_MODULE_URL
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.setup import async_setup_component
from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.test_util.aiohttp import (
    AiohttpClientMocker,
)
from pytest_homeassistant_custom_component.typing import (
    ClientSessionGenerator,
    WebSocketGenerator,
)

from custom_components.haarr import card
from custom_components.haarr.const import DOMAIN
from custom_components.haarr.sonarr import poster_url, root_folder_space

from .conftest import URLS, mock_prowlarr, mock_sonarr

NOW = "2026-12-14T12:00:00+00:00"


async def _setup(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    make_entry: Callable[..., MockConfigEntry],
    freezer: FrozenDateTimeFactory,
) -> tuple[MockConfigEntry, MockConfigEntry]:
    await hass.config.async_set_time_zone("Europe/Paris")
    freezer.move_to(NOW)
    mock_prowlarr(aioclient_mock)
    mock_sonarr(aioclient_mock)
    prowlarr = make_entry("prowlarr")
    sonarr = make_entry("sonarr")
    for entry in (prowlarr, sonarr):
        entry.add_to_hass(hass)
        assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return prowlarr, sonarr


def test_poster_url() -> None:
    assert poster_url({}) is None
    assert poster_url({"images": [{"coverType": "poster", "url": "/x"}]}) is None
    assert (
        poster_url(
            {"images": [{"coverType": "poster", "remoteUrl": "https://example.com/p"}]}
        )
        == "https://example.com/p"
    )


def test_root_folder_space() -> None:
    disks = [
        {"path": "/", "freeSpace": 10, "totalSpace": 100},
        {"path": "/data", "freeSpace": 50, "totalSpace": 200},
    ]
    assert root_folder_space(
        [{"path": "/data/tv", "freeSpace": 40}, {"path": "/other"}, {"path": ""}],
        disks,
    ) == [
        {"path": "/data/tv", "free": 40, "total": 200, "free_percent": 20.0},
        {"path": "/other", "free": 10, "total": 100, "free_percent": 10.0},
    ]
    assert root_folder_space([{"path": "/x", "freeSpace": 5}], []) == [
        {"path": "/x", "free": 5, "total": None, "free_percent": None}
    ]


async def test_entries_and_card_data(
    hass: HomeAssistant,
    hass_ws_client: WebSocketGenerator,
    aioclient_mock: AiohttpClientMocker,
    make_entry: Callable[..., MockConfigEntry],
    freezer: FrozenDateTimeFactory,
) -> None:
    # Serve the card before the test server starts (its router is then frozen),
    # and authenticate before freezing the time (the token is issued now).
    assert await async_setup_component(hass, DOMAIN, {})
    client = await hass_ws_client(hass)
    prowlarr, sonarr = await _setup(hass, aioclient_mock, make_entry, freezer)

    await client.send_json_auto_id({"type": "haarr/entries"})
    response = await client.receive_json()
    assert response["success"]
    assert {(e["title"], e["app_type"], e["loaded"]) for e in response["result"]} == {
        ("Prowlarr", "prowlarr", True),
        ("Sonarr", "sonarr", True),
    }

    await client.send_json_auto_id(
        {"type": "haarr/card_data", "entry_id": prowlarr.entry_id}
    )
    result = (await client.receive_json())["result"]
    assert result["app_type"] == "prowlarr"
    assert result["available"] is True
    assert result["entities"]["button.test_all_indexers"].startswith("button.")
    assert result["entities"]["sensor.unadded_indexers"].startswith("sensor.")
    data = result["prowlarr"]
    assert [i["name"] for i in data["unadded"]] == [
        "alpha public",
        "Usenet Index",
        "Zeta Public",
    ]
    assert data["active"] >= 0
    assert data["total"] >= data["active"]
    assert isinstance(data["failing"], list)
    assert "sonarr" not in result

    await client.send_json_auto_id(
        {"type": "haarr/card_data", "entry_id": sonarr.entry_id}
    )
    result = (await client.receive_json())["result"]
    data = result["sonarr"]
    upcoming = {s["series"]: s for s in data["upcoming"]}
    assert upcoming["Example Show"]["poster"] == (
        "https://artworks.example.com/posters/1.jpg"
    )
    assert upcoming["Example Show"]["air_date"] == "2026-12-16T02:00:00+00:00"
    assert upcoming["Another Series"]["poster"] is None
    assert data["upcoming_episodes"] == 2
    assert data["wanted_total"] == 4
    assert data["disk_space"][0]["path"] == "/tv"
    assert data["disk_space"][0]["free_percent"] == 25.0
    assert data["disk_space"][1] == {
        "path": "/anime",
        "free": 20000000000,
        "total": 100000000000,
        "free_percent": 20.0,
    }
    assert isinstance(data["queue"], list)
    assert result["entities"]["button.search_missing"].startswith("button.")


async def test_card_data_errors(
    hass: HomeAssistant,
    hass_ws_client: WebSocketGenerator,
    aioclient_mock: AiohttpClientMocker,
    make_entry: Callable[..., MockConfigEntry],
    freezer: FrozenDateTimeFactory,
) -> None:
    # Serve the card before the test server starts (its router is then frozen),
    # and authenticate before freezing the time (the token is issued now).
    assert await async_setup_component(hass, DOMAIN, {})
    client = await hass_ws_client(hass)
    prowlarr, sonarr = await _setup(hass, aioclient_mock, make_entry, freezer)

    await client.send_json_auto_id({"type": "haarr/card_data", "entry_id": "nope"})
    response = await client.receive_json()
    assert response["error"]["code"] == "not_found"

    await hass.config_entries.async_unload(prowlarr.entry_id)
    assert prowlarr.state is ConfigEntryState.NOT_LOADED
    await client.send_json_auto_id(
        {"type": "haarr/card_data", "entry_id": prowlarr.entry_id}
    )
    response = await client.receive_json()
    assert response["error"]["code"] == "not_loaded"

    # A failed refresh: the card gets None instead of stale lists.
    aioclient_mock.clear_requests()
    aioclient_mock.get(f"{URLS['sonarr']}/system/status", status=500)
    aioclient_mock.get(f"{URLS['sonarr']}/calendar", status=500)
    aioclient_mock.get(f"{URLS['sonarr']}/queue", status=500)
    runtime = sonarr.runtime_data
    await runtime.status.async_refresh()
    for coordinator in runtime.coordinators.values():
        await coordinator.async_refresh()
    await client.send_json_auto_id(
        {"type": "haarr/card_data", "entry_id": sonarr.entry_id}
    )
    result = (await client.receive_json())["result"]
    assert result["available"] is False
    assert result["version"] is None
    assert result["sonarr"]["upcoming"] is None
    assert result["sonarr"]["queue"] is None


async def test_card_is_served(
    hass: HomeAssistant,
    hass_client: ClientSessionGenerator,
) -> None:
    # The frontend itself is not installed in the tests: fake what it provides.
    hass.config.components.add("frontend")
    hass.data[DATA_EXTRA_MODULE_URL] = set()
    assert await async_setup_component(hass, DOMAIN, {})
    await hass.async_block_till_done()

    url = hass.data[card.DATA_CARD_URL]
    assert re.fullmatch(r"/haarr_static/[0-9a-f]{12}/haarr-card\.js", url)
    assert url in hass.data[DATA_EXTRA_MODULE_URL]
    # Registered once.
    assert await card.async_register_card(hass) == url

    client = await hass_client()
    response = await client.get(url)
    assert response.status == 200
    assert "haarr-card" in await response.text()


async def test_card_missing(hass: HomeAssistant, monkeypatch, tmp_path) -> None:
    await async_setup_component(hass, "http", {})
    monkeypatch.setattr(card, "CARD_FILE", tmp_path / "missing.js")
    assert await card.async_register_card(hass) is None


async def test_card_without_http(hass: HomeAssistant, monkeypatch) -> None:
    monkeypatch.setattr(hass, "http", None)
    assert await card.async_register_card(hass) is None
