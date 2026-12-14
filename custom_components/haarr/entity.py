"""Base entity of the HAarr integration."""

from __future__ import annotations

from typing import TYPE_CHECKING

from homeassistant.const import CONF_URL
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity import EntityDescription
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import APP_NAMES, DOMAIN
from .coordinator import HaarrCoordinator

if TYPE_CHECKING:
    from . import HaarrConfigEntry


def device_info(entry: HaarrConfigEntry) -> DeviceInfo:
    """Return the device of a config entry: one device per application."""
    data = entry.runtime_data
    return DeviceInfo(
        identifiers={(DOMAIN, entry.entry_id)},
        name=entry.title,
        model=APP_NAMES[data.app_type],
        sw_version=data.status.data.version if data.status.data else None,
        configuration_url=entry.data[CONF_URL],
        entry_type=DeviceEntryType.SERVICE,
    )


class HaarrEntity[CoordinatorT: HaarrCoordinator](CoordinatorEntity[CoordinatorT]):
    """An entity bound to one coordinator of one application."""

    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: CoordinatorT,
        description: EntityDescription,
    ) -> None:
        """Initialise the entity."""
        super().__init__(coordinator)
        entry = coordinator.config_entry
        self.entity_description = description
        self._attr_unique_id = f"{entry.entry_id}_{description.key}"
        self._attr_device_info = device_info(entry)
