"""Constants for the HAarr integration."""

from __future__ import annotations

from enum import StrEnum
import logging
from typing import Final

DOMAIN: Final = "haarr"
LOGGER = logging.getLogger(__package__)

CONF_APP_TYPE: Final = "app_type"

# Options shared by every application.
CONF_STATUS_INTERVAL: Final = "status_interval"
DEFAULT_STATUS_INTERVAL: Final = 15  # minutes

# Prowlarr options.
CONF_UNADDED_INTERVAL: Final = "unadded_interval"
DEFAULT_UNADDED_INTERVAL: Final = 24  # hours
CONF_LANGUAGES: Final = "languages"
DEFAULT_LANGUAGES: Final = ["fr", "en"]
CONF_EXCLUDE_ADULT: Final = "exclude_adult"
CONF_INCLUDE_SEMI_PRIVATE: Final = "include_semi_private"

# Most items kept in a list attribute (state attributes must stay small).
MAX_ATTRIBUTE_ITEMS: Final = 100


class AppType(StrEnum):
    """Supported *arr applications."""

    PROWLARR = "prowlarr"
    SONARR = "sonarr"


APP_NAMES: Final[dict[AppType, str]] = {
    AppType.PROWLARR: "Prowlarr",
    AppType.SONARR: "Sonarr",
}

# Oldest supported version of each application.
MIN_VERSIONS: Final[dict[AppType, tuple[int, ...]]] = {
    AppType.PROWLARR: (1, 0),
    AppType.SONARR: (4, 0),
}
