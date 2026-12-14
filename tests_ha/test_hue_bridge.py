"""Own pairing with a Hue bridge (sub-entry) and effects over the own key (example addresses and ids only)."""

from __future__ import annotations

import asyncio
from typing import Any

from homeassistant.config_entries import SOURCE_RECONFIGURE, SOURCE_USER
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_mock_service
from pytest_homeassistant_custom_component.test_util.aiohttp import AiohttpClientMocker

from custom_components.loxone_light_bridge.const import HUE_KEY, SUBENTRY_HUE
from custom_components.loxone_light_bridge.diagnostics import async_get_config_entry_diagnostics

from .conftest import COLOR_LIGHT, MINISERVER

HOST = "192.0.2.30"
BRIDGE_ID = "001788fffe123456"
KEY = "AbCdEfGhIjKlMnOpQrStUvWxYz0123456789-_ab"
L1 = "11111111-1111-4111-8111-111111111111"
L2 = "22222222-2222-4222-8222-222222222222"
GROUP = "44444444-4444-4444-8444-444444444444"
ZONE = "55555555-5555-4555-8555-555555555555"
DEV = "33333333-3333-4333-8333-333333333333"
BASE = f"https://{HOST}/clip/v2/resource"
EFFECT_LIGHT = {**COLOR_LIGHT, "supported_features": 32 | 4, "effect_list": ["off", "candle", "fire"]}
RESOURCE = {"data": [{"id": L1, "effects_v2": {"action": {"effect_values": ["no_effect", "candle", "fire"]}}}]}


def _pairing(aioclient_mock: AiohttpClientMocker, answer: Any) -> None:
    aioclient_mock.get(f"https://{HOST}/api/0/config", json={"bridgeid": BRIDGE_ID.upper(), "name": "Hue"})
    aioclient_mock.post(f"https://{HOST}/api", json=answer)


async def _start(hass: Any, entry: MockConfigEntry) -> Any:
    return await hass.config_entries.subentries.async_init((entry.entry_id, SUBENTRY_HUE), context={"source": SOURCE_USER})


async def test_pair_needs_the_link_button(hass: Any, loaded: MockConfigEntry, aioclient_mock: AiohttpClientMocker) -> None:
    result = await _start(hass, loaded)
    assert result["type"] is FlowResultType.FORM and result["step_id"] == "user"
    result = await hass.config_entries.subentries.async_configure(result["flow_id"], {"host": "localhost; rm"})
    assert result["errors"] == {"host": "bad_host"}

    _pairing(aioclient_mock, [{"error": {"type": 101, "description": "link button not pressed"}}])
    result = await hass.config_entries.subentries.async_configure(result["flow_id"], {"host": HOST})
    assert result["errors"] == {"base": "link_not_pressed"}

    aioclient_mock.clear_requests()
    _pairing(aioclient_mock, [{"success": {"username": KEY, "clientkey": "ignored"}}])
    result = await hass.config_entries.subentries.async_configure(result["flow_id"], {"host": HOST})
    assert result["type"] is FlowResultType.CREATE_ENTRY
    sub = next(s for s in loaded.subentries.values() if s.subentry_type == SUBENTRY_HUE)
    assert sub.unique_id == BRIDGE_ID and sub.data == {"host": HOST, "bridge_id": BRIDGE_ID, HUE_KEY: KEY}
    body = aioclient_mock.mock_calls[-1][2]
    assert body == {"devicetype": "loxone_light_bridge#home_assistant", "generateclientkey": True}

    # the same Hue bridge again
    result = await _start(hass, loaded)
    result = await hass.config_entries.subentries.async_configure(result["flow_id"], {"host": HOST})
    assert result["type"] is FlowResultType.ABORT and result["reason"] == "already_configured"

    # the key never goes into the diagnostics
    await hass.async_block_till_done()
    diag = await async_get_config_entry_diagnostics(hass, loaded)
    assert KEY not in str(diag)


async def test_pair_errors(hass: Any, loaded: MockConfigEntry, aioclient_mock: AiohttpClientMocker) -> None:
    aioclient_mock.get(f"https://{HOST}/api/0/config", exc=TimeoutError())
    result = await _start(hass, loaded)
    result = await hass.config_entries.subentries.async_configure(result["flow_id"], {"host": HOST})
    assert result["errors"] == {"base": "cannot_connect"}
    aioclient_mock.clear_requests()
    aioclient_mock.get(f"https://{HOST}/api/0/config", json={"name": "not a Hue bridge"})
    result = await hass.config_entries.subentries.async_configure(result["flow_id"], {"host": HOST})
    assert result["errors"] == {"base": "bad_answer"}


def _with_hue(hass: Any, entry: MockConfigEntry) -> None:
    from homeassistant.config_entries import ConfigSubentry

    hass.config_entries.async_add_subentry(
        entry,
        ConfigSubentry(
            data={"host": HOST, "bridge_id": BRIDGE_ID, HUE_KEY: KEY},
            subentry_type=SUBENTRY_HUE,
            title=f"Hue bridge {HOST}",
            unique_id=BRIDGE_ID,
        ),
    )


async def test_reconfigure(hass: Any, loaded: MockConfigEntry, aioclient_mock: AiohttpClientMocker) -> None:
    _with_hue(hass, loaded)
    sub_id = next(s.subentry_id for s in loaded.subentries.values() if s.subentry_type == SUBENTRY_HUE)
    result = await hass.config_entries.subentries.async_init(
        (loaded.entry_id, SUBENTRY_HUE), context={"source": SOURCE_RECONFIGURE, "subentry_id": sub_id}
    )
    assert result["step_id"] == "reconfigure"
    aioclient_mock.get("https://192.0.2.31/api/0/config", json={"bridgeid": "001788FFFE654321"})
    aioclient_mock.post("https://192.0.2.31/api", json=[{"success": {"username": KEY}}])
    result = await hass.config_entries.subentries.async_configure(result["flow_id"], {"host": "192.0.2.31"})
    assert result["errors"] == {"base": "other_bridge"}
    new_key = KEY[::-1]
    _pairing(aioclient_mock, [{"success": {"username": new_key}}])
    result = await hass.config_entries.subentries.async_configure(result["flow_id"], {"host": HOST})
    assert result["type"] is FlowResultType.ABORT and result["reason"] == "reconfigure_successful"
    assert loaded.subentries[sub_id].data[HUE_KEY] == new_key


async def _reload_with_hue(hass: Any, entry: MockConfigEntry) -> None:
    _with_hue(hass, entry)
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()


async def _send(hass: Any, entry: MockConfigEntry, data: bytes) -> None:
    entry.runtime_data.effect_window = 0.05
    entry.runtime_data.handle_datagram(data, MINISERVER)
    await asyncio.sleep(0.1)
    await hass.async_block_till_done()


async def test_effect_over_own_key(hass: Any, loaded: MockConfigEntry, aioclient_mock: AiohttpClientMocker) -> None:
    await _reload_with_hue(hass, loaded)
    er.async_get(hass).async_get_or_create("light", "hue", L1, suggested_object_id="desk_hue")
    hass.states.async_set("light.desk", "off", EFFECT_LIGHT)
    # light.desk is no Hue entity: the effect name goes over light.turn_on
    turn_on = async_mock_service(hass, "light", "turn_on")
    await _send(hass, loaded, b"LB;desk#fx;30")
    assert any(c.data.get("effect") == "candle" for c in turn_on)
    assert not aioclient_mock.mock_calls

    # the same light as a Hue entity: one PUT with the own key
    hass.states.async_remove("light.desk")
    er.async_get(hass).async_update_entity("light.desk_hue", new_entity_id="light.desk")
    hass.states.async_set("light.desk", "off", EFFECT_LIGHT)
    aioclient_mock.get(f"{BASE}/light/{L1}", json=RESOURCE)
    aioclient_mock.put(f"{BASE}/light/{L1}", json={"data": [{"rid": L1}]})
    turn_on.clear()
    await _send(hass, loaded, b"LB;desk#fx;40\nLB;desk#tempo;20")
    puts = [c for c in aioclient_mock.mock_calls if c[0] == "put"]
    assert len(puts) == 1 and puts[0][2]["effects_v2"]["action"]["effect"] == "fire"
    assert puts[0][3]["hue-application-key"] == KEY
    assert turn_on == []


async def test_zone_and_room_lights(hass: Any, loaded: MockConfigEntry, aioclient_mock: AiohttpClientMocker) -> None:
    await _reload_with_hue(hass, loaded)
    client = loaded.runtime_data.hue_clients[0]
    aioclient_mock.get(f"{BASE}/light/{GROUP}", status=404)
    aioclient_mock.get(f"{BASE}/grouped_light/{GROUP}", json={"data": [{"id": GROUP, "owner": {"rid": ZONE, "rtype": "room"}}]})
    aioclient_mock.get(
        f"{BASE}/room/{ZONE}", json={"data": [{"children": [{"rid": L1, "rtype": "light"}, {"rid": DEV, "rtype": "device"}]}]}
    )
    aioclient_mock.get(f"{BASE}/device/{DEV}", json={"data": [{"services": [{"rid": L2, "rtype": "light"}]}]})
    assert await client.lights_of(GROUP) == [L1, L2]
    calls = len(aioclient_mock.mock_calls)
    assert await client.lights_of(GROUP) == [L1, L2]  # cached
    assert len(aioclient_mock.mock_calls) == calls


async def test_unknown_or_unreachable_falls_back(hass: Any, loaded: MockConfigEntry, aioclient_mock: AiohttpClientMocker) -> None:
    await _reload_with_hue(hass, loaded)
    hass.states.async_remove("light.desk")
    er.async_get(hass).async_get_or_create("light", "hue", L1, suggested_object_id="desk")
    hass.states.async_set("light.desk", "off", EFFECT_LIGHT)
    assert er.async_get(hass).async_get("light.desk") is not None
    turn_on = async_mock_service(hass, "light", "turn_on")
    aioclient_mock.get(f"{BASE}/light/{L1}", status=401)  # key deleted in the Hue app
    await _send(hass, loaded, b"LB;desk#fx;30")
    assert any(c.data.get("effect") == "candle" for c in turn_on)  # visible fallback, no silent failure
