"""Services for the Siegenia integration."""
from __future__ import annotations

import logging

import voluptuous as vol

from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.helpers import config_validation as cv

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)

SERVICE_SET_FAN_LEVEL = "set_fan_level"
SERVICE_SET_FAN_POWER = "set_fan_power"
SERVICE_SET_FAN_MODE = "set_fan_mode"
SERVICE_SET_AUTOMODE = "set_automode"
SERVICE_SET_NIGHT_COOLING = "set_night_cooling"

SET_FAN_LEVEL_SCHEMA = vol.Schema(
    {
        vol.Required("entity_id"): cv.entity_ids,
        vol.Required("level"): vol.All(vol.Coerce(int), vol.Range(min=0, max=7)),
    }
)

SET_FAN_POWER_SCHEMA = vol.Schema(
    {
        vol.Required("entity_id"): cv.entity_ids,
        vol.Required("percent"): vol.All(vol.Coerce(int), vol.Range(min=0, max=100)),
    }
)

SET_FAN_MODE_SCHEMA = vol.Schema(
    {
        vol.Required("entity_id"): cv.entity_ids,
        vol.Required("mode"): vol.In(["IN", "OUT", "IN_OUT", "IN_OUT_WRG", "AUTO"]),
    }
)

SET_AUTOMODE_SCHEMA = vol.Schema(
    {
        vol.Required("entity_id"): cv.entity_ids,
        vol.Required("enabled"): cv.boolean,
    }
)

SET_NIGHT_COOLING_SCHEMA = vol.Schema(
    {
        vol.Required("entity_id"): cv.entity_ids,
        vol.Required("enabled"): cv.boolean,
    }
)


def _resolve_coordinator(hass: HomeAssistant, entity_id: str):
    """Find the coordinator that belongs to the given entity."""
    registry = hass.data.get("entity_registry")
    entity = registry.async_get(entity_id) if registry else None
    if not entity or not entity.unique_id:
        return None
    # unique_id is "<entry_id>_<key>"
    entry_id = entity.unique_id.rsplit("_", 1)[0]
    return hass.data.get(DOMAIN, {}).get(entry_id)


async def async_setup_services(hass: HomeAssistant) -> None:
    """Set up the services for the Siegenia integration."""

    async def _call_coordinators(call: ServiceCall, action) -> None:
        for entity_id in call.data["entity_id"]:
            coordinator = _resolve_coordinator(hass, entity_id)
            if coordinator is None:
                _LOGGER.warning("No Siegenia device found for %s", entity_id)
                continue
            await action(coordinator)

    async def async_set_fan_level(call: ServiceCall) -> None:
        """Set an exact fan level (AEROPAC)."""
        level = call.data["level"]
        await _call_coordinators(call, lambda c: c.async_set_fan_level(level))

    async def async_set_fan_power(call: ServiceCall) -> None:
        """Set the fan power in percent."""
        percent = call.data["percent"]
        await _call_coordinators(call, lambda c: c.async_set_fan_power(percent))

    async def async_set_fan_mode(call: ServiceCall) -> None:
        """Set the fan mode."""
        mode = call.data["mode"]
        await _call_coordinators(call, lambda c: c.async_set_fan_mode(mode))

    async def async_set_automode(call: ServiceCall) -> None:
        """Enable/disable automatic mode."""
        enabled = call.data["enabled"]
        await _call_coordinators(call, lambda c: c.async_set_automode(enabled))

    async def async_set_night_cooling(call: ServiceCall) -> None:
        """Enable/disable night cooling."""
        enabled = call.data["enabled"]
        await _call_coordinators(call, lambda c: c.async_set_night_cooling(enabled))

    hass.services.async_register(
        DOMAIN, SERVICE_SET_FAN_LEVEL, async_set_fan_level, schema=SET_FAN_LEVEL_SCHEMA
    )
    hass.services.async_register(
        DOMAIN, SERVICE_SET_FAN_POWER, async_set_fan_power, schema=SET_FAN_POWER_SCHEMA
    )
    hass.services.async_register(
        DOMAIN, SERVICE_SET_FAN_MODE, async_set_fan_mode, schema=SET_FAN_MODE_SCHEMA
    )
    hass.services.async_register(
        DOMAIN, SERVICE_SET_AUTOMODE, async_set_automode, schema=SET_AUTOMODE_SCHEMA
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_SET_NIGHT_COOLING,
        async_set_night_cooling,
        schema=SET_NIGHT_COOLING_SCHEMA,
    )