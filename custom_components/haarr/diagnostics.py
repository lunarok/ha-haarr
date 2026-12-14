"""Diagnostics of the HAarr integration (secrets and local paths redacted)."""

from __future__ import annotations

from dataclasses import asdict, is_dataclass
from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.const import CONF_API_KEY, CONF_URL
from homeassistant.core import HomeAssistant

from . import HaarrConfigEntry

TO_REDACT = {
    CONF_API_KEY,
    CONF_URL,
    "apiKey",
    "appData",
    "startupPath",
    "urlBase",
    "instanceName",
    "unique_id",
}


def _summary(data: Any) -> Any:
    """Return coordinator data as plain JSON-friendly values."""
    if hasattr(data, "as_diagnostics"):
        return data.as_diagnostics()
    if is_dataclass(data) and not isinstance(data, type):
        return asdict(data)
    return data


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: HaarrConfigEntry
) -> dict[str, Any]:
    """Return the diagnostics of a config entry."""
    runtime = entry.runtime_data
    coordinators = {"status": runtime.status, **runtime.coordinators}
    return async_redact_data(
        {
            "entry": {
                "title": entry.title,
                "unique_id": entry.unique_id,
                "data": dict(entry.data),
                "options": dict(entry.options),
            },
            "app_type": runtime.app_type.value,
            "coordinators": {
                name: {
                    "last_update_success": coordinator.last_update_success,
                    "update_interval": str(coordinator.update_interval),
                    "data": _summary(coordinator.data),
                }
                for name, coordinator in coordinators.items()
            },
        },
        TO_REDACT,
    )
