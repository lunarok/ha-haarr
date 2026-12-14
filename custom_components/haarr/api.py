"""Small asynchronous client for the *arr application APIs.

Every *arr application shares the same base: ``<url>/api/v<n>``, the
``X-Api-Key`` header, ``/system/status``, ``/health`` and ``/command``.
One subclass per application adds its own endpoints.
"""

from __future__ import annotations

from datetime import UTC, datetime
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

    def __init__(self, message: str, status: int | None = None) -> None:
        """Initialise the error with the HTTP status, if any."""
        super().__init__(message)
        self.status = status


class ArrValidationError(ArrError):
    """The application refused the request with its own messages."""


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


def _as_list(value: Any) -> list[dict[str, Any]]:
    """Return a JSON list of objects, or an empty list."""
    if not isinstance(value, list):
        return []
    return [item for item in value if isinstance(item, dict)]


def _as_dict(value: Any) -> dict[str, Any]:
    """Return a JSON object, or an empty one."""
    return value if isinstance(value, dict) else {}


def _iso(value: datetime) -> str:
    """Format an aware datetime for the API (UTC, ISO 8601)."""
    return value.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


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
        accept_statuses: tuple[int, ...] = (),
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
                if (
                    response.status >= HTTPStatus.BAD_REQUEST
                    and response.status not in accept_statuses
                ):
                    raise ArrResponseError(
                        f"{path} answered HTTP {response.status}", response.status
                    )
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
        return _as_list(await self.get("/health"))

    async def async_get_indexer_status(self) -> list[dict[str, Any]]:
        """Return the indexers disabled after failures."""
        return _as_list(await self.get("/indexerstatus"))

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

    async def async_get_indexers(self) -> list[dict[str, Any]]:
        """Return the indexers added to Prowlarr."""
        return _as_list(await self.get("/indexer"))

    async def async_get_indexer_schema(self) -> list[dict[str, Any]]:
        """Return every indexer definition known to Prowlarr."""
        return _as_list(
            await self.request("GET", "/indexer/schema", request_timeout=90)
        )

    async def async_test_all_indexers(self) -> list[dict[str, Any]]:
        """Test every indexer; Prowlarr answers HTTP 400 when one fails."""
        return _as_list(
            await self.request(
                "POST",
                "/indexer/testall",
                request_timeout=180,
                accept_statuses=(HTTPStatus.BAD_REQUEST,),
            )
        )

    async def async_get_indexer_stats(self) -> dict[str, Any]:
        """Return the query, grab and failure counts of each indexer."""
        return _as_dict(await self.get("/indexerstats"))

    async def async_get_applications(self) -> list[dict[str, Any]]:
        """Return the applications that Prowlarr keeps in sync."""
        return _as_list(await self.get("/applications"))

    async def async_get_app_profiles(self) -> list[dict[str, Any]]:
        """Return the sync profiles that an indexer can use."""
        return _as_list(await self.get("/appprofile"))

    async def async_add_indexer(self, indexer: dict[str, Any]) -> dict[str, Any]:
        """Add an indexer; Prowlarr tests it first and answers HTTP 400 if it fails.

        Raise :class:`ArrValidationError` with Prowlarr's messages on failure.
        """
        result = await self.request(
            "POST",
            "/indexer",
            json=indexer,
            request_timeout=120,
            accept_statuses=(HTTPStatus.BAD_REQUEST,),
        )
        if isinstance(result, list):
            messages = [
                str(item.get("errorMessage"))
                for item in result
                if isinstance(item, dict) and item.get("errorMessage")
            ]
            raise ArrValidationError("; ".join(messages) or "Prowlarr refused it")
        result = _as_dict(result)
        if "id" not in result:
            raise ArrValidationError(
                str(result.get("message") or "Prowlarr refused it")
            )
        return result

    async def async_sync_applications(self) -> dict[str, Any]:
        """Push the indexers to the synchronised applications."""
        return await self.async_command("ApplicationIndexerSync")


class SonarrClient(ArrClient):
    """Client for Sonarr (API v3)."""

    app_type = AppType.SONARR
    api_version = 3

    async def async_get_calendar(
        self, start: datetime, end: datetime
    ) -> list[dict[str, Any]]:
        """Return the monitored episodes airing between two instants."""
        return _as_list(
            await self.get(
                "/calendar",
                start=_iso(start),
                end=_iso(end),
                includeSeries="true",
                unmonitored="false",
            )
        )

    async def async_get_wanted_missing(self, page_size: int) -> dict[str, Any]:
        """Return the first page of the missing (wanted) episodes."""
        return _as_dict(
            await self.get(
                "/wanted/missing",
                page=1,
                pageSize=page_size,
                includeSeries="true",
                monitored="true",
                sortKey="airDateUtc",
                sortDirection="ascending",
            )
        )

    async def async_get_queue(self, page_size: int) -> dict[str, Any]:
        """Return the first page of the download queue."""
        return _as_dict(
            await self.get(
                "/queue",
                page=1,
                pageSize=page_size,
                includeSeries="true",
                includeEpisode="true",
            )
        )

    async def async_get_series(self) -> list[dict[str, Any]]:
        """Return every series of the library."""
        return _as_list(await self.get("/series"))

    async def async_get_root_folders(self) -> list[dict[str, Any]]:
        """Return the root folders of the library and their free space."""
        return _as_list(await self.get("/rootfolder"))

    async def async_get_disk_space(self) -> list[dict[str, Any]]:
        """Return the disks seen by Sonarr, with their free and total space."""
        return _as_list(await self.get("/diskspace"))

    async def async_get_episode(self, episode_id: int) -> dict[str, Any]:
        """Return one episode (``hasFile`` tells if it was imported)."""
        return _as_dict(await self.get(f"/episode/{int(episode_id)}"))

    async def async_search_missing(self) -> dict[str, Any]:
        """Search every missing episode."""
        return await self.async_command("MissingEpisodeSearch")

    async def async_rss_sync(self) -> dict[str, Any]:
        """Read the RSS feeds of the indexers now."""
        return await self.async_command("RssSync")


class RadarrClient(ArrClient):
    """Client for Radarr (API v3)."""

    app_type = AppType.RADARR
    api_version = 3

    async def async_get_calendar(
        self, start: datetime, end: datetime
    ) -> list[dict[str, Any]]:
        """Return the monitored movies with a release between two instants."""
        return _as_list(
            await self.get(
                "/calendar", start=_iso(start), end=_iso(end), unmonitored="false"
            )
        )

    async def async_get_movies(self) -> list[dict[str, Any]]:
        """Return every movie of the library."""
        return _as_list(await self.get("/movie"))

    async def async_get_movie(self, movie_id: int) -> dict[str, Any]:
        """Return one movie (``hasFile`` tells if it was imported)."""
        return _as_dict(await self.get(f"/movie/{int(movie_id)}"))

    async def async_get_queue(self, page_size: int) -> dict[str, Any]:
        """Return the first page of the download queue."""
        return _as_dict(
            await self.get("/queue", page=1, pageSize=page_size, includeMovie="true")
        )

    async def async_get_root_folders(self) -> list[dict[str, Any]]:
        """Return the root folders of the library and their free space."""
        return _as_list(await self.get("/rootfolder"))

    async def async_get_disk_space(self) -> list[dict[str, Any]]:
        """Return the disks seen by Radarr, with their free and total space."""
        return _as_list(await self.get("/diskspace"))

    async def async_search_missing(self) -> dict[str, Any]:
        """Search every missing movie."""
        return await self.async_command("MissingMoviesSearch")

    async def async_rss_sync(self) -> dict[str, Any]:
        """Read the RSS feeds of the indexers now."""
        return await self.async_command("RssSync")


CLIENTS: dict[AppType, type[ArrClient]] = {
    AppType.PROWLARR: ProwlarrClient,
    AppType.SONARR: SonarrClient,
    AppType.RADARR: RadarrClient,
}
