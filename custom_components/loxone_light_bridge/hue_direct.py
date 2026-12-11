"""Hue effects with colour and speed: one CLIP v2 request per Hue light.

The Home Assistant Hue integration sets only the effect name (no colour, no speed). For these the bridge uses the
connection of the Hue integration itself (no own key, no own login): ``entry.runtime_data.api`` (aiohue v2).
If this is not possible (no Hue light, old bridge, other version of the integration), the caller falls back to
``light.turn_on`` with the effect name.
"""

from __future__ import annotations

import logging
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er

from .logic import effects

LOG = logging.getLogger(__package__)

HUE_DOMAIN = "hue"
LIGHT_PATH = "clip/v2/resource/light/{}"


class HueTargets:
    """The Hue lights behind one Home Assistant light entity (a light, a room or a zone)."""

    def __init__(self, api: Any, light_ids: list[str]) -> None:
        self.api = api
        self.light_ids = light_ids


def _api_for(hass: HomeAssistant, config_entry_id: str | None) -> Any:
    if not config_entry_id:
        return None
    entry = hass.config_entries.async_get_entry(config_entry_id)
    if entry is None or entry.domain != HUE_DOMAIN:
        return None
    bridge = getattr(entry, "runtime_data", None)
    api = getattr(bridge, "api", None)
    if api is None or not hasattr(api, "request") or not hasattr(api, "lights"):
        return None  # Hue API v1 or unknown version of the integration
    return api


def resolve(hass: HomeAssistant, entity_id: str) -> HueTargets | None:
    """Find the Hue lights of an entity. None when the entity is no Hue light of an API v2 bridge."""
    entry = er.async_get(hass).async_get(entity_id)
    if entry is None or entry.platform != HUE_DOMAIN:
        return None
    api = _api_for(hass, entry.config_entry_id)
    if api is None:
        return None
    rid = str(entry.unique_id)
    try:
        if rid in api.lights:
            return HueTargets(api, [rid])
        groups = getattr(api, "groups", None)
        grouped = getattr(groups, "grouped_light", None)
        if grouped is not None and rid in grouped:
            ids = [str(light.id) for light in grouped.get_lights(rid)]
            return HueTargets(api, ids) if ids else None
    except Exception:  # noqa: BLE001 - other version of aiohue: fall back to Home Assistant
        LOG.debug("Cannot read the Hue lights of %s", entity_id, exc_info=True)
    return None


class EffectCache:
    """Effect names per Hue light, read once from the bridge."""

    def __init__(self) -> None:
        self._known: dict[str, list[str]] = {}

    async def effects(self, api: Any, light_id: str) -> list[str]:
        if light_id in self._known:
            return self._known[light_id]
        names: list[str] = []
        try:
            data = await api.request("get", LIGHT_PATH.format(light_id))
            resource = data[0] if isinstance(data, list) and data else data
            names = effects.supported_effects(resource)
        except Exception:  # noqa: BLE001 - the light stays usable without effects
            LOG.debug("Cannot read the effects of Hue light %s", light_id, exc_info=True)
        self._known[light_id] = names
        return names

    def clear(self) -> None:
        self._known.clear()


async def async_send(targets: HueTargets, cache: EffectCache, look: effects.Look, effect: str | None, speed: float | None) -> int:
    """Send effect, colour and speed to every Hue light of the target. Returns the number of lights that took it."""
    done = 0
    for light_id in targets.light_ids:
        supported = await cache.effects(targets.api, light_id)
        body = effects.hue_payload(look, effect, speed, supported)
        try:
            await targets.api.request("put", LIGHT_PATH.format(light_id), json=body)
            done += 1
        except Exception as err:  # noqa: BLE001 - one light must not stop the others
            LOG.warning("Hue light %s did not take the effect: %s", light_id, err)
    return done
