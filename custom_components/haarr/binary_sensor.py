"""Binary sensors of the HAarr integration."""

from __future__ import annotations

from typing import Any

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import HaarrConfigEntry
from .coordinator import StatusCoordinator
from .entity import HaarrEntity
from .issues import wiki_url

PARALLEL_UPDATES = 0

HEALTH = BinarySensorEntityDescription(
    key="health",
    translation_key="health",
    device_class=BinarySensorDeviceClass.PROBLEM,
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: HaarrConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the binary sensors of an application."""
    async_add_entities([HealthBinarySensor(entry.runtime_data.status, HEALTH)])


class HealthBinarySensor(HaarrEntity[StatusCoordinator], BinarySensorEntity):
    """On when the application reports a warning or an error."""

    @property
    def is_on(self) -> bool:
        """Return true if the application reports a problem."""
        return bool(self.coordinator.data.problems)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return every message reported by the application."""
        return {
            "messages": [
                {
                    "source": item.get("source"),
                    "type": item.get("type"),
                    "message": item.get("message"),
                    "wiki_url": wiki_url(item),
                }
                for item in self.coordinator.data.health
            ]
        }
