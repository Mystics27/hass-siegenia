"""Data update coordinator for the Siegenia integration."""
from __future__ import annotations

import logging
from datetime import timedelta
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST, CONF_PASSWORD, CONF_PORT, CONF_USERNAME
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import CONF_USE_SSL, DOMAIN
from .device import SiegeniaDevice
from .helpers import flatten_data

_LOGGER = logging.getLogger(__name__)


class SiegeniaDataUpdateCoordinator(DataUpdateCoordinator):
    """Class to manage fetching data from the Siegenia device."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        """Initialize."""
        self.entry = entry
        self.device = SiegeniaDevice(
            host=entry.data[CONF_HOST],
            port=entry.data[CONF_PORT],
            username=entry.data[CONF_USERNAME],
            password=entry.data[CONF_PASSWORD],
            use_ssl=entry.data[CONF_USE_SSL],
        )

        self._raw: dict[str, Any] = {}
        self._info: dict[str, Any] = {}

        self.device.set_data_callback(self._handle_data_update)

        try:
            super().__init__(
                hass,
                _LOGGER,
                name=DOMAIN,
                update_interval=timedelta(seconds=30),
                config_entry=entry,
            )
        except TypeError:  # pragma: no cover - older HA versions
            super().__init__(
                hass,
                _LOGGER,
                name=DOMAIN,
                update_interval=timedelta(seconds=30),
            )

    # ------------------------------------------------------------------
    # Data handling
    # ------------------------------------------------------------------

    def _build_data(
        self, raw: dict[str, Any], info: dict[str, Any]
    ) -> dict[str, Any]:
        """Build the coordinator payload."""
        device_type = info.get("type")
        if not isinstance(device_type, int) or isinstance(device_type, bool):
            device_type = 0
        return {
            "raw": raw,
            "flat": flatten_data(raw),
            "device_info": info,
            "device_type": device_type,
        }

    async def _async_update_data(self) -> dict[str, Any]:
        """Update data from the device."""
        try:
            if not self.device.is_connected:
                await self.device.connect()
                if not await self.device.login():
                    raise UpdateFailed("Failed to login to device")

            device_state = await self.device.get_device_state()
            device_params = await self.device.get_device_params()
            device_info = await self.device.get_device_info()
            device_details = await self.device.get_device_details()

            raw = {**device_state, **device_params, **device_details}
            self._raw = raw
            self._info = device_info

            data = self._build_data(raw, device_info)
            _LOGGER.debug("Updated data: %s", data["flat"])
            return data

        except UpdateFailed:
            raise
        except Exception as err:
            _LOGGER.error("Error communicating with device: %s", err)
            raise UpdateFailed(f"Error communicating with device: {err}") from err

    def _handle_data_update(self, data: dict[str, Any]) -> None:
        """Handle real-time (pushed) data updates from the device."""
        if not data:
            return
        self._raw.update(data)
        if self.data is None:
            return
        self.async_set_updated_data(self._build_data(self._raw, self._info))

    async def async_shutdown(self) -> None:
        """Shutdown the coordinator."""
        if self.device:
            await self.device.disconnect()

    # ------------------------------------------------------------------
    # Write helpers
    # ------------------------------------------------------------------

    async def async_set_fan_level(self, level: int) -> None:
        """Set fan level (AEROPAC)."""
        await self.device.set_fan_level(level)
        await self.async_request_refresh()

    async def async_set_fan_power(self, percent: int) -> None:
        """Set fan power in percent."""
        await self.device.set_fan_power(percent)
        await self.async_request_refresh()

    async def async_set_fan_mode(self, mode: str) -> None:
        """Set the fan mode."""
        await self.device.set_fan_mode(mode)
        await self.async_request_refresh()

    async def async_set_device_active(self, active: bool) -> None:
        """Set device active state."""
        await self.device.set_device_active(active)
        await self.async_request_refresh()

    async def async_set_automode(self, active: bool) -> None:
        """Set automatic mode."""
        await self.device.set_automode(active)
        await self.async_request_refresh()

    async def async_set_night_cooling(self, active: bool) -> None:
        """Set night cooling."""
        await self.device.set_night_cooling(active)
        await self.async_request_refresh()