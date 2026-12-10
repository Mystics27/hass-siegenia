"""Constants for the Siegenia integration."""
from __future__ import annotations

DOMAIN = "siegenia"

# Configuration constants
CONF_USE_SSL = "use_ssl"

# Default values
DEFAULT_PORT = 443
DEFAULT_USERNAME = "admin"
DEFAULT_USE_SSL = True

# Device types (identical to the ioBroker adapter)
DEVICE_TYPE_MAP: dict[int, str] = {
    1: "AEROPAC",
    2: "AEROMAT VT",
    3: "DRIVE axxent Family",
    4: "SENSOAIR",
    5: "AEROVITAL",
    6: "MHS Family",
    7: "ACS",
    8: "AEROTUBE",
    9: "GENIUS B",
    10: "Universal Module",
    11: "enOcean Converter Module",
    12: "VT Upgrade",
    13: "DRIVE CL",
    14: "AEROPLUS",
}

# Device types that use discrete fan levels 0-7
DEVICE_TYPES_FAN_LEVEL: set[int] = {1}

# Device types with fanpower in % and a fanmode
DEVICE_TYPES_FAN_POWER: set[int] = {2, 5, 8, 12, 14}

# Fan modes as sent/received by the device (numeric value <-> name)
FAN_MODES: dict[str, int] = {
    "IN": 1,
    "OUT": 2,
    "IN_OUT": 3,
    "IN_OUT_WRG": 4,
    "AUTO": 5,
}
FAN_MODE_BY_ID: dict[int, str] = {v: k for k, v in FAN_MODES.items()}

# Which fan modes are supported per device type
FAN_MODES_BY_DEVICE_TYPE: dict[int, list[str]] = {
    2: ["IN", "OUT", "IN_OUT", "IN_OUT_WRG"],
    5: ["IN", "OUT", "IN_OUT", "IN_OUT_WRG"],
    8: ["IN", "OUT", "IN_OUT", "AUTO"],
    12: ["IN", "OUT", "IN_OUT", "IN_OUT_WRG", "AUTO"],
    14: ["IN", "OUT", "IN_OUT", "IN_OUT_WRG", "AUTO"],
}

# AEROPAC specific constants
AEROPAC_FAN_LEVELS: dict[int, str] = {
    0: "Off",
    1: "Level 1",
    2: "Level 2",
    3: "Level 3",
    4: "Level 4",
    5: "Level 5",
    6: "Level 6",
    7: "Level 7",
}

# WebSocket timeouts
WS_TIMEOUT = 10
WS_HEARTBEAT_INTERVAL = 30