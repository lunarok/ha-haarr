"""Tests for the *arr API client."""

from __future__ import annotations

import aiohttp
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
import pytest
from pytest_homeassistant_custom_component.test_util.aiohttp import (
    AiohttpClientMocker,
)

from custom_components.haarr.api import (
    ArrAuthError,
    ArrConnectionError,
    ArrNotFoundError,
    ArrResponseError,
    ProwlarrClient,
    SonarrClient,
    UnsupportedVersionError,
    WrongApplicationError,
    normalize_url,
    parse_version,
)

from .conftest import API_KEY, PROWLARR_URL, SONARR_URL, URLS


@pytest.mark.parametrize(
    ("url", "expected"),
    [
        ("http://192.0.2.10:8989/", "http://192.0.2.10:8989"),
        (" HTTPS://Example.COM/sonarr/ ", "https://example.com/sonarr"),
        ("http://example.com:80", "http://example.com"),
    ],
)
def test_normalize_url(url: str, expected: str) -> None:
    assert normalize_url(url) == expected


@pytest.mark.parametrize("url", ["example.com", "", "http://"])
def test_normalize_url_invalid(url: str) -> None:
    with pytest.raises(ValueError, match="Invalid URL"):
        normalize_url(url)


def test_parse_version() -> None:
    assert parse_version("4.0.20.3014-ls9") == (4, 0, 20, 3014)
    assert parse_version("") == ()


def test_check_status() -> None:
    client = SonarrClient(None, SONARR_URL, API_KEY)  # type: ignore[arg-type]
    client.check_status({"appName": "Sonarr", "version": "4.0.1"})
    with pytest.raises(WrongApplicationError):
        client.check_status({"appName": "Radarr", "version": "5.0"})
    with pytest.raises(UnsupportedVersionError):
        client.check_status({"appName": "Sonarr", "version": "3.0.10"})
    assert client.app_name == "Sonarr"


@pytest.mark.parametrize(
    ("kwargs", "error"),
    [
        ({"status": 401}, ArrAuthError),
        ({"status": 403}, ArrAuthError),
        ({"status": 404}, ArrNotFoundError),
        ({"status": 500}, ArrResponseError),
        ({"text": "not json"}, ArrResponseError),
        ({"json": ["not", "a", "dict"]}, ArrResponseError),
        ({"exc": TimeoutError()}, ArrConnectionError),
        ({"exc": aiohttp.ClientError("boom")}, ArrConnectionError),
    ],
)
async def test_errors(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    kwargs: dict,
    error: type[Exception],
) -> None:
    aioclient_mock.get(f"{URLS['prowlarr']}/system/status", **kwargs)
    client = ProwlarrClient(async_get_clientsession(hass), PROWLARR_URL, API_KEY)
    with pytest.raises(error):
        await client.async_get_system_status()


async def test_health_and_command(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker
) -> None:
    aioclient_mock.get(f"{URLS['sonarr']}/health", json={"unexpected": True})
    aioclient_mock.post(f"{URLS['sonarr']}/command", json={"id": 1, "name": "RssSync"})
    client = SonarrClient(async_get_clientsession(hass), SONARR_URL, API_KEY)
    assert await client.async_get_health() == []
    assert await client.async_command("RssSync") == {"id": 1, "name": "RssSync"}
    _method, _url, body, headers = aioclient_mock.mock_calls[-1]
    assert body == {"name": "RssSync"}
    assert headers["X-Api-Key"] == API_KEY


async def test_no_content(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker
) -> None:
    aioclient_mock.post(f"{URLS['sonarr']}/command", status=204)
    client = SonarrClient(async_get_clientsession(hass), SONARR_URL, API_KEY)
    assert await client.async_command("RssSync") is None


def test_wiki_url_formats() -> None:
    from custom_components.haarr.issues import wiki_url

    assert wiki_url({"wikiUrl": {"fullUri": "https://example.com/a"}}) == (
        "https://example.com/a"
    )
    assert wiki_url({"wikiUrl": "https://example.com/b"}) == "https://example.com/b"
    assert wiki_url({"wikiUrl": ""}) is None
    assert wiki_url({}) is None
