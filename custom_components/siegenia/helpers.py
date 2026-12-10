"""Helper functions for the Siegenia integration."""
from __future__ import annotations

from typing import Any

from homeassistant.helpers.entity import DeviceInfo

from .const import DEVICE_TYPE_MAP, DOMAIN


def flatten_data(
    data: Any, prefix: str = "", fields: dict[str, Any] | None = None
) -> dict[str, Any]:
    """Flatten nested device payloads into dotted keys.

    Time objects ({"hour": 8, "minute": 0}) are converted to "HH:MM",
    date/time objects to "YYYY-MM-DD HH:MM".
    """
    if fields is None:
        fields = {}
    if not isinstance(data, dict):
        return fields

    for key, value in data.items():
        path = f"{prefix}.{key}" if prefix else str(key)
        if isinstance(value, dict):
            if {"year", "month", "day", "hour", "minute"} <= set(value):
                fields[path] = (
                    f"{int(value['year']):04d}-{int(value['month']):02d}-"
                    f"{int(value['day']):02d} {int(value['hour']):02d}:"
                    f"{int(value['minute']):02d}"
                )
            elif {"hour", "minute"} <= set(value):
                text = f"{int(value['hour']):02d}:{int(value['minute']):02d}"
                if "second" in value:
                    text += f":{int(value['second']):02d}"
                fields[path] = text
            else:
                flatten_data(value, path, fields)
        else:
            fields[path] = value
    return fields


def device_model(device_type: Any) -> str:
    """Return a proper model string for the device registry."""
    if isinstance(device_type, bool):
        return "Siegenia"
    if isinstance(device_type, int):
        return DEVICE_TYPE_MAP.get(device_type, f"Siegenia Typ {device_type}")
    if isinstance(device_type, str) and device_type.strip():
        return device_type.strip()
    return "Siegenia"


def _as_str(value: Any) -> str | None:
    """Convert a value to a string (device registry requires strings)."""
    if value is None:
        return None
    if isinstance(value, str):
        return value.strip() or None
    return str(value)


def build_device_info(entry_id: str, info: dict[str, Any] | None) -> DeviceInfo:
    """Build a DeviceInfo with strictly string typed registry fields."""
    info = info or {}

    name = (
        info.get("devicename")
        or info.get("systemname")
        or info.get("devicefloor")
        or "Siegenia"
    )
    model = device_model(info.get("type"))

    device_info = DeviceInfo(
        identifiers={(DOMAIN, entry_id)},
        name=str(name),
        manufacturer="Siegenia",
        model=model,
    )

    sw_version = _as_str(info.get("softwareversion") or info.get("swversion"))
    hw_version = _as_str(info.get("hardwareversion") or info.get("hwversion"))
    serial = _as_str(
        info.get("serialnr") or info.get("serialnumber") or info.get("mac")
    )

    if sw_version:
        device_info["sw_version"] = sw_version
    if hw_version:
        device_info["hw_version"] = hw_version
    if serial:
        device_info["serial_number"] = serial

    return device_info