"""Sensors of the HAarr integration."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import (
    PERCENTAGE,
    EntityCategory,
    UnitOfInformation,
    UnitOfTime,
)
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


def _stat(data: Any, key: str) -> StateType:
    return (data.stats or {}).get(key)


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
    HaarrSensorEntityDescription(
        key="applications",
        translation_key="applications",
        coordinator="indexers",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: (
            None if data.applications is None else len(data.applications)
        ),
        attributes_fn=lambda data: {"applications": data.applications or []},
    ),
    HaarrSensorEntityDescription(
        key="queries",
        translation_key="queries",
        coordinator="indexers",
        state_class=SensorStateClass.TOTAL,
        entity_registry_enabled_default=False,
        value_fn=lambda data: _stat(data, "queries"),
        attributes_fn=lambda data: {
            "indexers": (data.stats or {}).get("indexers") or []
        },
    ),
    HaarrSensorEntityDescription(
        key="grabs",
        translation_key="grabs",
        coordinator="indexers",
        state_class=SensorStateClass.TOTAL,
        entity_registry_enabled_default=False,
        value_fn=lambda data: _stat(data, "grabs"),
    ),
    HaarrSensorEntityDescription(
        key="failed_queries",
        translation_key="failed_queries",
        coordinator="indexers",
        state_class=SensorStateClass.TOTAL,
        entity_registry_enabled_default=False,
        value_fn=lambda data: _stat(data, "failed_queries"),
    ),
    HaarrSensorEntityDescription(
        key="failed_grabs",
        translation_key="failed_grabs",
        coordinator="indexers",
        state_class=SensorStateClass.TOTAL,
        entity_registry_enabled_default=False,
        value_fn=lambda data: _stat(data, "failed_grabs"),
    ),
    HaarrSensorEntityDescription(
        key="average_response_time",
        translation_key="average_response_time",
        coordinator="indexers",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.MILLISECONDS,
        state_class=SensorStateClass.MEASUREMENT,
        entity_registry_enabled_default=False,
        value_fn=lambda data: _stat(data, "average_response_time"),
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

RADARR_SENSORS: tuple[HaarrSensorEntityDescription, ...] = (
    HaarrSensorEntityDescription(
        key="upcoming_movies",
        translation_key="upcoming_movies",
        coordinator="calendar",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: len(data.movies),
        attributes_fn=lambda data: {"movies": data.movies},
    ),
    HaarrSensorEntityDescription(
        key="upcoming_releases",
        translation_key="upcoming_releases",
        coordinator="calendar",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: data.upcoming_releases,
    ),
    HaarrSensorEntityDescription(
        key="wanted",
        translation_key="wanted_movies",
        coordinator="library",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: data.wanted_total,
        attributes_fn=lambda data: {"movies": data.wanted},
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
        key="movies",
        translation_key="movies",
        coordinator="library",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: data.movies_count,
    ),
)

APP_SENSORS: dict[AppType, tuple[HaarrSensorEntityDescription, ...]] = {
    AppType.PROWLARR: PROWLARR_SENSORS,
    AppType.SONARR: SONARR_SENSORS,
    AppType.RADARR: RADARR_SENSORS,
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
    entities: list[SensorEntity] = [
        HaarrSensor(_coordinator(entry, description.coordinator), description)
        for description in descriptions
    ]
    if entry.runtime_data.app_type in (AppType.SONARR, AppType.RADARR):
        library = entry.runtime_data.coordinators["library"]
        for folder in library.data.disk_space:
            entities.extend(
                FreeSpaceSensor(library, description, folder["path"])
                for description in FREE_SPACE_SENSORS
            )
    async_add_entities(entities)


class HaarrSensor(HaarrEntity[HaarrCoordinator], SensorEntity):
    """A sensor whose value is computed from coordinator data."""

    entity_description: HaarrSensorEntityDescription
    # Lists for dashboards: not worth keeping in the recorder history.
    _unrecorded_attributes = frozenset(
        {"indexers", "series", "movies", "items", "applications"}
    )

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


@dataclass(frozen=True, kw_only=True)
class FreeSpaceSensorEntityDescription(SensorEntityDescription):
    """Describe a free space sensor of a root folder."""

    value_key: str


FREE_SPACE_SENSORS: tuple[FreeSpaceSensorEntityDescription, ...] = (
    FreeSpaceSensorEntityDescription(
        key="free_space",
        translation_key="free_space",
        value_key="free",
        device_class=SensorDeviceClass.DATA_SIZE,
        native_unit_of_measurement=UnitOfInformation.BYTES,
        suggested_unit_of_measurement=UnitOfInformation.GIGABYTES,
        suggested_display_precision=0,
        state_class=SensorStateClass.MEASUREMENT,
        entity_registry_enabled_default=False,
    ),
    FreeSpaceSensorEntityDescription(
        key="free_space_percent",
        translation_key="free_space_percent",
        value_key="free_percent",
        native_unit_of_measurement=PERCENTAGE,
        suggested_display_precision=1,
        state_class=SensorStateClass.MEASUREMENT,
        entity_registry_enabled_default=False,
    ),
)


class FreeSpaceSensor(HaarrEntity[HaarrCoordinator], SensorEntity):
    """Free space of one root folder, in bytes or in percent."""

    entity_description: FreeSpaceSensorEntityDescription

    def __init__(
        self,
        coordinator: HaarrCoordinator,
        description: FreeSpaceSensorEntityDescription,
        path: str,
    ) -> None:
        """Initialise the sensor of one root folder."""
        super().__init__(coordinator, description)
        self._path = path
        self._attr_unique_id = f"{self._attr_unique_id}_{path}"
        self._attr_translation_placeholders = {"path": path}

    def _folder(self) -> dict[str, Any] | None:
        return next(
            (
                folder
                for folder in self.coordinator.data.disk_space
                if folder["path"] == self._path
            ),
            None,
        )

    @property
    def available(self) -> bool:
        """Return False when the folder is no longer reported."""
        return super().available and self._folder() is not None

    @property
    def native_value(self) -> StateType:
        """Return the free space."""
        folder = self._folder()
        return folder.get(self.entity_description.value_key) if folder else None
