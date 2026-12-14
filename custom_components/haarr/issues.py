"""Repairs raised from the health checks reported by the applications."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING, Any

from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import issue_registry as ir

from .const import DOMAIN

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigEntry

HEALTH_ISSUE = "health"


def _issue_prefix(entry: ConfigEntry) -> str:
    return f"{HEALTH_ISSUE}_{entry.entry_id}_"


def _slug(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", value.lower()).strip("_") or "unknown"


def wiki_url(item: dict[str, Any]) -> str | None:
    """Return the help link of a health check, whatever its format."""
    url = item.get("wikiUrl")
    if isinstance(url, dict):
        url = url.get("fullUri")
    return url if isinstance(url, str) and url.startswith("http") else None


@callback
def async_update_health_issues(
    hass: HomeAssistant, entry: ConfigEntry, problems: list[dict[str, Any]]
) -> None:
    """Create one repair per reported problem and delete the solved ones."""
    registry = ir.async_get(hass)
    prefix = _issue_prefix(entry)
    wanted: set[str] = set()
    for item in problems:
        source = str(item.get("source") or "unknown")
        message = str(item.get("message") or source)
        issue_id = f"{prefix}{_slug(source)}_{_slug(message)[:40]}"
        wanted.add(issue_id)
        ir.async_create_issue(
            hass,
            DOMAIN,
            issue_id,
            is_fixable=False,
            is_persistent=False,
            learn_more_url=wiki_url(item),
            severity=ir.IssueSeverity.ERROR
            if str(item.get("type")).lower() == "error"
            else ir.IssueSeverity.WARNING,
            translation_key=HEALTH_ISSUE,
            translation_placeholders={"name": entry.title, "message": message},
        )
    for (domain, issue_id), _issue in list(registry.issues.items()):
        if domain == DOMAIN and issue_id.startswith(prefix) and issue_id not in wanted:
            ir.async_delete_issue(hass, DOMAIN, issue_id)


@callback
def async_delete_health_issues(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Delete every repair of a config entry."""
    async_update_health_issues(hass, entry, [])
