"""Websocket API of the panel: state, lights (add, change, delete, many), tests, import, templates, admin only."""

from __future__ import annotations

import json
from typing import Any
from unittest.mock import AsyncMock, MagicMock, patch

from homeassistant.helpers import area_registry as ar
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_mock_service

from custom_components.loxone_light_bridge import hue_client
from custom_components.loxone_light_bridge import panel as panel_module

from .conftest import COLOR_LIGHT, MINISERVER, WEBHOOK_ID

REAL_REGISTER = panel_module.async_register  # saved before the autouse fixture replaces it
REAL_UNREGISTER = panel_module.async_unregister


async def _ws(client: Any, **msg: Any) -> Any:
    await client.send_json_auto_id(msg)
    return await client.receive_json()


async def test_state(hass: Any, loaded: MockConfigEntry, hass_ws_client: Any) -> None:
    client = await hass_ws_client(hass)
    res = await _ws(client, type="loxone_light_bridge/state")
    assert res["success"]
    bridge = res["result"]["bridges"][0]
    assert bridge["miniserver"] == MINISERVER
    assert [light["name"] for light in bridge["lights"]] == ["desk", "hall"]
    assert all(light["subentry_id"] for light in bridge["lights"])
    assert bridge["transport"]["receive_port"] == 7010


async def test_state_shows_effects(hass: Any, loaded: MockConfigEntry, hass_ws_client: Any) -> None:
    hass.states.async_set("light.desk", "on", {**COLOR_LIGHT, "effect_list": ["off", "candle", "fire", "None"]})
    hass.states.async_remove("light.hall")
    er.async_get(hass).async_get_or_create("light", "hue", "hall-id", suggested_object_id="hall")  # a Hue light without list
    hass.states.async_set("light.hall", "off", {})
    client = await hass_ws_client(hass)
    bridge = (await _ws(client, type="loxone_light_bridge/state"))["result"]["bridges"][0]
    assert bridge["effect_table"][0] == {"value": 10, "effect": "sparkle"} and len(bridge["effect_table"]) == 10
    desk, hall = bridge["lights"]
    assert desk["effects"] == ["candle", "fire"] and desk["has_effects"] and desk["effect"] is None and desk["tempo"] is None
    assert hall["effects"] == [] and hall["has_effects"]
    # Loxone sends effect 30 (candle) and speed 40: the panel shows the running effect
    bridge_obj = loaded.runtime_data
    with patch.object(hue_client, "async_targets", AsyncMock(return_value=None)):
        bridge_obj.test_command("desk#fx", "30")
        bridge_obj.test_command("desk#tempo", "40")
        await hass.async_block_till_done()
    desk = (await _ws(client, type="loxone_light_bridge/state"))["result"]["bridges"][0]["lights"][0]
    assert desk["effect"] == "candle" and desk["tempo"] == 40
    res = await _ws(client, type="loxone_light_bridge/templates", entry_id=loaded.entry_id)
    assert "LB;desk#fx;&lt;v&gt;" in res["result"]["virtual_out_udp_xml"] and "hall#tempo" in res["result"]["virtual_out_udp_xml"]
    assert "n=desk%23fx&amp;v=" in res["result"]["virtual_out_http_xml"]
    assert "#" not in res["result"]["virtual_in_udp_xml"]


async def test_save_change_delete(hass: Any, loaded: MockConfigEntry, hass_ws_client: Any) -> None:
    hass.states.async_set("light.porch", "off", {})
    client = await hass_ws_client(hass)
    base = {"type": "loxone_light_bridge/light/save", "entry_id": loaded.entry_id}
    res = await _ws(client, **base, name="desk", entity_id="light.porch")
    assert res["result"] == {"ok": False, "errors": {"name": "name_taken"}}
    res = await _ws(client, **base, name="alles", entity_id="light.porch")
    assert res["result"]["errors"] == {"name": "reserved_name"}
    res = await _ws(client, **base, name="porch", entity_id="sensor.x")
    assert res["result"]["errors"] == {"entity_id": "bad_entity"}
    res = await _ws(client, **base, name="Porch", entity_id="light.porch", kind="dimmer", transition=2)
    assert res["result"]["ok"]
    sub = next(s for s in loaded.subentries.values() if s.title == "porch")
    assert sub.data["kind"] == "dimmer" and sub.data["transition"] == 2.0
    res = await _ws(client, **base, subentry_id=sub.subentry_id, name="porch_light", entity_id="light.porch")
    assert res["result"]["ok"]
    assert loaded.subentries[sub.subentry_id].title == "porch_light"
    res = await _ws(client, **base, subentry_id="nope", name="x", entity_id="light.porch")
    assert res["result"]["errors"] == {"base": "not_found"}
    res = await _ws(client, type="loxone_light_bridge/light/delete", entry_id=loaded.entry_id, subentry_id=sub.subentry_id)
    assert res["result"]["ok"]
    assert sub.subentry_id not in loaded.subentries
    res = await _ws(client, type="loxone_light_bridge/light/delete", entry_id=loaded.entry_id, subentry_id="nope")
    assert not res["success"]


async def test_add_many(hass: Any, loaded: MockConfigEntry, hass_ws_client: Any) -> None:
    client = await hass_ws_client(hass)
    items = [{"name": "a1", "entity_id": "light.a1"}, {"name": "desk", "entity_id": "light.a2"}, {"name": "a3", "entity_id": "light.a3"}]
    res = await _ws(client, type="loxone_light_bridge/light/add_many", entry_id=loaded.entry_id, items=items)
    assert [i["name"] for i in res["result"]["added"]] == ["a1", "a3"]
    assert res["result"]["failed"][0]["errors"] == {"name": "name_taken"}


async def test_suggestions(hass: Any, loaded: MockConfigEntry, hass_ws_client: Any) -> None:
    area = ar.async_get(hass).async_create("Kitchen")
    er.async_get(hass).async_get_or_create("light", "demo", "island", suggested_object_id="kitchen_island")
    er.async_get(hass).async_update_entity("light.kitchen_island", area_id=area.id)
    hass.states.async_set("light.kitchen_island", "off", {"friendly_name": "Kitchen Island"})
    client = await hass_ws_client(hass)
    res = await _ws(client, type="loxone_light_bridge/suggestions", entry_id=loaded.entry_id)
    assert {"entity_id": "light.kitchen_island", "name": "kitchen_island", "label": "Kitchen Island", "area": "Kitchen"} in res["result"][
        "items"
    ]
    assert all(i["entity_id"] not in ("light.desk", "light.hall") for i in res["result"]["items"])


async def test_test_and_send_state(hass: Any, loaded: MockConfigEntry, hass_ws_client: Any, transport: MagicMock) -> None:
    turn_on = async_mock_service(hass, "light", "turn_on")
    client = await hass_ws_client(hass)
    res = await _ws(client, type="loxone_light_bridge/test", entry_id=loaded.entry_id, name="desk", value="100")
    assert res["result"]["ok"]
    await hass.async_block_till_done()
    assert turn_on[0].data["entity_id"] == "light.desk"
    assert loaded.runtime_data.last_value["desk"] == "100"
    res = await _ws(client, type="loxone_light_bridge/test", entry_id=loaded.entry_id, name="desk#fx", value="30")
    assert res["result"]["ok"]
    assert loaded.runtime_data.channels["desk"].effect_value == 30
    res = await _ws(client, type="loxone_light_bridge/test", entry_id=loaded.entry_id, name="desk#color", value="30")
    assert res["result"]["ok"] is False
    hass.states.async_set("light.desk", "on", {**COLOR_LIGHT, "brightness": 255, "color_mode": "brightness"})
    await hass.async_block_till_done()
    transport.sendto.reset_mock()
    res = await _ws(client, type="loxone_light_bridge/send_state", entry_id=loaded.entry_id, name="desk")
    assert res["result"] == {"ok": True, "value": 100}
    transport.sendto.assert_called_with(b"LB;desk;100")
    res = await _ws(client, type="loxone_light_bridge/send_state", entry_id=loaded.entry_id, name="unknown")
    assert res["result"]["ok"] is False


async def test_import(hass: Any, loaded: MockConfigEntry, hass_ws_client: Any) -> None:
    er.async_get(hass).async_get_or_create("light", "hue", "1f2e3d4c-0000-4000-8000-000000000009", suggested_object_id="lounge_lamp")
    hass.states.async_set("light.lounge_lamp", "off", {"friendly_name": "Lounge Lamp"})
    client = await hass_ws_client(hass)
    text = json.dumps(
        {"mappings": [{"loxoneName": "lounge", "hueId": "1f2e3d4c-0000-4000-8000-000000000009"}, {"loxoneName": "desk", "hueId": "x"}]}
    )
    res = await _ws(client, type="loxone_light_bridge/import", entry_id=loaded.entry_id, text=text)
    assert res["result"]["ok"]
    assert res["result"]["items"][0] == {
        "name": "lounge",
        "hue_ref": "1f2e3d4c-0000-4000-8000-000000000009",
        "entity_id": "light.lounge_lamp",
        "match": "id",
        "exists": False,
    }
    assert res["result"]["items"][1]["exists"] is True
    res = await _ws(client, type="loxone_light_bridge/import", entry_id=loaded.entry_id, text="nope")
    assert res["result"] == {"ok": False, "error": "not_json", "items": []}


async def test_templates_and_unknown_entry(hass: Any, loaded: MockConfigEntry, hass_ws_client: Any) -> None:
    client = await hass_ws_client(hass)
    res = await _ws(client, type="loxone_light_bridge/templates", entry_id=loaded.entry_id)
    assert res["result"]["webhook_path"] == f"/api/webhook/{WEBHOOK_ID}"
    assert "VirtualInUdp" in res["result"]["virtual_in_udp_xml"]
    for kind, extra in (
        ("suggestions", {}),
        ("light/save", {"name": "x", "entity_id": "light.x"}),
        ("light/add_many", {"items": []}),
        ("test", {"name": "x", "value": "1"}),
        ("send_state", {"name": "x"}),
        ("import", {"text": "{}"}),
        ("templates", {}),
    ):
        res = await _ws(client, type=f"loxone_light_bridge/{kind}", entry_id="nope", **extra)
        assert not res["success"] and res["error"]["code"] == "not_found", kind


async def test_admin_only(hass: Any, loaded: MockConfigEntry, hass_ws_client: Any, hass_read_only_access_token: str) -> None:
    client = await hass_ws_client(hass, hass_read_only_access_token)
    res = await _ws(client, type="loxone_light_bridge/state")
    assert not res["success"] and res["error"]["code"] == "unauthorized"


async def test_panel_registered(hass: Any, loaded: MockConfigEntry, no_panel: Any) -> None:
    no_panel.assert_awaited()


async def test_panel_module(hass: Any) -> None:
    """The real register/unregister functions: static path once, panel once, removed at the end."""
    import sys
    from unittest.mock import AsyncMock, patch

    hass.http = MagicMock(async_register_static_paths=AsyncMock())
    reg = AsyncMock()
    remove = MagicMock()
    fake_custom = MagicMock(async_register_panel=reg)
    fake_frontend = MagicMock(async_remove_panel=remove)
    with (
        patch.dict(sys.modules, {"homeassistant.components.panel_custom": fake_custom, "homeassistant.components.frontend": fake_frontend}),
        patch("homeassistant.components.panel_custom", fake_custom, create=True),
        patch("homeassistant.components.frontend", fake_frontend, create=True),
    ):
        await REAL_REGISTER(hass)
        await REAL_REGISTER(hass)
        assert hass.http.async_register_static_paths.await_count == 1
        assert reg.await_count == 1
        assert reg.await_args.kwargs["require_admin"] is True
        REAL_UNREGISTER(hass)
        REAL_UNREGISTER(hass)
        remove.assert_called_once()
