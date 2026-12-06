"""Diagnostic sensors of the bridge: received commands, applied commands, feedback, rejected messages, last command."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.sensor import SensorEntity, SensorStateClass
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .bridge import Bridge
from .const import DOMAIN, SIGNAL_STATS, VERSION

# Push only: the sensors never poll a device.
PARALLEL_UPDATES = 0


@dataclass(frozen=True)
class DiagDesc:
    key: str
    value: Callable[[Bridge], Any]
    counter: bool = True
    enabled: bool = True


DIAGNOSTICS = (
    DiagDesc("received", lambda b: b.stats.received),
    DiagDesc("applied", lambda b: b.stats.applied),
    DiagDesc("feedback_sent", lambda b: b.stats.feedback),
    DiagDesc("rejected", lambda b: sum(b.stats.rejected.values())),
    DiagDesc("last_command", lambda b: b.stats.last_command, counter=False),
    DiagDesc("mappings", lambda b: len(b.mappings), counter=False),
)


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    bridge: Bridge = entry.runtime_data
    async_add_entities([DiagnosticSensor(bridge, desc) for desc in DIAGNOSTICS])


class DiagnosticSensor(SensorEntity):
    _attr_has_entity_name = True
    _attr_should_poll = False
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, bridge: Bridge, desc: DiagDesc) -> None:
        self._bridge = bridge
        self._desc = desc
        entry = bridge.entry
        self._attr_unique_id = f"{entry.entry_id}_{desc.key}"
        self._attr_translation_key = desc.key
        self._attr_entity_registry_enabled_default = desc.enabled
        if desc.counter:
            self._attr_state_class = SensorStateClass.TOTAL_INCREASING
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=f"Loxone Light Bridge ({entry.title})",
            manufacturer="magi builds",
            model="Loxone Light Bridge",
            sw_version=VERSION,
            entry_type=DeviceEntryType.SERVICE,
        )
        self._update()

    def _update(self) -> None:
        self._attr_native_value = self._desc.value(self._bridge)
        if self._desc.key == "rejected":
            self._attr_extra_state_attributes = dict(self._bridge.stats.rejected)

    async def async_added_to_hass(self) -> None:
        self.async_on_remove(async_dispatcher_connect(self.hass, SIGNAL_STATS.format(self._bridge.entry.entry_id), self._refresh))

    @callback
    def _refresh(self) -> None:
        self._update()
        self.async_write_ha_state()
