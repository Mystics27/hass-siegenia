"""Support for the Siegenia fan mode select."""
from __future__ import annotations

import logging

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN, FAN_MODE_BY_ID, FAN_MODES_BY_DEVICE_TYPE
from .coordinator import SiegeniaDataUpdateCoordinator
from .entity import SiegeniaEntity

_LOGGER = logging.getLogger(__name__)

ALL_MODES = ["IN", "OUT", "IN_OUT", "IN_OUT_WRG", "AUTO"]


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Siegenia fan mode select."""
    coordinator: SiegeniaDataUpdateCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([SiegeniaFanModeSelect(coordinator, entry)])


class SiegeniaFanModeSelect(SiegeniaEntity, SelectEntity):
    """Select the operating mode of the ventilation unit."""

    _attr_translation_key = "fan_mode"
    _attr_icon = "mdi:air-filter"

    def __init__(
        self,
        coordinator: SiegeniaDataUpdateCoordinator,
        entry: ConfigEntry,
    ) -> None:
        """Initialize the select entity."""
        super().__init__(coordinator, entry, "fan_mode")

        modes = FAN_MODES_BY_DEVICE_TYPE.get(self.device_type, ALL_MODES)
        self._attr_options = modes

    @property
    def current_option(self) -> str | None:
        """Return the current fan mode."""
        mode = self.value_of("fanmode")
        if mode is None:
            return None
        mode = str(mode)
        if mode in self._attr_options:
            return mode
        try:
            return FAN_MODE_BY_ID.get(int(mode))
        except (TypeError, ValueError):
            return None

    async def async_select_option(self, option: str) -> None:
        """Change the fan mode."""
        try:
            _LOGGER.debug("Setting fan mode to %s", option)
            await self.coordinator.async_set_fan_mode(option)
        except Exception as err:  # pylint: disable=broad-except
            _LOGGER.error("Error setting fan mode: %s", err)