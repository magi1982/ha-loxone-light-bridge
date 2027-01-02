"""Start, commands from Loxone (UDP and webhook), states back to Loxone, export action, diagnostics."""

from __future__ import annotations

from typing import Any
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import Context
from homeassistant.exceptions import ServiceValidationError, Unauthorized
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_mock_service

from custom_components.loxone_light_bridge import async_remove_entry
from custom_components.loxone_light_bridge.const import DOMAIN, SERVICE_EXPORT
from custom_components.loxone_light_bridge.diagnostics import async_get_config_entry_diagnostics

from .conftest import COLOR_LIGHT, MINISERVER, WEBHOOK_ID


async def test_setup_and_unload(hass: Any, loaded: MockConfigEntry, transport: MagicMock) -> None:
    assert loaded.state is ConfigEntryState.LOADED
    bridge = loaded.runtime_data
    assert set(bridge.mappings) == {"desk", "hall"}
    assert bridge.listen_host == "192.0.2.20"
    assert await hass.config_entries.async_unload(loaded.entry_id)
    assert loaded.state is ConfigEntryState.NOT_LOADED
    transport.close.assert_called()


async def test_port_busy_retries(hass: Any, entry: MockConfigEntry) -> None:
    with patch.object(hass.loop, "create_datagram_endpoint", AsyncMock(side_effect=OSError("busy"))):
        assert not await hass.config_entries.async_setup(entry.entry_id)
    assert entry.state is ConfigEntryState.SETUP_RETRY


async def test_udp_commands(hass: Any, loaded: MockConfigEntry) -> None:
    turn_on = async_mock_service(hass, "light", "turn_on")
    turn_off = async_mock_service(hass, "light", "turn_off")
    bridge = loaded.runtime_data
    bridge.handle_datagram(b"LB;desk;50000\nLB;hall;201002700\nLB;desk;0", MINISERVER)
    await hass.async_block_till_done()
    assert turn_on[0].data == {"entity_id": "light.desk", "transition": 0.4, "brightness_pct": 50, "rgb_color": [0, 255, 0]}
    assert turn_on[1].data == {"entity_id": "light.hall", "brightness_pct": 100, "color_temp_kelvin": 2700}
    assert turn_off[0].data == {"entity_id": "light.desk", "transition": 0.4}
    assert bridge.stats.applied == 3


async def test_udp_rejects(hass: Any, loaded: MockConfigEntry) -> None:
    turn_on = async_mock_service(hass, "light", "turn_on")
    bridge = loaded.runtime_data
    bridge.handle_datagram(b"LB;desk;50", "192.0.2.99")  # not the Miniserver
    bridge.handle_datagram(b"LB;unknown;50\nXX;desk;50\nLB;desk;abc\nLB;desk;150", MINISERVER)
    await hass.async_block_till_done()
    assert not turn_on
    assert dict(bridge.stats.rejected) == {"other_sender": 1, "unknown_name": 1, "other_prefix": 1, "bad_value": 2}


async def test_all_switches_every_light(hass: Any, loaded: MockConfigEntry) -> None:
    turn_off = async_mock_service(hass, "light", "turn_off")
    loaded.runtime_data.handle_datagram(b"LB;alles;0", MINISERVER)
    await hass.async_block_till_done()
    assert {call.data["entity_id"] for call in turn_off} == {"light.desk", "light.hall"}


async def test_missing_light_is_rejected(hass: Any, loaded: MockConfigEntry) -> None:
    hass.states.async_remove("light.desk")
    loaded.runtime_data.handle_datagram(b"LB;desk;50", MINISERVER)
    await hass.async_block_till_done()
    assert loaded.runtime_data.stats.rejected["missing_light"] == 1


def _request(remote: str, query: dict[str, str], method: str = "GET", body: bytes = b"") -> MagicMock:
    request = MagicMock()
    request.remote = remote
    request.method = method
    request.query = query
    request.content_length = len(body)
    request.content.read = AsyncMock(return_value=body)
    return request


async def test_webhook(hass: Any, loaded: MockConfigEntry) -> None:
    turn_on = async_mock_service(hass, "light", "turn_on")
    bridge = loaded.runtime_data
    response = await bridge._handle_webhook(hass, WEBHOOK_ID, _request(MINISERVER, {"n": "desk", "v": "30"}))
    assert response.status == 200
    response = await bridge._handle_webhook(hass, WEBHOOK_ID, _request(MINISERVER, {}, "POST", b"hall;50"))
    assert response.status == 200
    await hass.async_block_till_done()
    assert [c.data["entity_id"] for c in turn_on] == ["light.desk", "light.hall"]
    response = await bridge._handle_webhook(hass, WEBHOOK_ID, _request("192.0.2.99", {"n": "desk", "v": "30"}))
    assert response.status == 403
    response = await bridge._handle_webhook(hass, WEBHOOK_ID, _request(MINISERVER, {"n": "nope", "v": "30"}))
    assert response.status == 400
    response = await bridge._handle_webhook(hass, WEBHOOK_ID, _request(MINISERVER, {}, "POST", b"x" * 2000))
    assert response.status == 413


async def test_feedback_to_loxone(hass: Any, loaded: MockConfigEntry, transport: MagicMock) -> None:
    hass.states.async_set("light.desk", "on", {**COLOR_LIGHT, "brightness": 255, "color_mode": "color_temp", "color_temp_kelvin": 2700})
    await hass.async_block_till_done()
    transport.sendto.assert_called_with(b"LB;desk;201002700")
    hass.states.async_set("light.desk", "off", COLOR_LIGHT)
    await hass.async_block_till_done()
    transport.sendto.assert_called_with(b"LB;desk;0")
    count = transport.sendto.call_count
    hass.states.async_set("light.hall", "on", {"brightness": 255})  # feedback off for hall
    await hass.async_block_till_done()
    assert transport.sendto.call_count == count
    assert loaded.runtime_data.stats.feedback == 2


async def test_no_echo_of_own_commands(hass: Any, loaded: MockConfigEntry, transport: MagicMock) -> None:
    bridge = loaded.runtime_data
    own = Context()
    bridge._own.append(own.id)
    hass.states.async_set("light.desk", "on", {**COLOR_LIGHT, "brightness": 128, "color_mode": "brightness"}, context=own)
    await hass.async_block_till_done()
    transport.sendto.assert_not_called()


async def test_export_action(hass: Any, loaded: MockConfigEntry, tmp_path: Any) -> None:
    result = await hass.services.async_call(
        DOMAIN, SERVICE_EXPORT, {"config_entry_id": loaded.entry_id}, blocking=True, return_response=True
    )
    assert result["names"] == ["desk", "hall"]
    assert f"/api/webhook/{WEBHOOK_ID}?n=desk&amp;v=&lt;v&gt;" in result["virtual_out_http_xml"]
    assert "/dev/udp/192.0.2.20/7010" in result["virtual_out_udp_xml"]
    assert 'Port="7011"' in result["virtual_in_udp_xml"]
    with patch.object(hass.config, "path", return_value=str(tmp_path / "loxone_light_bridge")):
        saved = await hass.services.async_call(
            DOMAIN, SERVICE_EXPORT, {"config_entry_id": loaded.entry_id, "save_files": True}, blocking=True, return_response=True
        )
    assert (tmp_path / "loxone_light_bridge" / "virtual_in_udp.xml").is_file()
    assert saved["saved_to"].endswith("loxone_light_bridge")
    with pytest.raises(ServiceValidationError):
        await hass.services.async_call(DOMAIN, SERVICE_EXPORT, {"config_entry_id": "nope"}, blocking=True, return_response=True)


async def test_remove_deletes_the_saved_templates(hass: Any, loaded: MockConfigEntry, tmp_path: Any, caplog: Any) -> None:
    folder = tmp_path / "loxone_light_bridge"
    with patch.object(hass.config, "path", return_value=str(folder)):
        await hass.services.async_call(
            DOMAIN, SERVICE_EXPORT, {"config_entry_id": loaded.entry_id, "save_files": True}, blocking=True, return_response=True
        )
        (folder / "own.txt").write_text("x", encoding="utf-8")
        assert await hass.config_entries.async_remove(loaded.entry_id)
        await hass.async_block_till_done()
        assert [p.name for p in folder.iterdir()] == ["own.txt"]  # a file of the user stays
        (folder / "own.txt").unlink()
        await async_remove_entry(hass, loaded)
        assert not folder.exists()
        with patch("custom_components.loxone_light_bridge._delete_files", side_effect=PermissionError("x")):
            await async_remove_entry(hass, loaded)
    assert "Could not delete the saved templates" in caplog.text


async def test_export_action_admins_and_automations_only(hass: Any, loaded: MockConfigEntry, hass_read_only_user: Any) -> None:
    with pytest.raises(Unauthorized):
        await hass.services.async_call(
            DOMAIN,
            SERVICE_EXPORT,
            {"config_entry_id": loaded.entry_id},
            blocking=True,
            return_response=True,
            context=Context(user_id=hass_read_only_user.id),
        )
    # automations and scripts run without a user
    result = await hass.services.async_call(
        DOMAIN, SERVICE_EXPORT, {"config_entry_id": loaded.entry_id}, blocking=True, return_response=True, context=Context()
    )
    assert result["names"] == ["desk", "hall"]


async def test_diagnostics_redact_secrets(hass: Any, loaded: MockConfigEntry) -> None:
    loaded.runtime_data.handle_datagram(b"desk 50", MINISERVER)
    await hass.async_block_till_done()
    diag = await async_get_config_entry_diagnostics(hass, loaded)
    text = str(diag)
    assert WEBHOOK_ID not in text and MINISERVER not in text
    # no light names, entity IDs or Loxone lines
    assert "name" not in diag["bridge"]["mappings"][0] and "entity_id" not in diag["bridge"]["mappings"][0]
    assert "light." not in text
