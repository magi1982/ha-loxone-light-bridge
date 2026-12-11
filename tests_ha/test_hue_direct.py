"""Hue lights behind an entity, effect list cache, one request per light."""

from __future__ import annotations

from types import SimpleNamespace
from typing import Any
from unittest.mock import AsyncMock, MagicMock

from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.loxone_light_bridge import hue_direct
from custom_components.loxone_light_bridge.logic import effects


class _Grouped:
    def __init__(self, groups: dict[str, list[str]]) -> None:
        self.groups = groups

    def __contains__(self, rid: str) -> bool:
        return rid in self.groups

    def get_lights(self, rid: str) -> list[Any]:
        return [SimpleNamespace(id=i) for i in self.groups[rid]]


def _hue(hass: Any, api: Any) -> MockConfigEntry:
    entry = MockConfigEntry(domain="hue", data={"host": "192.0.2.30"})
    entry.add_to_hass(hass)
    entry.runtime_data = SimpleNamespace(api=api)
    return entry


def _api(lights: list[str], groups: dict[str, list[str]] | None = None) -> MagicMock:
    api = MagicMock()
    api.lights = set(lights)
    api.groups = SimpleNamespace(grouped_light=_Grouped(groups or {}))
    return api


async def test_resolve_light_and_zone(hass: Any) -> None:
    hue = _hue(hass, _api(["l1", "l2"], {"g1": ["l1", "l2"], "g2": []}))
    reg = er.async_get(hass)
    reg.async_get_or_create("light", "hue", "l1", config_entry=hue, suggested_object_id="lamp")
    reg.async_get_or_create("light", "hue", "g1", config_entry=hue, suggested_object_id="zone")
    reg.async_get_or_create("light", "hue", "g2", config_entry=hue, suggested_object_id="empty")
    reg.async_get_or_create("light", "hue", "zz", config_entry=hue, suggested_object_id="unknown")
    reg.async_get_or_create("light", "other", "x1", suggested_object_id="other")

    lamp = hue_direct.resolve(hass, "light.lamp")
    assert lamp is not None and lamp.light_ids == ["l1"]
    zone = hue_direct.resolve(hass, "light.zone")
    assert zone is not None and zone.light_ids == ["l1", "l2"]
    assert hue_direct.resolve(hass, "light.empty") is None
    assert hue_direct.resolve(hass, "light.unknown") is None
    assert hue_direct.resolve(hass, "light.other") is None
    assert hue_direct.resolve(hass, "light.missing") is None


async def test_resolve_without_v2_api(hass: Any) -> None:
    hue = _hue(hass, SimpleNamespace())  # API v1: no request, no lights
    er.async_get(hass).async_get_or_create("light", "hue", "l1", config_entry=hue, suggested_object_id="old")
    assert hue_direct.resolve(hass, "light.old") is None
    assert hue_direct._api_for(hass, None) is None
    assert hue_direct._api_for(hass, "nothing") is None


async def test_resolve_survives_other_aiohue(hass: Any) -> None:
    api = MagicMock()
    api.lights.__contains__.side_effect = RuntimeError("other version")
    hue = _hue(hass, api)
    er.async_get(hass).async_get_or_create("light", "hue", "l1", config_entry=hue, suggested_object_id="lamp")
    assert hue_direct.resolve(hass, "light.lamp") is None


async def test_send_with_cache_and_errors() -> None:
    calls: list[tuple[str, str, Any]] = []

    async def request(method: str, path: str, **kwargs: Any) -> Any:
        calls.append((method, path, kwargs.get("json")))
        if method == "get" and path.endswith("/bad"):
            raise RuntimeError("no light")
        if method == "get":
            return [{"effects_v2": {"action": {"effect_values": ["no_effect", "candle"]}}}]
        if path.endswith("/bad"):
            raise RuntimeError("busy")
        return []

    api = SimpleNamespace(request=AsyncMock(side_effect=request))
    cache = hue_direct.EffectCache()
    targets = hue_direct.HueTargets(api, ["l1", "bad"])
    look = effects.Look(60, (0.5, 0.4), None)
    assert await hue_direct.async_send(targets, cache, look, "candle", 0.3) == 1
    assert await hue_direct.async_send(targets, cache, look, "candle", None) == 1
    gets = [c for c in calls if c[0] == "get"]
    assert len(gets) == 2  # one per light, then from the cache
    put = next(c for c in calls if c[0] == "put" and c[1].endswith("/l1"))
    assert put[2]["effects_v2"]["action"]["effect"] == "candle"
    cache.clear()
    assert await cache.effects(api, "l1") == ["no_effect", "candle"]
