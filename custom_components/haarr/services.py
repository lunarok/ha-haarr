"""Actions of the HAarr integration."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import (
    HomeAssistant,
    ServiceCall,
    ServiceResponse,
    SupportsResponse,
    callback,
)
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers import config_validation as cv
import voluptuous as vol

from .api import ArrError, ProwlarrClient
from .const import (
    CONF_EXCLUDE_ADULT,
    CONF_INCLUDE_SEMI_PRIVATE,
    CONF_LANGUAGES,
    DOMAIN,
    AppType,
)
from .prowlarr import UnaddedFilter, async_fetch_unadded

if TYPE_CHECKING:
    from . import HaarrConfigEntry

ATTR_CONFIG_ENTRY_ID = "config_entry_id"
SERVICE_GET_UNADDED_INDEXERS = "get_unadded_indexers"

GET_UNADDED_SCHEMA = vol.Schema(
    {
        vol.Required(ATTR_CONFIG_ENTRY_ID): cv.string,
        vol.Optional(CONF_LANGUAGES): vol.All(cv.ensure_list, [cv.string]),
        vol.Optional(CONF_EXCLUDE_ADULT): cv.boolean,
        vol.Optional(CONF_INCLUDE_SEMI_PRIVATE): cv.boolean,
    }
)


def get_entry(hass: HomeAssistant, call: ServiceCall, app: AppType) -> HaarrConfigEntry:
    """Return the loaded config entry of the call, of the expected application."""
    entry_id = call.data[ATTR_CONFIG_ENTRY_ID]
    entry = hass.config_entries.async_get_entry(entry_id)
    if entry is None or entry.domain != DOMAIN:
        raise ServiceValidationError(
            translation_domain=DOMAIN,
            translation_key="entry_not_found",
            translation_placeholders={"entry_id": entry_id},
        )
    if entry.state is not ConfigEntryState.LOADED:
        raise ServiceValidationError(
            translation_domain=DOMAIN,
            translation_key="entry_not_loaded",
            translation_placeholders={"name": entry.title},
        )
    if entry.runtime_data.app_type is not app:
        raise ServiceValidationError(
            translation_domain=DOMAIN,
            translation_key="wrong_entry_app",
            translation_placeholders={"name": entry.title, "app": app.value},
        )
    return entry


def action_failed(entry: HaarrConfigEntry, err: ArrError) -> HomeAssistantError:
    """Return the error raised when the application cannot answer."""
    return HomeAssistantError(
        translation_domain=DOMAIN,
        translation_key="action_failed",
        translation_placeholders={"name": entry.title, "error": str(err)},
    )


async def _get_unadded_indexers(call: ServiceCall) -> ServiceResponse:
    entry = get_entry(call.hass, call, AppType.PROWLARR)
    options: dict[str, Any] = {**entry.options, **call.data}
    client = entry.runtime_data.client
    assert isinstance(client, ProwlarrClient)
    try:
        indexers = await async_fetch_unadded(
            client, UnaddedFilter.from_options(options)
        )
    except ArrError as err:
        raise action_failed(entry, err) from err
    return {"count": len(indexers), "indexers": indexers}


@callback
def async_setup_services(hass: HomeAssistant) -> None:
    """Register the actions of the integration."""
    hass.services.async_register(
        DOMAIN,
        SERVICE_GET_UNADDED_INDEXERS,
        _get_unadded_indexers,
        schema=GET_UNADDED_SCHEMA,
        supports_response=SupportsResponse.ONLY,
    )
