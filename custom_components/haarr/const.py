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
CONF_INDEXER_FAILURE_DAYS: Final = "indexer_failure_days"
DEFAULT_INDEXER_FAILURE_DAYS: Final = 3
CONF_IGNORED_HEALTH_CHECKS: Final = "ignored_health_checks"
DEFAULT_IGNORED_HEALTH_CHECKS: Final = ["AllowedHostsCheck"]
# Health checks reporting indexers disabled after failures: they only become a
# problem once an indexer has been failing for the configured number of days.
INDEXER_FAILURE_CHECKS: Final = frozenset(
    {"IndexerStatusCheck", "IndexerLongTermStatusCheck"}
)
# Health checks offered in the options (any other source can be typed).
HEALTH_CHECK_OPTIONS: Final = [
    "AllowedHostsCheck",
    "ApplicationLongTermStatusCheck",
    "DownloadClientStatusCheck",
    "IndexerLongTermStatusCheck",
    "IndexerNoDefinitionCheck",
    "IndexerStatusCheck",
    "NotificationStatusCheck",
    "ProxyCheck",
    "RootFolderCheck",
    "UpdateCheck",
]

# Prowlarr options.
CONF_UNADDED_INTERVAL: Final = "unadded_interval"
DEFAULT_UNADDED_INTERVAL: Final = 24  # hours
CONF_LANGUAGES: Final = "languages"
DEFAULT_LANGUAGES: Final = ["fr", "en"]
CONF_EXCLUDE_ADULT: Final = "exclude_adult"
CONF_INCLUDE_SEMI_PRIVATE: Final = "include_semi_private"

# Sonarr and Radarr options.
CONF_CALENDAR_INTERVAL: Final = "calendar_interval"
DEFAULT_CALENDAR_INTERVAL: Final = 60  # minutes
CONF_HORIZON_DAYS: Final = "horizon_days"
DEFAULT_HORIZON_DAYS: Final = 183
CONF_UPCOMING_DAYS: Final = "upcoming_days"
DEFAULT_UPCOMING_DAYS: Final = 1
CONF_MAX_ITEMS: Final = "max_items"
DEFAULT_MAX_ITEMS: Final = 100


class AppType(StrEnum):
    """Supported *arr applications."""

    PROWLARR = "prowlarr"
    SONARR = "sonarr"
    RADARR = "radarr"


APP_NAMES: Final[dict[AppType, str]] = {
    AppType.PROWLARR: "Prowlarr",
    AppType.SONARR: "Sonarr",
    AppType.RADARR: "Radarr",
}

# Oldest supported version of each application.
MIN_VERSIONS: Final[dict[AppType, tuple[int, ...]]] = {
    AppType.PROWLARR: (1, 0),
    AppType.SONARR: (4, 0),
    AppType.RADARR: (5, 0),
}
