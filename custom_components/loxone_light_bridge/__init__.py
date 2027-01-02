"""Loxone Light Bridge: switch any Home Assistant light from Loxone and send its state back."""

from __future__ import annotations

import logging
from datetime import timedelta
from pathlib import Path
from typing import Any

import voluptuous as vol
from homeassistant.components import network
from homeassistant.config_entries import ConfigEntry, ConfigEntryState
from homeassistant.core import CALLBACK_TYPE, HomeAssistant, ServiceCall, ServiceResponse, SupportsResponse, callback
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.event import async_call_later, async_track_time_interval
from homeassistant.helpers.network import NoURLAvailableError, get_url
from homeassistant.helpers.service import async_register_admin_service
from homeassistant.helpers.typing import ConfigType

from . import panel, websocket
from .bridge import Bridge
from .const import (
    CONF_MINISERVER,
    DOMAIN,
    EXPORT_DIR,
    OPT_FEEDBACK_PORT,
    OPT_RECEIVE_PORT,
    PLATFORMS,
    SERVICE_EXPORT,
    STATS_INTERVAL,
)
from .logic import templates

type LoxoneLightBridgeConfigEntry = ConfigEntry[Bridge]

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

ATTR_ENTRY = "config_entry_id"
ATTR_SAVE = "save_files"
EXPORT_FILES = ("virtual_out_http", "virtual_out_udp", "virtual_in_udp")
LOG = logging.getLogger(__name__)

EXPORT_SCHEMA = vol.Schema({vol.Required(ATTR_ENTRY): cv.string, vol.Optional(ATTR_SAVE, default=False): cv.boolean})


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Register the action that creates the Loxone Config templates."""

    async def _export(call: ServiceCall) -> ServiceResponse:
        entry = hass.config_entries.async_get_entry(call.data[ATTR_ENTRY])
        if entry is None or entry.domain != DOMAIN or entry.state is not ConfigEntryState.LOADED:
            raise ServiceValidationError(translation_domain=DOMAIN, translation_key="entry_not_loaded")
        result = await async_build_templates(hass, entry)
        if call.data[ATTR_SAVE]:
            folder = Path(hass.config.path(EXPORT_DIR))
            await hass.async_add_executor_job(_write_files, folder, result)
            result = {**result, "saved_to": str(folder)}
        return result

    # admins only; automations and scripts (no user) are allowed
    async_register_admin_service(hass, DOMAIN, SERVICE_EXPORT, _export, schema=EXPORT_SCHEMA, supports_response=SupportsResponse.ONLY)
    websocket.async_register(hass)
    return True


def _write_files(folder: Path, result: dict[str, Any]) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    for key, text in result.items():
        if key.endswith("_xml") and isinstance(text, str):
            (folder / f"{key.removesuffix('_xml')}.xml").write_text(text, encoding="utf-8")


def _delete_files(folder: Path) -> None:
    """Delete only our own three files; the folder goes only when it is empty."""
    for key in EXPORT_FILES:
        (folder / f"{key}.xml").unlink(missing_ok=True)
    if folder.is_dir() and not any(folder.iterdir()):
        folder.rmdir()


async def async_remove_entry(hass: HomeAssistant, entry: LoxoneLightBridgeConfigEntry) -> None:
    """The saved templates hold the names of the lights and the webhook id: delete them with the last bridge."""
    if any(e.entry_id != entry.entry_id for e in hass.config_entries.async_entries(DOMAIN)):
        return
    try:
        await hass.async_add_executor_job(_delete_files, Path(hass.config.path(EXPORT_DIR)))
    except OSError as err:
        LOG.warning("Could not delete the saved templates in %s: %s", EXPORT_DIR, type(err).__name__)


async def async_build_templates(hass: HomeAssistant, entry: LoxoneLightBridgeConfigEntry) -> dict[str, Any]:
    """The three templates for Loxone Config: HTTP output, UDP output, UDP input."""
    bridge = entry.runtime_data
    names = list(bridge.mappings)
    fx_names = [m.name for m in bridge.mappings.values() if bridge.effect_info(m)["has_effects"]]
    host = bridge.listen_host or await network.async_get_source_ip(hass)
    try:
        base_url = get_url(hass, allow_external=False, allow_cloud=False, prefer_external=False)
    except NoURLAvailableError as err:
        if not host:
            raise HomeAssistantError(translation_domain=DOMAIN, translation_key="no_url") from err
        base_url = f"http://{host}:8123"
    title = f"Light Bridge {entry.title}"[:40]
    return {
        "names": names,
        "base_url": base_url,
        "webhook_path": f"/api/webhook/{bridge.webhook_id}",
        "virtual_out_http_xml": templates.virtual_out_http(title, base_url, bridge.webhook_id, names, fx_names),
        "virtual_out_udp_xml": templates.virtual_out_udp(
            title, str(host), int(bridge.opts[OPT_RECEIVE_PORT]), bridge.prefix, names, fx_names
        ),
        "virtual_in_udp_xml": templates.virtual_in_udp(
            title, int(bridge.opts[OPT_FEEDBACK_PORT]), bridge.prefix, names, str(entry.data[CONF_MINISERVER])
        ),
    }


async def async_setup_entry(hass: HomeAssistant, entry: LoxoneLightBridgeConfigEntry) -> bool:
    bridge = Bridge(hass, entry)
    await bridge.async_start()  # raises ConfigEntryNotReady when the port is taken
    entry.runtime_data = bridge
    try:
        await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    except Exception:
        await bridge.async_stop()
        raise
    entry.async_on_unload(async_track_time_interval(hass, bridge.publish_stats, timedelta(seconds=STATS_INTERVAL)))
    entry.async_on_unload(entry.add_update_listener(_reload))
    await panel.async_register(hass)
    return True


_PENDING: dict[str, CALLBACK_TYPE] = {}
RELOAD_DELAY = 1.0  # seconds: many lights added at once (suggestions, import) cause one restart only


async def _reload(hass: HomeAssistant, entry: LoxoneLightBridgeConfigEntry) -> None:
    """Options or lights changed: start again with the new values (debounced)."""
    if cancel := _PENDING.pop(entry.entry_id, None):
        cancel()

    @callback
    def _go(_now: Any) -> None:
        _PENDING.pop(entry.entry_id, None)
        hass.config_entries.async_schedule_reload(entry.entry_id)

    _PENDING[entry.entry_id] = async_call_later(hass, RELOAD_DELAY, _go)


async def async_unload_entry(hass: HomeAssistant, entry: LoxoneLightBridgeConfigEntry) -> bool:
    ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if ok:
        await entry.runtime_data.async_stop()
        others = [e for e in hass.config_entries.async_loaded_entries(DOMAIN) if e.entry_id != entry.entry_id]
        if not others:
            panel.async_unregister(hass)
    return ok
