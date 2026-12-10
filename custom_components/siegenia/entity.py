"""Base entity for the Siegenia integration."""
from __future__ import annotations

from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import SiegeniaDataUpdateCoordinator
from .helpers import build_device_info


class SiegeniaEntity(CoordinatorEntity):
    """Base class for all Siegenia entities."""

    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: SiegeniaDataUpdateCoordinator,
        entry: ConfigEntry,
        key: str,
    ) -> None:
        """Initialize the entity."""
        super().__init__(coordinator)
        self._entry = entry
        self._key = key
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        self._attr_device_info = build_device_info(
            entry.entry_id, coordinator.data.get("device_info", {})
        )

    @property
    def device_type(self) -> int:
        """Return the numeric device type."""
        return (self.coordinator.data or {}).get("device_type", 0)

    @property
    def flat(self) -> dict[str, Any]:
        """Return the flattened device data."""
        return (self.coordinator.data or {}).get("flat", {})

    def value_of(self, path: str, default: Any = None) -> Any:
        """Return a value from the flattened device data."""
        return self.flat.get(path, default)