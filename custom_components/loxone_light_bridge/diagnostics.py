"""Diagnostics download (Settings → Devices & services → Loxone Light Bridge → ⋮ → Download diagnostics)."""

from __future__ import annotations

from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .const import CONF_MINISERVER, CONF_WEBHOOK_ID, OPT_LISTEN, VERSION

TO_REDACT = {CONF_WEBHOOK_ID, CONF_MINISERVER, OPT_LISTEN}


async def async_get_config_entry_diagnostics(hass: HomeAssistant, entry: ConfigEntry) -> dict[str, Any]:
    return {
        "version": VERSION,
        "data": async_redact_data(dict(entry.data), TO_REDACT),
        "options": async_redact_data(dict(entry.options), TO_REDACT),
        "bridge": entry.runtime_data.diagnostics(),
    }
