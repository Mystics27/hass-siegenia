"""Diagnostics support for the Siegenia integration."""
from __future__ import annotations

import json
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .const import DOMAIN


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: ConfigEntry
) -> dict[str, Any]:
    """Return diagnostics for a config entry."""
    coordinator = hass.data.get(DOMAIN, {}).get(entry.entry_id)
    data = coordinator.data if coordinator else {}

    return {
        "entry": {
            "title": entry.title,
            "data": {k: ("***" if k == "password" else v) for k, v in entry.data.items()},
        },
        "device_info": data.get("device_info", {}),
        "device_type": data.get("device_type", 0),
        "data": json.loads(json.dumps(data.get("raw", {}), default=str)),
    }