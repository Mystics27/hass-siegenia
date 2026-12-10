"""Support for Siegenia fans."""
from __future__ import annotations

import logging
from typing import Any

from homeassistant.components.fan import FanEntity, FanEntityFeature
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import (
    AEROPAC_FAN_LEVELS,
    DEVICE_TYPES_FAN_LEVEL,
    DOMAIN,
    FAN_MODES_BY_DEVICE_TYPE,
)
from .coordinator import SiegeniaDataUpdateCoordinator
from .entity import SiegeniaEntity

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Siegenia fan from a config entry."""
    coordinator: SiegeniaDataUpdateCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([SiegeniaFan(coordinator, entry)])


class SiegeniaFan(SiegeniaEntity, FanEntity):
    """Representation of a Siegenia fan."""

    _attr_translation_key = "fan"

    def __init__(
        self,
        coordinator: SiegeniaDataUpdateCoordinator,
        entry: ConfigEntry,
    ) -> None:
        """Initialize the fan."""
        super().__init__(coordinator, entry, "fan")

        self._uses_levels = self.device_type in DEVICE_TYPES_FAN_LEVEL

        features = (
            FanEntityFeature.TURN_ON
            | FanEntityFeature.TURN_OFF
            | FanEntityFeature.SET_SPEED
        )
        self._attr_preset_modes = []
        if not self._uses_levels:
            modes = FAN_MODES_BY_DEVICE_TYPE.get(self.device_type)
            if modes:
                self._attr_preset_modes = modes
                features |= FanEntityFeature.PRESET_MODE
        self._attr_supported_features = features

        if self._uses_levels:
            self._attr_speed_count = 7

    # ------------------------------------------------------------------
    # State
    # ------------------------------------------------------------------

    @property
    def is_on(self) -> bool:
        """Return true if the fan is running."""
        device_active = bool(self.value_of("deviceactive", self.value_of("devicestate.deviceactive", False)))
        if self._uses_levels:
            return device_active and int(self.value_of("fanlevel", 0) or 0) > 0
        return device_active and int(self.value_of("fanpower", 0) or 0) > 0

    @property
    def percentage(self) -> int | None:
        """Return the current speed in percent."""
        if self._uses_levels:
            level = int(self.value_of("fanlevel", 0) or 0)
            if level == 0:
                return 0
            return int(round((level / 7) * 100))
        power = self.value_of("fanpower")
        return int(power) if power is not None else None

    @property
    def preset_mode(self) -> str | None:
        """Return the current fan mode."""
        if not self._attr_preset_modes:
            return None
        mode = self.value_of("fanmode")
        if mode is None:
            return None
        mode = str(mode)
        if mode in self._attr_preset_modes:
            return mode
        # Device may send the numeric representation
        try:
            from .const import FAN_MODE_BY_ID

            return FAN_MODE_BY_ID.get(int(mode))
        except (TypeError, ValueError):
            return None

    # ------------------------------------------------------------------
    # Commands
    # ------------------------------------------------------------------

    async def async_turn_on(
        self,
        percentage: int | None = None,
        preset_mode: str | None = None,
        **kwargs: Any,
    ) -> None:
        """Turn on the fan."""
        try:
            if preset_mode:
                await self.coordinator.async_set_fan_mode(preset_mode)
            if percentage is not None:
                await self.async_set_percentage(percentage)
            elif not self._uses_levels:
                power = self.value_of("fanpower", 0) or 0
                if not power:
                    await self.coordinator.async_set_fan_power(30)
            await self.coordinator.async_set_device_active(True)
        except Exception as err:  # pylint: disable=broad-except
            _LOGGER.error("Error turning on fan: %s", err)

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn off the fan."""
        try:
            if self._uses_levels:
                await self.coordinator.async_set_fan_level(0)
            else:
                await self.coordinator.async_set_fan_power(0)
            await self.coordinator.async_set_device_active(False)
        except Exception as err:  # pylint: disable=broad-except
            _LOGGER.error("Error turning off fan: %s", err)

    async def async_set_percentage(self, percentage: int) -> None:
        """Set the speed of the fan."""
        try:
            percentage = max(0, min(100, int(percentage)))
            if self._uses_levels:
                level = int(round((percentage / 100) * 7))
                await self.coordinator.async_set_fan_level(level)
            else:
                await self.coordinator.async_set_fan_power(percentage)
        except Exception as err:  # pylint: disable=broad-except
            _LOGGER.error("Error setting fan percentage: %s", err)

    async def async_set_preset_mode(self, preset_mode: str) -> None:
        """Set the fan mode (IN/OUT/IN_OUT/IN_OUT_WRG/AUTO)."""
        try:
            await self.coordinator.async_set_fan_mode(preset_mode)
        except Exception as err:  # pylint: disable=broad-except
            _LOGGER.error("Error setting fan mode: %s", err)

    # ------------------------------------------------------------------
    # Attributes
    # ------------------------------------------------------------------

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return additional state attributes."""
        attributes: dict[str, Any] = {}

        if self._uses_levels:
            fan_level = int(self.value_of("fanlevel", 0) or 0)
            attributes["fan_level"] = fan_level
            attributes["fan_level_name"] = AEROPAC_FAN_LEVELS.get(fan_level, "Unknown")
        else:
            attributes["fan_power"] = self.value_of("fanpower")
            attributes["fan_mode"] = self.value_of("fanmode")
            attributes["max_airflow"] = self.value_of("maxfanpower")
            attributes["automode"] = self.value_of("automode")
            attributes["night_cooling"] = self.value_of("night_cooling")

        attributes["device_active"] = bool(
            self.value_of("deviceactive", self.value_of("devicestate.deviceactive", False))
        )

        timer_remaining = self.value_of("timer.remainingtime")
        if timer_remaining:
            attributes["timer_remaining"] = timer_remaining
        if "timer.activetimer" in self.flat:
            attributes["timer_active"] = self.value_of("timer.activetimer")

        warnings = self.value_of("warnings")
        if warnings:
            attributes["warnings"] = warnings

        return attributes