"""Serve the HAarr Lovelace card and load it in the frontend."""

from __future__ import annotations

import hashlib
from pathlib import Path

from homeassistant.components.frontend import add_extra_js_url
from homeassistant.components.http import StaticPathConfig
from homeassistant.core import HomeAssistant

from .const import DOMAIN, LOGGER

CARD_FILE = Path(__file__).parent / "frontend" / "haarr-card.js"
DATA_CARD_URL = f"{DOMAIN}_card_url"


def _file_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:12]


async def async_register_card(hass: HomeAssistant) -> str | None:
    """Serve the card under a versioned path and load it on every dashboard.

    The path holds a hash of the file, so that browsers load a new version of
    the card as soon as the integration is updated. No Lovelace resource is
    needed. Returns the address of the card, or None if it was not served.
    """
    if DATA_CARD_URL in hass.data:
        return hass.data[DATA_CARD_URL]
    if hass.http is None:
        return None
    try:
        digest = await hass.async_add_executor_job(_file_hash, CARD_FILE)
    except OSError:
        LOGGER.warning("The HAarr card is missing: %s", CARD_FILE)
        return None
    url = f"/{DOMAIN}_static/{digest}/{CARD_FILE.name}"
    await hass.http.async_register_static_paths(
        [StaticPathConfig(url, str(CARD_FILE), cache_headers=True)]
    )
    if "frontend" in hass.config.components:
        add_extra_js_url(hass, url)
    hass.data[DATA_CARD_URL] = url
    return url
