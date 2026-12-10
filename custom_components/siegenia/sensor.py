"""Support for Siegenia sensors."""
from __future__ import annotations

import logging
from typing import Any, Callable

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import (
    PERCENTAGE,
    UnitOfTemperature,
    UnitOfVolumeFlowRate,
    CONCENTRATION_PARTS_PER_MILLION,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .coordinator import SiegeniaDataUpdateCoordinator
from .entity import SiegeniaEntity

_LOGGER = logging.getLogger(__name__)

SensorSpec = tuple[str, str, str | None, SensorDeviceClass | None, str | None]


SENSOR_SPECS: list[SensorSpec] = [
    ("temperature_indoor", "airbase.temperature.indoor", "Temperatur innen", SensorDeviceClass.TEMPERATURE, UnitOfTemperature.CELSIUS),
    ("temperature_outdoor", "airbase.temperature.outdoor", "Temperatur außen", SensorDeviceClass.TEMPERATURE, UnitOfTemperature.CELSIUS),
    ("humidity_indoor", "airbase.humidity.indoor", "Luftfeuchtigkeit innen", SensorDeviceClass.HUMIDITY, PERCENTAGE),
    ("humidity_outdoor", "airbase.humidity.outdoor", "Luftfeuchtigkeit außen", SensorDeviceClass.HUMIDITY, PERCENTAGE),
    ("co2", "airquality.co2content", "CO₂", SensorDeviceClass.CO2, CONCENTRATION_PARTS_PER_MILLION),
    ("co2_alt", "co2_value", "CO₂", SensorDeviceClass.CO2, CONCENTRATION_PARTS_PER_MILLION),
    ("voc", "airquality.voc", "VOC", None, None),
    ("air_quality", "airquality", "Luftqualität", None, None),
    ("max_airflow", "maxfanpower", "Max. Luftstrom", SensorDeviceClass.VOLUME_FLOW_RATE, UnitOfVolumeFlowRate.CUBIC_METERS_PER_HOUR),
    ("timer_remaining", "timer.remainingtime", "Timer Restlaufzeit", None, None),
]


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Siegenia sensors."""
    coordinator: SiegeniaDataUpdateCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        [SiegeniaSensor(coordinator, entry, spec) for spec in SENSOR_SPECS]
    )


class SiegeniaSensor(SiegeniaEntity, SensorEntity):
    """Representation of a Siegenia sensor."""

    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(
        self,
        coordinator: SiegeniaDataUpdateCoordinator,
        entry: ConfigEntry,
        spec: SensorSpec,
    ) -> None:
        """Initialize the sensor."""
        key, path, name, device_class, unit = spec
        super().__init__(coordinator, entry, key)

        self._path = path
        self._attr_translation_key = key
        self._attr_device_class = device_class
        if unit:
            self._attr_native_unit_of_measurement = unit

    @property
    def native_value(self) -> Any:
        """Return the sensor value."""
        value = self.value_of(self._path)
        if value is None:
            return None
        try:
            return float(value)
        except (TypeError, ValueError):
            return value

    @property
    def available(self) -> bool:
        """Return if the sensor has a value."""
        return super().available and self.value_of(self._path) is not None