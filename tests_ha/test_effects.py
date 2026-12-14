"""Effects: colour, effect and speed of one light are collected and sent together."""

from __future__ import annotations

import asyncio
from typing import Any
from unittest.mock import AsyncMock, patch

from pytest_homeassistant_custom_component.common import MockConfigEntry, async_mock_service

from custom_components.loxone_light_bridge import hue_client

from .conftest import COLOR_LIGHT, MINISERVER

EFFECT_LIGHT = {**COLOR_LIGHT, "supported_features": 32 | 4, "effect_list": ["off", "candle", "fire"]}
RESOURCE = [{"id": "l1", "effects_v2": {"action": {"effect_values": ["no_effect", "candle", "fire"]}}}]


async def _send(hass: Any, entry: MockConfigEntry, data: bytes) -> None:
    entry.runtime_data.handle_datagram(data, MINISERVER)
    await asyncio.sleep(entry.runtime_data.effect_window + 0.05)
    await hass.async_block_till_done()


def _fake_api(hass: Any) -> hue_client.HueClient:
    """A paired Hue bridge with its own key; the requests are recorded, nothing leaves the test."""
    api = hue_client.HueClient(hass, "192.0.2.30", "example-key-0123456789abcdef")

    async def request(method: str, path: str, body: dict[str, Any] | None = None) -> Any:
        return RESOURCE if method == "get" else []

    api._request = AsyncMock(side_effect=request)  # type: ignore[method-assign]
    return api


def _puts(api: Any) -> list[Any]:
    return [c for c in api._request.call_args_list if c.args[0] == "put"]


async def test_plain_light_needs_no_wait(hass: Any, loaded: MockConfigEntry) -> None:
    turn_on = async_mock_service(hass, "light", "turn_on")
    loaded.runtime_data.handle_datagram(b"LB;desk;50", MINISERVER)
    await hass.async_block_till_done()
    assert len(turn_on) == 1
    assert loaded.runtime_data.channels == {}


async def test_hue_light_gets_one_request(hass: Any, loaded: MockConfigEntry) -> None:
    hass.states.async_set("light.desk", "off", EFFECT_LIGHT)
    turn_on = async_mock_service(hass, "light", "turn_on")
    api = _fake_api(hass)
    loaded.runtime_data.effect_window = 0.05
    with patch.object(hue_client, "async_targets", AsyncMock(return_value=(api, ["l1"]))):
        await _send(hass, loaded, b"LB;desk#fx;30\nLB;desk;100100100\nLB;desk#tempo;20")
        puts = _puts(api)
        assert len(puts) == 1  # collected: one command for three values
        body = puts[0].args[2]
        assert body["on"] == {"on": True}
        assert body["dimming"] == {"brightness": 100.0}
        action = body["effects_v2"]["action"]
        assert action["effect"] == "candle"
        assert action["parameters"]["speed"] == 0.2
        assert "color" in action["parameters"]
        assert "color" not in body
        assert loaded.runtime_data.channels["desk"].active is True

        await _send(hass, loaded, b"LB;desk#fx;0")
        body = _puts(api)[-1].args[2]
        assert body["effects_v2"] == {"action": {"effect": "no_effect"}}
        assert loaded.runtime_data.channels["desk"].active is False
    assert turn_on == []  # everything went to the Hue bridge


async def test_effect_off_wins_when_light_is_off(hass: Any, loaded: MockConfigEntry) -> None:
    hass.states.async_set("light.desk", "on", EFFECT_LIGHT)
    turn_off = async_mock_service(hass, "light", "turn_off")
    api = _fake_api(hass)
    loaded.runtime_data.effect_window = 0.05
    with patch.object(hue_client, "async_targets", AsyncMock(return_value=(api, ["l1"]))):
        await _send(hass, loaded, b"LB;desk#fx;40\nLB;desk;0")
    assert len(turn_off) == 1
    assert not _puts(api)


async def test_other_light_falls_back_to_effect_name(hass: Any, loaded: MockConfigEntry) -> None:
    hass.states.async_set("light.desk", "off", EFFECT_LIGHT)
    turn_on = async_mock_service(hass, "light", "turn_on")
    loaded.runtime_data.effect_window = 0.05
    with patch.object(hue_client, "async_targets", AsyncMock(return_value=None)):
        await _send(hass, loaded, b"LB;desk;100\nLB;desk#fx;40")
    assert any(call.data.get("brightness_pct") == 100 for call in turn_on)
    assert any(call.data.get("effect") == "fire" for call in turn_on)


async def test_unknown_effect_light_gets_only_colour(hass: Any, loaded: MockConfigEntry) -> None:
    hass.states.async_set("light.desk", "off", COLOR_LIGHT)  # no effect_list
    turn_on = async_mock_service(hass, "light", "turn_on")
    loaded.runtime_data.effect_window = 0.05
    with patch.object(hue_client, "async_targets", AsyncMock(return_value=None)):
        await _send(hass, loaded, b"LB;desk;100\nLB;desk#fx;40")
    assert len(turn_on) == 1 and "effect" not in turn_on[0].data


async def test_unknown_name_with_channel_is_rejected(hass: Any, loaded: MockConfigEntry) -> None:
    await _send(hass, loaded, b"LB;nothing#fx;30")
    assert loaded.runtime_data.stats.rejected["unknown_name"] == 1
