"""Tests for the HAarr config flow."""

from __future__ import annotations

from collections.abc import Callable

from homeassistant.config_entries import SOURCE_USER
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.test_util.aiohttp import (
    AiohttpClientMocker,
)

from custom_components.haarr.const import CONF_APP_TYPE, CONF_STATUS_INTERVAL, DOMAIN

from .conftest import API_KEY, SONARR_URL, URLS, entry_data, load_fixture, mock_status

USER_INPUT = {
    CONF_APP_TYPE: "sonarr",
    "url": f"{SONARR_URL}/",
    "api_key": API_KEY,
    "verify_ssl": True,
}


async def test_user_flow(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker
) -> None:
    mock_status(aioclient_mock, "sonarr")
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}
    )
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "user"

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], USER_INPUT
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "Sonarr"
    assert result["data"] == entry_data("sonarr")
    assert result["result"].unique_id == f"sonarr_{SONARR_URL}"


@pytest.mark.parametrize(
    ("mock_kwargs", "user_input", "error"),
    [
        ({"status": 401}, {}, {"base": "invalid_auth"}),
        ({"exc": TimeoutError()}, {}, {"base": "cannot_connect"}),
        ({"status": 404}, {}, {"base": "wrong_app"}),
        ({"json": load_fixture("prowlarr_status.json")}, {}, {"base": "wrong_app"}),
        (
            {"json": {"appName": "Sonarr", "version": "3.0.10.1567"}},
            {},
            {"base": "unsupported_version"},
        ),
        ({"status": 500}, {}, {"base": "unknown"}),
        ({"status": 200}, {"url": "not a url"}, {"url": "invalid_url"}),
    ],
)
async def test_user_flow_errors(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    mock_kwargs: dict,
    user_input: dict,
    error: dict,
) -> None:
    aioclient_mock.get(f"{URLS['sonarr']}/system/status", **mock_kwargs)
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {**USER_INPUT, **user_input}
    )
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == error

    # The user can fix the problem and finish.
    aioclient_mock.clear_requests()
    mock_status(aioclient_mock, "sonarr")
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], USER_INPUT
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY


async def test_already_configured(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    make_entry: Callable[..., MockConfigEntry],
) -> None:
    make_entry("sonarr").add_to_hass(hass)
    mock_status(aioclient_mock, "sonarr")
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], USER_INPUT
    )
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "already_configured"


async def test_reauth(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    make_entry: Callable[..., MockConfigEntry],
) -> None:
    entry = make_entry("sonarr")
    entry.add_to_hass(hass)
    aioclient_mock.get(f"{URLS['sonarr']}/system/status", status=401)
    result = await entry.start_reauth_flow(hass)
    assert result["step_id"] == "reauth_confirm"

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"api_key": "wrong"}
    )
    assert result["errors"] == {"base": "invalid_auth"}

    aioclient_mock.clear_requests()
    mock_status(aioclient_mock, "sonarr")
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"api_key": "new-key"}
    )
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "reauth_successful"
    assert entry.data["api_key"] == "new-key"


async def test_reconfigure(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    make_entry: Callable[..., MockConfigEntry],
) -> None:
    entry = make_entry("sonarr")
    entry.add_to_hass(hass)
    new_url = "https://media.example.com/sonarr"
    aioclient_mock.get(
        f"{new_url}/api/v3/system/status", json=load_fixture("sonarr_status.json")
    )
    aioclient_mock.get(f"{new_url}/api/v3/health", json=[])
    mock_status(aioclient_mock, "sonarr")

    result = await entry.start_reconfigure_flow(hass)
    assert result["step_id"] == "reconfigure"
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"url": new_url, "verify_ssl": False}
    )
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "reconfigure_successful"
    assert entry.data["url"] == new_url
    assert entry.data["api_key"] == API_KEY  # kept when left empty
    assert entry.data["verify_ssl"] is False
    assert entry.unique_id == f"sonarr_{new_url}"


async def test_reconfigure_errors_and_duplicate(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    make_entry: Callable[..., MockConfigEntry],
) -> None:
    entry = make_entry("sonarr")
    entry.add_to_hass(hass)
    other = MockConfigEntry(
        domain=DOMAIN,
        unique_id="sonarr_http://192.0.2.20:8989",
        data={**entry_data("sonarr"), "url": "http://192.0.2.20:8989"},
    )
    other.add_to_hass(hass)

    aioclient_mock.get(f"{URLS['sonarr']}/system/status", status=401)
    result = await entry.start_reconfigure_flow(hass)
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"url": SONARR_URL, "api_key": "bad", "verify_ssl": True}
    )
    assert result["errors"] == {"base": "invalid_auth"}

    aioclient_mock.get(
        "http://192.0.2.20:8989/api/v3/system/status",
        json=load_fixture("sonarr_status.json"),
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"url": "http://192.0.2.20:8989", "verify_ssl": True}
    )
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "already_configured"


async def test_options_flow(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    make_entry: Callable[..., MockConfigEntry],
) -> None:
    entry = make_entry("sonarr")
    entry.add_to_hass(hass)
    mock_status(aioclient_mock, "sonarr")
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert result["type"] is FlowResultType.FORM
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {CONF_STATUS_INTERVAL: 30}
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    await hass.async_block_till_done()
    assert entry.options[CONF_STATUS_INTERVAL] == 30
    assert entry.runtime_data.status.update_interval.total_seconds() == 1800
