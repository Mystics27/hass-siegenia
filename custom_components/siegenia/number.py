"""Support for Siegenia number entities."""
from __future__ import annotations

import logging
from typing import Any

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import AEROPAC_FAN_LEVELS, DEVICE_TYPES_FAN_LEVEL, DOMAIN
from .coordinator import SiegeniaDataUpdateCoordinator
from .entity import SiegeniaEntity

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Siegenia number entity from a config entry."""
    coordinator: SiegeniaDataUpdateCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([SiegeniaFanNumber(coordinator, entry)])


class SiegeniaFanNumber(SiegeniaEntity, NumberEntity):
    """Representation of the Siegenia fan speed number entity."""

    _attr_mode = NumberMode.SLIDER
    _attr_icon = "mdi:fan"

    def __init__(
        self,
        coordinator: SiegeniaDataUpdateCoordinator,
        entry: ConfigEntry,
    ) -> None:
        """Initialize the number entity."""
        self._uses_levels = coordinator.data.get("device_type", 0) in DEVICE_TYPES_FAN_LEVEL

        if self._uses_levels:
            super().__init__(coordinator, entry, "fan_level")
            self._attr_translation_key = "fan_level"
            self._attr_native_min_value = 0
            self._attr_native_max_value = 7
            self._attr_native_step = 1
            self._attr_native_unit_of_measurement = None
        else:
            super().__init__(coordinator, entry, "fan_power")
            self._attr_translation_key = "fan_power"
            self._attr_native_min_value = 0
            self._attr_native_max_value = 100
            self._attr_native_step = 1
            self._attr_native_unit_of_measurement = "%"

    @property
    def native_value(self) -> float:
        """Return the current fan level / fan power."""
        if self._uses_levels:
            return float(self.value_of("fanlevel", 0) or 0)
        return float(self.value_of("fanpower", 0) or 0)

    async def async_set_native_value(self, value: float) -> None:
        """Set the fan level / fan power."""
        try:
            if self._uses_levels:
                level = int(value)
                _LOGGER.debug("Setting fan level to %s", level)
                await self.coordinator.async_set_fan_level(level)
                if level > 0:
                    await self.coordinator.async_set_device_active(True)
            else:
                power = int(value)
                _LOGGER.debug("Setting fan power to %s", power)
                await self.coordinator.async_set_fan_power(power)
                await self.coordinator.async_set_device_active(power > 0)
        except Exception as err:  # pylint: disable=broad-except
            _LOGGER.error("Error setting fan level: %s", err)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return additional state attributes."""
        attributes: dict[str, Any] = {}

        if self._uses_levels:
            fan_level = int(self.value_of("fanlevel", 0) or 0)
            attributes["level_name"] = AEROPAC_FAN_LEVELS.get(fan_level, "Unknown")
        else:
            attributes["fan_mode"] = self.value_of("fanmode")
            attributes["max_airflow"] = self.value_of("maxfanpower")
            attributes["automode"] = self.value_of("automode")

        attributes["device_active"] = bool(
            self.value_of("deviceactive", self.value_of("devicestate.deviceactive", False))
        )
        return attributes