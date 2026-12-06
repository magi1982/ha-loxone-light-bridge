"""Sidebar page "Light Bridge" (administrators only). One page for every bridge."""

from __future__ import annotations

from pathlib import Path

from homeassistant.components.http import StaticPathConfig
from homeassistant.core import HomeAssistant

from .const import DOMAIN, PANEL_ELEMENT, PANEL_ICON, PANEL_STATIC, PANEL_URL, VERSION

_STATIC = f"{DOMAIN}_static_registered"
_PANEL = f"{DOMAIN}_panel_registered"


async def async_register(hass: HomeAssistant) -> None:
    """Serve frontend/panel.js and add the page to the sidebar (once)."""
    if not hass.data.get(_STATIC):
        await hass.http.async_register_static_paths(
            [StaticPathConfig(PANEL_STATIC, str(Path(__file__).parent / "frontend"), cache_headers=False)]
        )
        hass.data[_STATIC] = True
    if hass.data.get(_PANEL):
        return
    from homeassistant.components import panel_custom  # noqa: PLC0415 – loaded after the frontend (after_dependencies)

    await panel_custom.async_register_panel(
        hass,
        webcomponent_name=PANEL_ELEMENT,
        frontend_url_path=PANEL_URL,
        module_url=f"{PANEL_STATIC}/panel.js?v={VERSION}",
        sidebar_title="Light Bridge",
        sidebar_icon=PANEL_ICON,
        require_admin=True,
        config={},
    )
    hass.data[_PANEL] = True


def async_unregister(hass: HomeAssistant) -> None:
    """Remove the page when the last bridge is unloaded."""
    if hass.data.pop(_PANEL, False):
        from homeassistant.components import frontend  # noqa: PLC0415 – see async_register

        frontend.async_remove_panel(hass, PANEL_URL)
