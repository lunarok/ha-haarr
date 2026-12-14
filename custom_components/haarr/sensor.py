"""Sensors of the HAarr integration."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.sensor import (
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.typing import StateType

from . import HaarrConfigEntry
from .const import CONF_MAX_ITEMS, DEFAULT_MAX_ITEMS, AppType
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

PROWLARR_SENSORS: tuple[HaarrSensorEntityDescription, ...] = (
    HaarrSensorEntityDescription(
        key="unadded_indexers",
        translation_key="unadded_indexers",
        coordinator="unadded",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=len,
        attributes_fn=lambda data: {"indexers": data},
    ),
    HaarrSensorEntityDescription(
        key="active_indexers",
        translation_key="active_indexers",
        coordinator="indexers",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: data.active,
    ),
    HaarrSensorEntityDescription(
        key="failing_indexers",
        translation_key="failing_indexers",
        coordinator="indexers",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: len(data.failing),
        attributes_fn=lambda data: {"indexers": data.failing},
    ),
)

SONARR_SENSORS: tuple[HaarrSensorEntityDescription, ...] = (
    HaarrSensorEntityDescription(
        key="upcoming_series",
        translation_key="upcoming_series",
        coordinator="calendar",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: len(data.series),
        attributes_fn=lambda data: {"series": data.series},
    ),
    HaarrSensorEntityDescription(
        key="upcoming_episodes",
        translation_key="upcoming_episodes",
        coordinator="calendar",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: data.upcoming_episodes,
    ),
    HaarrSensorEntityDescription(
        key="wanted",
        translation_key="wanted",
        coordinator="library",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: data.wanted_total,
        attributes_fn=lambda data: {"series": data.wanted},
    ),
    HaarrSensorEntityDescription(
        key="queue",
        translation_key="queue",
        coordinator="library",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: data.queue_total,
        attributes_fn=lambda data: {"items": data.queue},
    ),
    HaarrSensorEntityDescription(
        key="series",
        translation_key="series",
        coordinator="library",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: data.series_count,
    ),
)

APP_SENSORS: dict[AppType, tuple[HaarrSensorEntityDescription, ...]] = {
    AppType.PROWLARR: PROWLARR_SENSORS,
    AppType.SONARR: SONARR_SENSORS,
}


def _coordinator(entry: HaarrConfigEntry, name: str) -> HaarrCoordinator:
    data = entry.runtime_data
    return data.status if name == "status" else data.coordinators[name]


async def async_setup_entry(
    hass: HomeAssistant,
    entry: HaarrConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the sensors of an application."""
    descriptions = [VERSION, *APP_SENSORS.get(entry.runtime_data.app_type, ())]
    async_add_entities(
        HaarrSensor(_coordinator(entry, description.coordinator), description)
        for description in descriptions
    )


class HaarrSensor(HaarrEntity[HaarrCoordinator], SensorEntity):
    """A sensor whose value is computed from coordinator data."""

    entity_description: HaarrSensorEntityDescription
    # Lists for dashboards: not worth keeping in the recorder history.
    _unrecorded_attributes = frozenset({"indexers", "series", "items"})

    @property
    def native_value(self) -> StateType:
        """Return the state."""
        return self.entity_description.value_fn(self.coordinator.data)

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        """Return the attributes."""
        if self.entity_description.attributes_fn is None:
            return None
        max_items = int(
            self.coordinator.config_entry.options.get(CONF_MAX_ITEMS, DEFAULT_MAX_ITEMS)
        )
        return {
            key: value[:max_items] if isinstance(value, list) else value
            for key, value in self.entity_description.attributes_fn(
                self.coordinator.data
            ).items()
        }
