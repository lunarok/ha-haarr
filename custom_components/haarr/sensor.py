"""Sensors of the HAarr integration."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.sensor import SensorEntity, SensorEntityDescription
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.typing import StateType

from . import HaarrConfigEntry
from .coordinator import HaarrCoordinator
from .entity import HaarrEntity

PARALLEL_UPDATES = 0


@dataclass(frozen=True, kw_only=True)
class HaarrSensorEntityDescription(SensorEntityDescription):
    """Describe a HAarr sensor: where its value and attributes come from."""

    coordinator: str = "status"
    value_fn: Callable[[Any], StateType]
    attributes_fn: Callable[[Any], dict[str, Any]] | None = None


VERSION = HaarrSensorEntityDescription(
    key="version",
    translation_key="version",
    entity_category=EntityCategory.DIAGNOSTIC,
    value_fn=lambda data: data.version,
)


def _coordinator(entry: HaarrConfigEntry, name: str) -> HaarrCoordinator:
    data = entry.runtime_data
    return data.status if name == "status" else data.coordinators[name]


async def async_setup_entry(
    hass: HomeAssistant,
    entry: HaarrConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the sensors of an application."""
    descriptions = [VERSION]
    async_add_entities(
        HaarrSensor(_coordinator(entry, description.coordinator), description)
        for description in descriptions
    )


class HaarrSensor(HaarrEntity[HaarrCoordinator], SensorEntity):
    """A sensor whose value is computed from coordinator data."""

    entity_description: HaarrSensorEntityDescription

    @property
    def native_value(self) -> StateType:
        """Return the state."""
        return self.entity_description.value_fn(self.coordinator.data)

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        """Return the attributes."""
        if self.entity_description.attributes_fn is None:
            return None
        return self.entity_description.attributes_fn(self.coordinator.data)
