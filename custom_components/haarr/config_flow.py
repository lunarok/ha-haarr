"""Config flow of the HAarr integration."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from homeassistant.config_entries import (
    SOURCE_RECONFIGURE,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlowWithReload,
)
from homeassistant.const import CONF_API_KEY, CONF_URL, CONF_VERIFY_SSL
from homeassistant.core import callback
from homeassistant.helpers.selector import (
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
    TextSelector,
    TextSelectorConfig,
    TextSelectorType,
)
import voluptuous as vol

from . import HaarrConfigEntry, create_client
from .api import (
    ArrAuthError,
    ArrConnectionError,
    ArrError,
    ArrNotFoundError,
    UnsupportedVersionError,
    WrongApplicationError,
    normalize_url,
)
from .const import (
    APP_NAMES,
    CONF_APP_TYPE,
    CONF_CALENDAR_INTERVAL,
    CONF_EXCLUDE_ADULT,
    CONF_HORIZON_DAYS,
    CONF_IGNORED_HEALTH_CHECKS,
    CONF_INCLUDE_SEMI_PRIVATE,
    CONF_INDEXER_FAILURE_DAYS,
    CONF_LANGUAGES,
    CONF_MAX_ITEMS,
    CONF_STATUS_INTERVAL,
    CONF_UNADDED_INTERVAL,
    CONF_UPCOMING_DAYS,
    DEFAULT_CALENDAR_INTERVAL,
    DEFAULT_HORIZON_DAYS,
    DEFAULT_IGNORED_HEALTH_CHECKS,
    DEFAULT_INDEXER_FAILURE_DAYS,
    DEFAULT_LANGUAGES,
    DEFAULT_MAX_ITEMS,
    DEFAULT_STATUS_INTERVAL,
    DEFAULT_UNADDED_INTERVAL,
    DEFAULT_UPCOMING_DAYS,
    DOMAIN,
    HEALTH_CHECK_OPTIONS,
    LOGGER,
    AppType,
)

URL_SELECTOR = TextSelector(TextSelectorConfig(type=TextSelectorType.URL))
KEY_SELECTOR = TextSelector(TextSelectorConfig(type=TextSelectorType.PASSWORD))


USER_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_APP_TYPE): SelectSelector(
            SelectSelectorConfig(
                options=[app.value for app in AppType],
                translation_key=CONF_APP_TYPE,
                mode=SelectSelectorMode.LIST,
            )
        ),
        vol.Required(CONF_URL): URL_SELECTOR,
        vol.Required(CONF_API_KEY): KEY_SELECTOR,
        vol.Required(CONF_VERIFY_SSL, default=True): bool,
    }
)

# The API key may be left empty to keep the current one.
RECONFIGURE_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_URL): URL_SELECTOR,
        vol.Optional(CONF_API_KEY): KEY_SELECTOR,
        vol.Required(CONF_VERIFY_SSL): bool,
    }
)


class HaarrConfigFlow(ConfigFlow, domain=DOMAIN):
    """Add an *arr application."""

    VERSION = 1

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: HaarrConfigEntry) -> HaarrOptionsFlow:
        """Return the options flow."""
        return HaarrOptionsFlow()

    async def _async_validate(
        self, data: dict[str, Any]
    ) -> tuple[dict[str, Any] | None, dict[str, str]]:
        """Read the status of the application; return it or the errors."""
        try:
            data[CONF_URL] = normalize_url(data[CONF_URL])
        except ValueError:
            return None, {CONF_URL: "invalid_url"}
        client = create_client(self.hass, data)
        try:
            status = await client.async_get_system_status()
            client.check_status(status)
        except ArrAuthError:
            return None, {"base": "invalid_auth"}
        except ArrConnectionError:
            return None, {"base": "cannot_connect"}
        except ArrNotFoundError, WrongApplicationError:
            return None, {"base": "wrong_app"}
        except UnsupportedVersionError:
            return None, {"base": "unsupported_version"}
        except ArrError:
            LOGGER.exception("Unexpected answer from %s", client.app_name)
            return None, {"base": "unknown"}
        return status, {}

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Choose the application and enter its address and API key."""
        errors: dict[str, str] = {}
        if user_input is not None:
            data = dict(user_input)
            status, errors = await self._async_validate(data)
            if status is not None:
                await self.async_set_unique_id(
                    f"{data[CONF_APP_TYPE]}_{data[CONF_URL]}"
                )
                self._abort_if_unique_id_configured()
                app_name = APP_NAMES[AppType(data[CONF_APP_TYPE])]
                return self.async_create_entry(
                    title=status.get("instanceName") or app_name, data=data
                )
        return self.async_show_form(
            step_id="user",
            data_schema=self.add_suggested_values_to_schema(USER_SCHEMA, user_input),
            errors=errors,
        )

    async def async_step_reauth(
        self, entry_data: Mapping[str, Any]
    ) -> ConfigFlowResult:
        """Start a re-authentication: the API key was refused."""
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Ask for a new API key."""
        entry = self._get_reauth_entry()
        errors: dict[str, str] = {}
        if user_input is not None:
            data = {**entry.data, CONF_API_KEY: user_input[CONF_API_KEY]}
            status, errors = await self._async_validate(data)
            if status is not None:
                return self.async_update_reload_and_abort(
                    entry, data_updates={CONF_API_KEY: user_input[CONF_API_KEY]}
                )
        return self.async_show_form(
            step_id="reauth_confirm",
            data_schema=vol.Schema({vol.Required(CONF_API_KEY): KEY_SELECTOR}),
            errors=errors,
            description_placeholders={"name": entry.title},
        )

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Change the address, the API key or the certificate check."""
        entry = self._get_reconfigure_entry()
        errors: dict[str, str] = {}
        if user_input is not None:
            data = {**entry.data, **{k: v for k, v in user_input.items() if v}}
            data[CONF_VERIFY_SSL] = user_input[CONF_VERIFY_SSL]
            status, errors = await self._async_validate(data)
            if status is not None:
                unique_id = f"{data[CONF_APP_TYPE]}_{data[CONF_URL]}"
                if unique_id != entry.unique_id:
                    await self.async_set_unique_id(unique_id)
                    self._abort_if_unique_id_configured()
                return self.async_update_reload_and_abort(
                    entry,
                    unique_id=unique_id,
                    data_updates={
                        CONF_URL: data[CONF_URL],
                        CONF_API_KEY: data[CONF_API_KEY],
                        CONF_VERIFY_SSL: data[CONF_VERIFY_SSL],
                    },
                )
        return self.async_show_form(
            step_id=SOURCE_RECONFIGURE,
            data_schema=self.add_suggested_values_to_schema(
                RECONFIGURE_SCHEMA,
                {
                    CONF_URL: entry.data[CONF_URL],
                    CONF_VERIFY_SSL: entry.data.get(CONF_VERIFY_SSL, True),
                },
            ),
            errors=errors,
            description_placeholders={"name": entry.title},
        )


LANGUAGE_OPTIONS = ["fr", "en", "de", "es", "it", "nl", "pt", "ru", "pl", "ja", "zh"]


def _minutes(maximum: int) -> NumberSelector:
    return NumberSelector(
        NumberSelectorConfig(
            min=1,
            max=maximum,
            step=1,
            unit_of_measurement="min",
            mode=NumberSelectorMode.BOX,
        )
    )


def _hours(maximum: int) -> NumberSelector:
    return NumberSelector(
        NumberSelectorConfig(
            min=1,
            max=maximum,
            step=1,
            unit_of_measurement="h",
            mode=NumberSelectorMode.BOX,
        )
    )


def _count(maximum: int, unit: str | None) -> NumberSelector:
    config = NumberSelectorConfig(
        min=1, max=maximum, step=1, mode=NumberSelectorMode.BOX
    )
    if unit:
        config["unit_of_measurement"] = unit
    return NumberSelector(config)


def options_schema(app_type: AppType) -> vol.Schema:
    """Return the options of an application."""
    fields: dict[Any, Any] = {
        vol.Required(CONF_STATUS_INTERVAL, default=DEFAULT_STATUS_INTERVAL): _minutes(
            1440
        ),
        vol.Required(
            CONF_INDEXER_FAILURE_DAYS, default=DEFAULT_INDEXER_FAILURE_DAYS
        ): NumberSelector(
            NumberSelectorConfig(
                min=0,
                max=60,
                step=0.5,
                unit_of_measurement="d",
                mode=NumberSelectorMode.BOX,
            )
        ),
        vol.Required(
            CONF_IGNORED_HEALTH_CHECKS, default=DEFAULT_IGNORED_HEALTH_CHECKS
        ): SelectSelector(
            SelectSelectorConfig(
                options=HEALTH_CHECK_OPTIONS,
                multiple=True,
                custom_value=True,
                sort=True,
            )
        ),
    }
    if app_type is AppType.PROWLARR:
        fields |= {
            vol.Required(
                CONF_UNADDED_INTERVAL, default=DEFAULT_UNADDED_INTERVAL
            ): _hours(168),
            vol.Required(CONF_LANGUAGES, default=DEFAULT_LANGUAGES): SelectSelector(
                SelectSelectorConfig(
                    options=LANGUAGE_OPTIONS,
                    multiple=True,
                    custom_value=True,
                    translation_key=CONF_LANGUAGES,
                )
            ),
            vol.Required(CONF_EXCLUDE_ADULT, default=True): bool,
            vol.Required(CONF_INCLUDE_SEMI_PRIVATE, default=False): bool,
        }
    if app_type in (AppType.SONARR, AppType.RADARR):
        fields |= {
            vol.Required(
                CONF_CALENDAR_INTERVAL, default=DEFAULT_CALENDAR_INTERVAL
            ): _minutes(1440),
            vol.Required(CONF_HORIZON_DAYS, default=DEFAULT_HORIZON_DAYS): _count(
                730, "d"
            ),
            vol.Required(CONF_UPCOMING_DAYS, default=DEFAULT_UPCOMING_DAYS): _count(
                60, "d"
            ),
            vol.Required(CONF_MAX_ITEMS, default=DEFAULT_MAX_ITEMS): _count(500, None),
        }
    return vol.Schema(fields)


class HaarrOptionsFlow(OptionsFlowWithReload):
    """Polling intervals and filters of an application."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Show the options of the application."""
        if user_input is not None:
            return self.async_create_entry(data=user_input)
        schema = options_schema(AppType(self.config_entry.data[CONF_APP_TYPE]))
        return self.async_show_form(
            step_id="init",
            data_schema=self.add_suggested_values_to_schema(
                schema, self.config_entry.options
            ),
        )
