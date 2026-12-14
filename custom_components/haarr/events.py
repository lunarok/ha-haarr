"""Events fired by HAarr when something changes between two refreshes.

No event is fired on the first refresh after Home Assistant starts or an entry
is loaded: only changes seen while running count.
"""

from __future__ import annotations

from collections.abc import Callable, Hashable, Iterable
from typing import TYPE_CHECKING, Any, Final

from homeassistant.core import HomeAssistant, callback

from .const import DOMAIN

if TYPE_CHECKING:
    from . import HaarrConfigEntry

EVENT_NEW_PUBLIC_INDEXER: Final = f"{DOMAIN}_new_public_indexer"
EVENT_INDEXER_FAILED: Final = f"{DOMAIN}_indexer_failed"
EVENT_HEALTH_ISSUE: Final = f"{DOMAIN}_health_issue"
EVENT_DOWNLOAD_COMPLETED: Final = f"{DOMAIN}_download_completed"


def added_items[T](
    previous: Iterable[T] | None,
    current: Iterable[T],
    key: Callable[[T], Hashable],
) -> list[T]:
    """Return the items of ``current`` whose key was not in ``previous``.

    Returns nothing when there is no previous list (first refresh).
    """
    if previous is None:
        return []
    known = {key(item) for item in previous}
    return [item for item in current if key(item) not in known]


@callback
def async_fire(
    hass: HomeAssistant,
    entry: HaarrConfigEntry,
    event_type: str,
    data: dict[str, Any],
) -> None:
    """Fire an event with the entry it comes from."""
    hass.bus.async_fire(
        event_type,
        {
            "config_entry_id": entry.entry_id,
            "application": entry.title,
            **data,
        },
    )
