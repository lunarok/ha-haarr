"""Common fixtures for the HAarr tests."""

from __future__ import annotations

from collections.abc import Callable
import json
from pathlib import Path
from typing import Any

import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.test_util.aiohttp import (
    AiohttpClientMocker,
)

from custom_components.haarr.const import CONF_APP_TYPE, DOMAIN

FIXTURES = Path(__file__).parent / "fixtures"

PROWLARR_URL = "http://192.0.2.10:9696"
SONARR_URL = "http://192.0.2.10:8989"
RADARR_URL = "http://192.0.2.10:7878"
API_KEY = "0123456789abcdef0123456789abcdef"
URLS = {
    "prowlarr": f"{PROWLARR_URL}/api/v1",
    "sonarr": f"{SONARR_URL}/api/v3",
    "radarr": f"{RADARR_URL}/api/v3",
}
APP_URLS = {"prowlarr": PROWLARR_URL, "sonarr": SONARR_URL, "radarr": RADARR_URL}


def load_fixture(name: str) -> Any:
    """Load a JSON fixture."""
    return json.loads((FIXTURES / name).read_text("utf-8"))


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations: None) -> None:
    """Enable loading the custom integration in every test."""


def entry_data(app: str) -> dict[str, Any]:
    """Return the data of a config entry for one application."""
    return {
        CONF_APP_TYPE: app,
        "url": APP_URLS[app],
        "api_key": API_KEY,
        "verify_ssl": True,
    }


@pytest.fixture
def make_entry() -> Callable[..., MockConfigEntry]:
    """Return a factory of config entries."""

    def _make(app: str = "prowlarr", **kwargs: Any) -> MockConfigEntry:
        data = entry_data(app)
        return MockConfigEntry(
            domain=DOMAIN,
            title=app.capitalize(),
            unique_id=f"{app}_{data['url']}",
            data=data,
            **kwargs,
        )

    return _make


def mock_status(
    aioclient_mock: AiohttpClientMocker,
    app: str,
    *,
    health: list[dict[str, Any]] | None = None,
) -> None:
    """Mock /system/status and /health of an application."""
    base = URLS[app]
    aioclient_mock.get(f"{base}/system/status", json=load_fixture(f"{app}_status.json"))
    aioclient_mock.get(
        f"{base}/health", json=load_fixture("health.json") if health is None else health
    )
    aioclient_mock.get(
        f"{base}/indexerstatus", json=load_fixture("prowlarr_indexerstatus.json")
    )
    aioclient_mock.get(
        f"{base}/indexerstats", json=load_fixture("prowlarr_indexerstats.json")
    )
    aioclient_mock.get(
        f"{base}/applications", json=load_fixture("prowlarr_applications.json")
    )


def mock_prowlarr(aioclient_mock: AiohttpClientMocker, **kwargs: Any) -> None:
    """Mock every endpoint read by a Prowlarr entry."""
    mock_status(aioclient_mock, "prowlarr", **kwargs)
    base = URLS["prowlarr"]
    aioclient_mock.get(f"{base}/indexer", json=load_fixture("prowlarr_indexers.json"))
    aioclient_mock.get(
        f"{base}/indexer/schema", json=load_fixture("prowlarr_schema.json")
    )
    aioclient_mock.get(
        f"{base}/indexerstatus", json=load_fixture("prowlarr_indexerstatus.json")
    )


def mock_sonarr(aioclient_mock: AiohttpClientMocker, **kwargs: Any) -> None:
    """Mock every endpoint read by a Sonarr entry."""
    mock_status(aioclient_mock, "sonarr", **kwargs)
    base = URLS["sonarr"]
    for path, name in (
        ("calendar", "sonarr_calendar.json"),
        ("wanted/missing", "sonarr_wanted.json"),
        ("queue", "sonarr_queue.json"),
        ("series", "sonarr_series.json"),
        ("rootfolder", "sonarr_rootfolder.json"),
        ("diskspace", "sonarr_diskspace.json"),
    ):
        aioclient_mock.get(f"{base}/{path}", json=load_fixture(name))


def mock_radarr(aioclient_mock: AiohttpClientMocker, **kwargs: Any) -> None:
    """Mock every endpoint read by a Radarr entry."""
    mock_status(aioclient_mock, "radarr", **kwargs)
    base = URLS["radarr"]
    for path, name in (
        ("calendar", "radarr_calendar.json"),
        ("movie", "radarr_movies.json"),
        ("queue", "radarr_queue.json"),
        ("rootfolder", "sonarr_rootfolder.json"),
        ("diskspace", "sonarr_diskspace.json"),
    ):
        aioclient_mock.get(f"{base}/{path}", json=load_fixture(name))
