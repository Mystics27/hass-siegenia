"""Support for Siegenia binary sensors."""
from __future__ import annotations

import logging

from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .coordinator import SiegeniaDataUpdateCoordinator
from .entity import SiegeniaEntity

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Siegenia binary sensors."""
    coordinator: SiegeniaDataUpdateCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([SiegeniaActiveBinarySensor(coordinator, entry)])


class SiegeniaActiveBinarySensor(SiegeniaEntity, BinarySensorEntity):
    """Shows whether the device is active."""

    _attr_translation_key = "device_active"
    _attr_device_class = BinarySensorDeviceClass.RUNNING

    def __init__(
        self,
        coordinator: SiegeniaDataUpdateCoordinator,
        entry: ConfigEntry,
    ) -> None:
        """Initialize the binary sensor."""
        super().__init__(coordinator, entry, "device_active")

    @property
    def is_on(self) -> bool:
        """Return if the device is active."""
        return bool(
            self.value_of("deviceactive", self.value_of("devicestate.deviceactive", False))
        )