"""Support for Siegenia switches (auto mode, night cooling)."""
from __future__ import annotations

import logging

from homeassistant.components.switch import SwitchEntity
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
    """Set up the Siegenia switches."""
    coordinator: SiegeniaDataUpdateCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        [
            SiegeniaAutoModeSwitch(coordinator, entry),
            SiegeniaNightCoolingSwitch(coordinator, entry),
        ]
    )


class _SiegeniaSwitch(SiegeniaEntity, SwitchEntity):
    """Common switch implementation."""

    _attr_key = ""

    def __init__(self, coordinator, entry) -> None:
        super().__init__(coordinator, entry, self._attr_key)

    @property
    def is_on(self) -> bool:
        """Return if the switch is on."""
        return bool(self.value_of(self._attr_key, False))

    async def async_turn_on(self, **kwargs) -> None:
        """Turn the switch on."""
        await self._async_set(True)

    async def async_turn_off(self, **kwargs) -> None:
        """Turn the switch off."""
        await self._async_set(False)

    async def _async_set(self, state: bool) -> None:
        try:
            if self._attr_key == "automode":
                await self.coordinator.async_set_automode(state)
            else:
                await self.coordinator.async_set_night_cooling(state)
        except Exception as err:  # pylint: disable=broad-except
            _LOGGER.error("Error setting %s: %s", self._attr_key, err)


class SiegeniaAutoModeSwitch(_SiegeniaSwitch):
    """Automatic mode of the ventilation unit."""

    _attr_key = "automode"
    _attr_translation_key = "automode"
    _attr_icon = "mdi:auto-fix"


class SiegeniaNightCoolingSwitch(_SiegeniaSwitch):
    """Night cooling of the ventilation unit."""

    _attr_key = "night_cooling"
    _attr_translation_key = "night_cooling"
    _attr_icon = "mdi:weather-night"