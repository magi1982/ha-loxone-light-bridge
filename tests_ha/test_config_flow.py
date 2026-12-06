"""Setup, reconfigure, options and the light dialog (add / change)."""

from __future__ import annotations

from typing import Any
from unittest.mock import AsyncMock, MagicMock

from homeassistant import config_entries
from homeassistant.data_entry_flow import FlowResultType
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.loxone_light_bridge.const import DOMAIN

from .conftest import MINISERVER

USER = {
    "miniserver": MINISERVER,
    "prefix": "LB",
    "receive_udp": True,
    "receive_port": 7010,
    "listen_address": "auto",
    "receive_http": False,
    "feedback_udp": True,
    "feedback_port": 7011,
}


async def test_user_flow_creates_entry(hass: Any) -> None:
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})
    assert result["type"] is FlowResultType.FORM
    result = await hass.config_entries.flow.async_configure(result["flow_id"], USER)
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["data"]["miniserver"] == MINISERVER
    assert len(result["data"]["webhook_id"]) == 32
    assert result["options"]["receive_port"] == 7010


async def test_user_flow_errors(hass: Any, port_free: MagicMock) -> None:
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})
    bad = {**USER, "miniserver": "127.0.0.1", "prefix": "L;B", "feedback_port": 7777}
    result = await hass.config_entries.flow.async_configure(result["flow_id"], bad)
    assert result["errors"] == {
        "miniserver": "bad_miniserver",
        "prefix": "bad_prefix",
        "feedback_port": "reserved_port",
    }
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {**USER, "receive_udp": False, "receive_http": False})
    assert result["errors"] == {"base": "no_receiver"}
    port_free.return_value = False
    result = await hass.config_entries.flow.async_configure(result["flow_id"], USER)
    assert result["errors"] == {"receive_port": "port_in_use"}


async def test_same_miniserver_aborts(hass: Any, entry: MockConfigEntry) -> None:
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})
    result = await hass.config_entries.flow.async_configure(result["flow_id"], USER)
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "already_configured"


async def test_reconfigure(hass: Any, loaded: MockConfigEntry) -> None:
    result = await loaded.start_reconfigure_flow(hass)
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {"miniserver": "nope", "prefix": "LB"})
    assert result["errors"] == {"miniserver": "bad_miniserver"}
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {"miniserver": "192.0.2.11", "prefix": "LX"})
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "reconfigure_successful"
    assert loaded.data["miniserver"] == "192.0.2.11" and loaded.data["prefix"] == "LX"


async def test_options(hass: Any, loaded: MockConfigEntry, udp: AsyncMock) -> None:
    result = await hass.config_entries.options.async_init(loaded.entry_id)
    assert result["type"] is FlowResultType.FORM
    options = {
        "receive_udp": True,
        "receive_port": 7010,
        "listen_address": "auto",
        "receive_http": True,
        "feedback_udp": True,
        "feedback_port": 7011,
        "http_only_miniserver": False,
        "feedback_interval": 0.5,
        "feedback_own": True,
    }
    result = await hass.config_entries.options.async_configure(result["flow_id"], {**options, "receive_http": False, "receive_udp": False})
    assert result["errors"] == {"base": "no_receiver"}
    result = await hass.config_entries.options.async_configure(result["flow_id"], options)
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert loaded.options["feedback_interval"] == 0.5 and loaded.options["http_only_miniserver"] is False


async def test_add_and_change_light(hass: Any, loaded: MockConfigEntry, udp: AsyncMock) -> None:
    hass.states.async_set("light.lounge", "off", {})
    result = await hass.config_entries.subentries.async_init((loaded.entry_id, "light"), context={"source": config_entries.SOURCE_USER})
    assert result["type"] is FlowResultType.FORM
    light = {"name": "desk", "entity_id": "light.lounge", "kind": "auto", "transition": 0.4, "feedback": True}
    result = await hass.config_entries.subentries.async_configure(result["flow_id"], light)
    assert result["errors"] == {"name": "name_taken"}
    result = await hass.config_entries.subentries.async_configure(result["flow_id"], {**light, "name": "alle"})
    assert result["errors"] == {"name": "reserved_name"}
    result = await hass.config_entries.subentries.async_configure(result["flow_id"], {**light, "name": "bad name"})
    assert result["errors"] == {"name": "bad_name"}
    result = await hass.config_entries.subentries.async_configure(result["flow_id"], {**light, "name": "Lounge_Lamp"})
    assert result["type"] is FlowResultType.CREATE_ENTRY
    await hass.async_block_till_done()
    sub = next(s for s in loaded.subentries.values() if s.title == "lounge_lamp")
    assert sub.data["entity_id"] == "light.lounge"

    result = await hass.config_entries.subentries.async_init(
        (loaded.entry_id, "light"), context={"source": config_entries.SOURCE_RECONFIGURE, "subentry_id": sub.subentry_id}
    )
    result = await hass.config_entries.subentries.async_configure(result["flow_id"], {**light, "name": "lounge_lamp", "kind": "color"})
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "reconfigure_successful"
    assert loaded.subentries[sub.subentry_id].data["kind"] == "color"


async def test_more_option_errors(hass: Any, port_free: MagicMock) -> None:
    """A listen address that does not exist, a reserved receive port, and no address for the listen choice."""
    from unittest.mock import patch

    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {**USER, "receive_port": 7777})
    assert result["errors"] == {"receive_port": "reserved_port"}
    with patch("custom_components.loxone_light_bridge.config_flow.net.check_listen", return_value=None):
        result = await hass.config_entries.flow.async_configure(result["flow_id"], USER)
    assert result["errors"] == {"listen_address": "bad_listen"}
    with patch("custom_components.loxone_light_bridge.config_flow.async_resolve", AsyncMock(return_value=None)):
        result = await hass.config_entries.flow.async_configure(result["flow_id"], USER)
    assert result["errors"] == {"listen_address": "no_address"}


async def test_reconfigure_bad_prefix(hass: Any, loaded: MockConfigEntry) -> None:
    result = await loaded.start_reconfigure_flow(hass)
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {"miniserver": "192.0.2.11", "prefix": "L;X"})
    assert result["errors"] == {"prefix": "bad_prefix"}


def test_port_free_binds_and_closes() -> None:
    """Sockets are blocked in these tests: check the logic with a stand-in socket."""
    from unittest.mock import patch

    from custom_components.loxone_light_bridge import config_flow

    sock = MagicMock()
    with patch.object(config_flow.socket, "socket", return_value=sock):
        assert config_flow._port_free("192.0.2.5", 7010) is True
        sock.bind.side_effect = OSError("in use")
        assert config_flow._port_free("192.0.2.5", 7010) is False
    assert sock.close.call_count == 2
