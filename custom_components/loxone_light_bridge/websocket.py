"""Websocket API for the panel. Every command is for administrators only and checks its input."""

from __future__ import annotations

from types import MappingProxyType
from typing import Any

import voluptuous as vol
from homeassistant.components import websocket_api
from homeassistant.config_entries import ConfigEntry, ConfigEntryState, ConfigSubentry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import area_registry as ar
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er

from .bridge import Bridge
from .const import (
    CONF_MINISERVER,
    DOMAIN,
    OPT_FEEDBACK_INTERVAL,
    OPT_FEEDBACK_OWN,
    OPT_FEEDBACK_PORT,
    OPT_FEEDBACK_UDP,
    OPT_HTTP_ONLY_MINISERVER,
    OPT_RECEIVE_HTTP,
    OPT_RECEIVE_PORT,
    OPT_RECEIVE_UDP,
    SUBENTRY_LIGHT,
    VERSION,
)
from .logic import codec, effects, importer, mapping, naming, protocol

MAX_BULK = 200
_ENTRY = vol.All(str, vol.Length(min=1, max=64))
_NAME = vol.All(str, vol.Length(min=1, max=40))
_ENTITY = vol.All(str, vol.Length(min=7, max=255))


@callback
def async_register(hass: HomeAssistant) -> None:
    for command in (
        ws_state,
        ws_suggestions,
        ws_save,
        ws_add_many,
        ws_delete,
        ws_test,
        ws_send_state,
        ws_import,
        ws_templates,
    ):
        websocket_api.async_register_command(hass, command)


def _bridge(hass: HomeAssistant, entry_id: str) -> tuple[ConfigEntry, Bridge] | None:
    entry = hass.config_entries.async_get_entry(entry_id)
    if entry is None or entry.domain != DOMAIN or entry.state is not ConfigEntryState.LOADED:
        return None
    return entry, entry.runtime_data


def _not_found(connection: websocket_api.ActiveConnection, msg_id: int) -> None:
    connection.send_error(msg_id, "not_found", "Loxone Light Bridge not found or not loaded")


def _light_subentries(entry: ConfigEntry) -> dict[str, ConfigSubentry]:
    return {sid: sub for sid, sub in entry.subentries.items() if sub.subentry_type == SUBENTRY_LIGHT}


def _bridge_info(entry: ConfigEntry, bridge: Bridge) -> dict[str, Any]:
    opts = bridge.opts
    names = {str(sub.data.get(mapping.NAME, "")): sid for sid, sub in _light_subentries(entry).items()}
    return {
        "entry_id": entry.entry_id,
        "title": entry.title,
        "miniserver": entry.data[CONF_MINISERVER],
        "prefix": bridge.prefix,
        "transport": {
            "receive_udp": bool(opts[OPT_RECEIVE_UDP]),
            "receive_port": int(opts[OPT_RECEIVE_PORT]),
            "listen_host": bridge.listen_host,
            "receive_http": bool(opts[OPT_RECEIVE_HTTP]),
            "http_only_miniserver": bool(opts[OPT_HTTP_ONLY_MINISERVER]),
            "feedback_udp": bool(opts[OPT_FEEDBACK_UDP]),
            "feedback_port": int(opts[OPT_FEEDBACK_PORT]),
            "feedback_interval": float(opts[OPT_FEEDBACK_INTERVAL]),
            "feedback_own": bool(opts[OPT_FEEDBACK_OWN]),
        },
        "stats": {
            "received": bridge.stats.received,
            "applied": bridge.stats.applied,
            "feedback": bridge.stats.feedback,
            "rejected": dict(bridge.stats.rejected),
            "last_command": bridge.stats.last_command,
        },
        "effect_table": effects.table_rows(bridge.effect_table),
        "lights": [
            {
                "subentry_id": names.get(m.name, ""),
                "name": m.name,
                "entity_id": m.entity_id,
                "kind": m.kind,
                "transition": m.transition,
                "feedback": m.feedback,
                "last_value": bridge.last_value.get(m.name),
                **bridge.effect_info(m),
            }
            for m in sorted(bridge.mappings.values(), key=lambda x: x.name)
        ],
        "log": list(bridge.stats.last)[::-1],
    }


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/state"})
@websocket_api.require_admin
@callback
def ws_state(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Every loaded bridge with transport, statistics, lights and log."""
    bridges = [
        _bridge_info(entry, entry.runtime_data)
        for entry in hass.config_entries.async_entries(DOMAIN)
        if entry.state is ConfigEntryState.LOADED
    ]
    connection.send_result(msg["id"], {"version": VERSION, "bridges": bridges})


def _ha_lights(hass: HomeAssistant) -> list[naming.Light]:
    ent_reg = er.async_get(hass)
    dev_reg = dr.async_get(hass)
    area_reg = ar.async_get(hass)
    out = []
    for state in hass.states.async_all("light"):
        area_id = None
        reg = ent_reg.async_get(state.entity_id)
        if reg is not None:
            area_id = reg.area_id
            if area_id is None and reg.device_id and (device := dev_reg.async_get(reg.device_id)):
                area_id = device.area_id
        area = area_reg.async_get_area(area_id) if area_id else None
        out.append(naming.Light(state.entity_id, str(state.attributes.get("friendly_name") or state.entity_id), area.name if area else ""))
    return out


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/suggestions", vol.Required("entry_id"): _ENTRY})
@websocket_api.require_admin
@callback
def ws_suggestions(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Lights without a mapping, with a suggested Loxone name, sorted by area."""
    found = _bridge(hass, msg["entry_id"])
    if found is None:
        _not_found(connection, msg["id"])
        return
    _entry, bridge = found
    items = naming.suggest(_ha_lights(hass), [m.entity_id for m in bridge.mappings.values()], list(bridge.mappings))
    connection.send_result(
        msg["id"], {"items": [{"entity_id": s.entity_id, "name": s.name, "label": s.label, "area": s.area} for s in items]}
    )


def _save(hass: HomeAssistant, entry: ConfigEntry, data: dict[str, Any], subentry_id: str | None) -> dict[str, str]:
    """Add or change one light. Returns the errors (empty: saved)."""
    subs = _light_subentries(entry)
    if subentry_id is not None and subentry_id not in subs:
        return {"base": "not_found"}
    taken = [str(sub.data.get(mapping.NAME, "")) for sid, sub in subs.items() if sid != subentry_id]
    clean, errors = mapping.check(data, taken)
    if errors:
        return errors
    if subentry_id is None:
        hass.config_entries.async_add_subentry(
            entry,
            ConfigSubentry(
                data=MappingProxyType(clean), subentry_type=SUBENTRY_LIGHT, title=clean[mapping.NAME], unique_id=clean[mapping.NAME]
            ),
        )
    else:
        hass.config_entries.async_update_subentry(
            entry, subs[subentry_id], data=clean, title=clean[mapping.NAME], unique_id=clean[mapping.NAME]
        )
    return {}


_LIGHT_SCHEMA: dict[Any, Any] = {
    vol.Required("name"): _NAME,
    vol.Required("entity_id"): _ENTITY,
    vol.Optional("kind", default=codec.KIND_AUTO): vol.In(codec.KINDS),
    vol.Optional("transition", default=mapping.DEFAULT_TRANSITION): vol.All(
        vol.Coerce(float), vol.Range(min=0, max=mapping.MAX_TRANSITION)
    ),
    vol.Optional("feedback", default=True): bool,
}


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/light/save",
        vol.Required("entry_id"): _ENTRY,
        vol.Optional("subentry_id"): vol.All(str, vol.Length(max=64)),
        **_LIGHT_SCHEMA,
    }
)
@websocket_api.require_admin
@callback
def ws_save(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    found = _bridge(hass, msg["entry_id"])
    if found is None:
        _not_found(connection, msg["id"])
        return
    entry, _bridge_ = found
    data = {k: msg[k] for k in ("name", "entity_id", "kind", "transition", "feedback")}
    errors = _save(hass, entry, data, msg.get("subentry_id"))
    connection.send_result(msg["id"], {"ok": not errors, "errors": errors})


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/light/add_many",
        vol.Required("entry_id"): _ENTRY,
        vol.Required("items"): vol.All([{vol.Required("name"): _NAME, vol.Required("entity_id"): _ENTITY}], vol.Length(max=MAX_BULK)),
    }
)
@websocket_api.require_admin
@callback
def ws_add_many(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Add many lights at once (suggestions, import). Lights with errors are skipped and returned."""
    found = _bridge(hass, msg["entry_id"])
    if found is None:
        _not_found(connection, msg["id"])
        return
    entry, _bridge_ = found
    added: list[Any] = []
    failed: list[Any] = []
    for item in msg["items"]:
        errors = _save(hass, entry, {**item, "kind": codec.KIND_AUTO, "transition": mapping.DEFAULT_TRANSITION, "feedback": True}, None)
        (failed if errors else added).append({**item, "errors": errors} if errors else item)
    connection.send_result(msg["id"], {"added": added, "failed": failed})


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/light/delete",
        vol.Required("entry_id"): _ENTRY,
        vol.Required("subentry_id"): vol.All(str, vol.Length(max=64)),
    }
)
@websocket_api.require_admin
@callback
def ws_delete(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    found = _bridge(hass, msg["entry_id"])
    if found is None or msg["subentry_id"] not in _light_subentries(found[0]):
        _not_found(connection, msg["id"])
        return
    hass.config_entries.async_remove_subentry(found[0], msg["subentry_id"])
    connection.send_result(msg["id"], {"ok": True})


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/test",
        vol.Required("entry_id"): _ENTRY,
        vol.Required("name"): _NAME,
        vol.Required("value"): vol.All(str, vol.Length(min=1, max=16)),
    }
)
@websocket_api.require_admin
@callback
def ws_test(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Switch a light as if Loxone had sent the value."""
    found = _bridge(hass, msg["entry_id"])
    if found is None:
        _not_found(connection, msg["id"])
        return
    name = protocol.check_message_name(msg["name"])
    ok = name is not None and found[1].test_command(name, msg["value"])
    connection.send_result(msg["id"], {"ok": bool(ok)})


@websocket_api.websocket_command(
    {vol.Required("type"): f"{DOMAIN}/send_state", vol.Required("entry_id"): _ENTRY, vol.Required("name"): _NAME}
)
@websocket_api.require_admin
@callback
def ws_send_state(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Send the current state of one light to Loxone now."""
    found = _bridge(hass, msg["entry_id"])
    if found is None:
        _not_found(connection, msg["id"])
        return
    name = protocol.check_name(msg["name"]) or ""
    value = found[1].send_state_now(name)
    connection.send_result(msg["id"], {"ok": value is not None, "value": value})


def _hue_lights(hass: HomeAssistant) -> list[importer.HueLight]:
    out = []
    for reg in er.async_get(hass).entities.values():
        if reg.domain == "light" and reg.platform == "hue":
            state = hass.states.get(reg.entity_id)
            name = str(state.attributes.get("friendly_name")) if state else (reg.name or reg.original_name or reg.entity_id)
            out.append(importer.HueLight(reg.entity_id, name, str(reg.unique_id)))
    return out


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/import",
        vol.Required("entry_id"): _ENTRY,
        vol.Required("text"): vol.All(str, vol.Length(max=importer.MAX_TEXT)),
    }
)
@websocket_api.require_admin
@callback
def ws_import(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Read a loxHueBridge config.json and match its lights to Home Assistant lights (nothing is saved here)."""
    found = _bridge(hass, msg["entry_id"])
    if found is None:
        _not_found(connection, msg["id"])
        return
    try:
        items = importer.parse(msg["text"], _hue_lights(hass), list(found[1].mappings))
    except importer.ImportFileError as err:
        connection.send_result(msg["id"], {"ok": False, "error": str(err), "items": []})
        return
    connection.send_result(
        msg["id"],
        {
            "ok": True,
            "items": [
                {"name": c.name, "hue_ref": c.hue_ref, "entity_id": c.entity_id, "match": c.match, "exists": c.exists} for c in items
            ],
        },
    )


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/templates", vol.Required("entry_id"): _ENTRY})
@websocket_api.require_admin
@websocket_api.async_response
async def ws_templates(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """The Loxone Config templates (they contain the webhook id: administrators only)."""
    from . import async_build_templates  # noqa: PLC0415 – avoid a circular import

    found = _bridge(hass, msg["entry_id"])
    if found is None:
        _not_found(connection, msg["id"])
        return
    result = await async_build_templates(hass, found[0])
    connection.send_result(msg["id"], result)
