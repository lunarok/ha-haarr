"""Actions of the HAarr integration."""

from __future__ import annotations

from datetime import timedelta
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
from homeassistant.helpers.service import async_register_admin_service
from homeassistant.util import dt as dt_util
import voluptuous as vol

from .api import ArrError, ArrValidationError, ProwlarrClient, SonarrClient
from .const import (
    CONF_EXCLUDE_ADULT,
    CONF_HORIZON_DAYS,
    CONF_INCLUDE_SEMI_PRIVATE,
    CONF_LANGUAGES,
    DEFAULT_HORIZON_DAYS,
    DOMAIN,
    AppType,
)
from .prowlarr import (
    IndexerNotAddableError,
    UnaddedFilter,
    async_add_public_indexer,
    async_fetch_unadded,
)
from .sonarr import async_fetch_episodes, upcoming_series

if TYPE_CHECKING:
    from . import HaarrConfigEntry

ATTR_CONFIG_ENTRY_ID = "config_entry_id"
SERVICE_GET_UNADDED_INDEXERS = "get_unadded_indexers"
SERVICE_GET_UPCOMING = "get_upcoming"
ATTR_DAYS = "days"

GET_UNADDED_SCHEMA = vol.Schema(
    {
        vol.Required(ATTR_CONFIG_ENTRY_ID): cv.string,
        vol.Optional(CONF_LANGUAGES): vol.All(cv.ensure_list, [cv.string]),
        vol.Optional(CONF_EXCLUDE_ADULT): cv.boolean,
        vol.Optional(CONF_INCLUDE_SEMI_PRIVATE): cv.boolean,
    }
)

SERVICE_RUN_COMMAND = "run_command"
SERVICE_TEST_INDEXERS = "test_indexers"
ATTR_COMMAND = "command"
ATTR_SERIES_ID = "series_id"

# Commands that run_command may start, per application. No free command.
# Option value (snake case, translated in the UI) -> command name of the API.
COMMANDS: dict[str, str] = {
    "application_indexer_sync": "ApplicationIndexerSync",
    "backup": "Backup",
    "check_health": "CheckHealth",
    "missing_episode_search": "MissingEpisodeSearch",
    "refresh_series": "RefreshSeries",
    "rescan_series": "RescanSeries",
    "rss_sync": "RssSync",
    "series_search": "SeriesSearch",
}
ALLOWED_COMMANDS: dict[AppType, frozenset[str]] = {
    AppType.PROWLARR: frozenset({"application_indexer_sync", "backup", "check_health"}),
    AppType.SONARR: frozenset(
        {
            "backup",
            "check_health",
            "missing_episode_search",
            "refresh_series",
            "rescan_series",
            "rss_sync",
            "series_search",
        }
    ),
}
# Commands that act on one series (``seriesId``); required for series_search.
SERIES_COMMANDS = frozenset({"refresh_series", "rescan_series", "series_search"})

RUN_COMMAND_SCHEMA = vol.Schema(
    {
        vol.Required(ATTR_CONFIG_ENTRY_ID): cv.string,
        vol.Required(ATTR_COMMAND): cv.string,
        vol.Optional(ATTR_SERIES_ID): vol.All(vol.Coerce(int), vol.Range(min=1)),
    }
)

TEST_INDEXERS_SCHEMA = vol.Schema({vol.Required(ATTR_CONFIG_ENTRY_ID): cv.string})

SERVICE_ADD_INDEXER = "add_indexer"
ATTR_NAME = "name"
ADD_INDEXER_SCHEMA = vol.Schema(
    {
        vol.Required(ATTR_CONFIG_ENTRY_ID): cv.string,
        vol.Required(ATTR_NAME): vol.All(cv.string, vol.Length(min=1)),
    }
)

GET_UPCOMING_SCHEMA = vol.Schema(
    {
        vol.Required(ATTR_CONFIG_ENTRY_ID): cv.string,
        vol.Optional(ATTR_DAYS): vol.All(vol.Coerce(int), vol.Range(min=1, max=730)),
    }
)


def get_entry(
    hass: HomeAssistant, call: ServiceCall, app: AppType | None = None
) -> HaarrConfigEntry:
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
    if app is not None and entry.runtime_data.app_type is not app:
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


async def _get_upcoming(call: ServiceCall) -> ServiceResponse:
    entry = get_entry(call.hass, call, AppType.SONARR)
    days = call.data.get(
        ATTR_DAYS, entry.options.get(CONF_HORIZON_DAYS, DEFAULT_HORIZON_DAYS)
    )
    client = entry.runtime_data.client
    assert isinstance(client, SonarrClient)
    now = dt_util.now()
    try:
        episodes = await async_fetch_episodes(
            client, now, now + timedelta(days=int(days))
        )
    except ArrError as err:
        raise action_failed(entry, err) from err
    series = upcoming_series(episodes)
    return {
        "count": len(series),
        "series": series,
        "episodes": [episode.as_dict() for episode in episodes],
    }


async def _run_command(call: ServiceCall) -> ServiceResponse:
    entry = get_entry(call.hass, call)
    app = entry.runtime_data.app_type
    command = call.data[ATTR_COMMAND]
    allowed = ALLOWED_COMMANDS.get(app, frozenset())
    if command not in allowed:
        raise ServiceValidationError(
            translation_domain=DOMAIN,
            translation_key="command_not_allowed",
            translation_placeholders={
                "command": command,
                "name": entry.title,
                "allowed": ", ".join(sorted(allowed)),
            },
        )
    body: dict[str, Any] = {}
    series_id = call.data.get(ATTR_SERIES_ID)
    if series_id is not None:
        if command not in SERIES_COMMANDS:
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="series_id_not_used",
                translation_placeholders={"command": command},
            )
        body["seriesId"] = series_id
    elif command == "series_search":
        raise ServiceValidationError(
            translation_domain=DOMAIN,
            translation_key="series_id_required",
            translation_placeholders={"command": command},
        )
    try:
        result = await entry.runtime_data.client.async_command(
            COMMANDS[command], **body
        )
    except ArrError as err:
        raise action_failed(entry, err) from err
    result = result if isinstance(result, dict) else {}
    return {
        "id": result.get("id"),
        "name": result.get("name") or COMMANDS[command],
        "status": result.get("status"),
    }


async def _test_indexers(call: ServiceCall) -> ServiceResponse:
    entry = get_entry(call.hass, call, AppType.PROWLARR)
    client = entry.runtime_data.client
    assert isinstance(client, ProwlarrClient)
    coordinator = entry.runtime_data.coordinators["indexers"]
    try:
        results = await client.async_test_all_indexers()
    except ArrError as err:
        raise action_failed(entry, err) from err
    names = {
        indexer.get("id"): indexer.get("name")
        for indexer in (coordinator.data.indexers if coordinator.data else [])
    }
    failed = [
        {
            "name": names.get(item.get("id")) or f"#{item.get('id')}",
            "errors": [
                failure.get("errorMessage")
                for failure in item.get("validationFailures") or []
                if isinstance(failure, dict)
            ],
        }
        for item in results
        if not item.get("isValid", True)
    ]
    await coordinator.async_request_refresh()
    return {"tested": len(results), "failed": failed}


async def _add_indexer(call: ServiceCall) -> ServiceResponse:
    entry = get_entry(call.hass, call, AppType.PROWLARR)
    client = entry.runtime_data.client
    assert isinstance(client, ProwlarrClient)
    name = call.data[ATTR_NAME]
    try:
        indexer = await async_add_public_indexer(client, name)
    except IndexerNotAddableError as err:
        raise ServiceValidationError(
            translation_domain=DOMAIN,
            translation_key=err.reason,
            translation_placeholders={"indexer": name, "name": entry.title},
        ) from err
    except ArrValidationError as err:
        raise HomeAssistantError(
            translation_domain=DOMAIN,
            translation_key="indexer_refused",
            translation_placeholders={"indexer": name, "error": str(err)},
        ) from err
    except ArrError as err:
        raise action_failed(entry, err) from err
    coordinators = entry.runtime_data.coordinators
    await coordinators["unadded"].async_request_refresh()
    await coordinators["indexers"].async_request_refresh()
    return {"id": indexer.get("id"), "name": indexer.get("name") or name}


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
    hass.services.async_register(
        DOMAIN,
        SERVICE_GET_UPCOMING,
        _get_upcoming,
        schema=GET_UPCOMING_SCHEMA,
        supports_response=SupportsResponse.ONLY,
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_RUN_COMMAND,
        _run_command,
        schema=RUN_COMMAND_SCHEMA,
        supports_response=SupportsResponse.OPTIONAL,
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_TEST_INDEXERS,
        _test_indexers,
        schema=TEST_INDEXERS_SCHEMA,
        supports_response=SupportsResponse.OPTIONAL,
    )
    async_register_admin_service(
        hass,
        DOMAIN,
        SERVICE_ADD_INDEXER,
        _add_indexer,
        schema=ADD_INDEXER_SCHEMA,
        supports_response=SupportsResponse.OPTIONAL,
    )
