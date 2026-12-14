"""Websocket commands read by the HAarr Lovelace card.

The card reads its lists here rather than from state attributes: the lists are
complete (not cut to ``max_items``) and never stored by the recorder.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from homeassistant.components import websocket_api
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import CONF_URL
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
import voluptuous as vol

from .const import DOMAIN, AppType
from .issues import wiki_url
from .radarr import upcoming_movies
from .sonarr import upcoming_series

if TYPE_CHECKING:
    from . import HaarrConfigEntry

ERR_NOT_LOADED = "not_loaded"


@callback
def async_setup_websocket(hass: HomeAssistant) -> None:
    """Register the websocket commands."""
    websocket_api.async_register_command(hass, ws_entries)
    websocket_api.async_register_command(hass, ws_card_data)


@callback
@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/entries"})
def ws_entries(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict
) -> None:
    """Return the HAarr applications, for the card editor."""
    connection.send_result(
        msg["id"],
        [
            {
                "entry_id": entry.entry_id,
                "title": entry.title,
                "app_type": entry.data.get("app_type"),
                "loaded": entry.state is ConfigEntryState.LOADED,
            }
            for entry in hass.config_entries.async_entries(DOMAIN)
        ],
    )


def _entities(hass: HomeAssistant, entry: HaarrConfigEntry) -> dict[str, str]:
    """Map entity description keys to entity ids, for the card buttons."""
    prefix = f"{entry.entry_id}_"
    return {
        f"{reg.domain}.{reg.unique_id.removeprefix(prefix)}": reg.entity_id
        for reg in er.async_entries_for_config_entry(er.async_get(hass), entry.entry_id)
        if reg.unique_id.startswith(prefix) and reg.disabled_by is None
    }


def _data(coordinator: Any) -> Any:
    """Return the coordinator data, or None when its last refresh failed."""
    return coordinator.data if coordinator.last_update_success else None


def _prowlarr(entry: HaarrConfigEntry) -> dict[str, Any]:
    coordinators = entry.runtime_data.coordinators
    unadded = _data(coordinators["unadded"])
    indexers = _data(coordinators["indexers"])
    return {
        "unadded": unadded,
        "active": indexers.active if indexers else None,
        "total": len(indexers.indexers) if indexers else None,
        "failing": indexers.failing if indexers else None,
    }


def _sonarr(entry: HaarrConfigEntry) -> dict[str, Any]:
    coordinators = entry.runtime_data.coordinators
    calendar = _data(coordinators["calendar"])
    library = _data(coordinators["library"])
    return {
        "upcoming": upcoming_series(calendar.future_episodes, details=True)
        if calendar
        else None,
        "upcoming_episodes": calendar.upcoming_episodes if calendar else None,
        "wanted_total": library.wanted_total if library else None,
        "wanted": library.wanted if library else None,
        "queue_total": library.queue_total if library else None,
        "queue": library.queue if library else None,
        "series_count": library.series_count if library else None,
        "disk_space": library.disk_space if library else None,
    }


def _radarr(entry: HaarrConfigEntry) -> dict[str, Any]:
    coordinators = entry.runtime_data.coordinators
    calendar = _data(coordinators["calendar"])
    library = _data(coordinators["library"])
    return {
        "upcoming": upcoming_movies(calendar.future_releases, details=True)
        if calendar
        else None,
        "upcoming_releases": calendar.upcoming_releases if calendar else None,
        "wanted_total": library.wanted_total if library else None,
        "wanted": library.wanted if library else None,
        "queue_total": library.queue_total if library else None,
        "queue": library.queue if library else None,
        "movies_count": library.movies_count if library else None,
        "disk_space": library.disk_space if library else None,
    }


def card_data(hass: HomeAssistant, entry: HaarrConfigEntry) -> dict[str, Any]:
    """Return everything the card shows for one application."""
    data = entry.runtime_data
    status = _data(data.status)
    result: dict[str, Any] = {
        "entry_id": entry.entry_id,
        "title": entry.title,
        "app_type": data.app_type.value,
        "url": entry.data[CONF_URL],
        "version": status.version if status else None,
        "available": status is not None,
        "health": [
            {
                "source": item.get("source"),
                "type": item.get("type"),
                "message": item.get("message"),
                "wiki_url": wiki_url(item),
            }
            for item in (status.problems if status else [])
        ],
        "entities": _entities(hass, entry),
    }
    if data.app_type is AppType.PROWLARR:
        result["prowlarr"] = _prowlarr(entry)
    elif data.app_type is AppType.SONARR:
        result["sonarr"] = _sonarr(entry)
    elif data.app_type is AppType.RADARR:
        result["radarr"] = _radarr(entry)
    return result


@callback
@websocket_api.websocket_command(
    {vol.Required("type"): f"{DOMAIN}/card_data", vol.Required("entry_id"): str}
)
def ws_card_data(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict
) -> None:
    """Return the data of one application for the card."""
    entry = hass.config_entries.async_get_entry(msg["entry_id"])
    if entry is None or entry.domain != DOMAIN:
        connection.send_error(
            msg["id"], websocket_api.ERR_NOT_FOUND, "Unknown HAarr entry"
        )
        return
    if entry.state is not ConfigEntryState.LOADED:
        connection.send_error(msg["id"], ERR_NOT_LOADED, f"{entry.title} is not loaded")
        return
    connection.send_result(msg["id"], card_data(hass, entry))
