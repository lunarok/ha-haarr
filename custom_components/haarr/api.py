"""Small asynchronous client for the *arr application APIs.

Every *arr application shares the same base: ``<url>/api/v<n>``, the
``X-Api-Key`` header, ``/system/status``, ``/health`` and ``/command``.
One subclass per application adds its own endpoints.
"""

from __future__ import annotations

from http import HTTPStatus
import re
from typing import Any, ClassVar

import aiohttp
from yarl import URL

from .const import APP_NAMES, MIN_VERSIONS, AppType

DEFAULT_TIMEOUT = 30


class ArrError(Exception):
    """Base error of the *arr client."""


class ArrConnectionError(ArrError):
    """The application cannot be reached."""


class ArrAuthError(ArrError):
    """The API key was refused."""


class ArrNotFoundError(ArrError):
    """The endpoint does not exist (wrong application or address)."""


class ArrResponseError(ArrError):
    """The application answered with an unexpected error or payload."""


class WrongApplicationError(ArrError):
    """The address answers for another application."""


class UnsupportedVersionError(ArrError):
    """The application is older than the oldest supported version."""


def normalize_url(url: str) -> str:
    """Return a canonical form of a base URL, without trailing slash."""
    parsed = URL(url.strip())
    if not parsed.scheme or not parsed.host:
        raise ValueError(f"Invalid URL: {url}")
    path = parsed.path.rstrip("/")
    return str(
        URL.build(
            scheme=parsed.scheme.lower(),
            host=parsed.host.lower(),
            port=parsed.explicit_port,
            path=path,
        )
    )


def parse_version(version: str) -> tuple[int, ...]:
    """Parse ``4.0.20.3014`` (or ``4.0.20.3014-ls9``) into a tuple of ints."""
    return tuple(
        int(part) for part in re.findall(r"\d+", version.split("-", maxsplit=1)[0])
    )


class ArrClient:
    """Client for the API shared by every *arr application."""

    app_type: ClassVar[AppType]
    api_version: ClassVar[int]

    def __init__(
        self,
        session: aiohttp.ClientSession,
        url: str,
        api_key: str,
        *,
        timeout: float = DEFAULT_TIMEOUT,
    ) -> None:
        """Initialise the client."""
        self._session = session
        self._base = f"{normalize_url(url)}/api/v{self.api_version}"
        self._api_key = api_key
        self._timeout = aiohttp.ClientTimeout(total=timeout)

    @property
    def app_name(self) -> str:
        """Human readable application name."""
        return APP_NAMES[self.app_type]

    async def request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        json: Any = None,
        request_timeout: float | None = None,
    ) -> Any:
        """Send a request and return the decoded JSON body."""
        try:
            async with self._session.request(
                method,
                f"{self._base}{path}",
                params=params,
                json=json,
                headers={"X-Api-Key": self._api_key, "Accept": "application/json"},
                timeout=aiohttp.ClientTimeout(total=request_timeout)
                if request_timeout
                else self._timeout,
            ) as response:
                if response.status in (HTTPStatus.UNAUTHORIZED, HTTPStatus.FORBIDDEN):
                    raise ArrAuthError("The API key was refused")
                if response.status == HTTPStatus.NOT_FOUND:
                    raise ArrNotFoundError(f"{path} was not found")
                if response.status >= HTTPStatus.BAD_REQUEST:
                    raise ArrResponseError(f"{path} answered HTTP {response.status}")
                if response.status == HTTPStatus.NO_CONTENT:
                    return None
                try:
                    return await response.json(content_type=None)
                except ValueError as err:
                    raise ArrResponseError(f"{path} did not answer JSON") from err
        except TimeoutError as err:
            raise ArrConnectionError(f"Timeout while reading {path}") from err
        except aiohttp.ClientError as err:
            raise ArrConnectionError(f"Cannot reach the application: {err}") from err

    async def get(self, path: str, **params: Any) -> Any:
        """Send a GET request."""
        return await self.request("GET", path, params=params or None)

    async def async_get_system_status(self) -> dict[str, Any]:
        """Return ``/system/status`` (application name, version...)."""
        status = await self.get("/system/status")
        if not isinstance(status, dict):
            raise ArrResponseError("Unexpected /system/status payload")
        return status

    async def async_get_health(self) -> list[dict[str, Any]]:
        """Return the problems reported by the application."""
        health = await self.get("/health")
        return health if isinstance(health, list) else []

    async def async_command(self, name: str, **body: Any) -> dict[str, Any]:
        """Queue a command (task) in the application."""
        return await self.request("POST", "/command", json={"name": name, **body})

    def check_status(self, status: dict[str, Any]) -> None:
        """Raise if the status does not belong to a supported application."""
        app_name = str(status.get("appName", "")).lower()
        if app_name != self.app_type.value:
            raise WrongApplicationError(status.get("appName") or "?")
        version = parse_version(str(status.get("version", "")))
        if version < MIN_VERSIONS[self.app_type]:
            raise UnsupportedVersionError(str(status.get("version", "?")))


class ProwlarrClient(ArrClient):
    """Client for Prowlarr (API v1)."""

    app_type = AppType.PROWLARR
    api_version = 1


class SonarrClient(ArrClient):
    """Client for Sonarr (API v3)."""

    app_type = AppType.SONARR
    api_version = 3


CLIENTS: dict[AppType, type[ArrClient]] = {
    AppType.PROWLARR: ProwlarrClient,
    AppType.SONARR: SonarrClient,
}
