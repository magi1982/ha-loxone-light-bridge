"""Fixtures: a Home Assistant with one network adapter, fake UDP sockets and example lights (no real network)."""

from __future__ import annotations

from collections.abc import Generator
from typing import Any
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from homeassistant.config_entries import ConfigSubentryData
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.loxone_light_bridge.const import (
    CONF_MINISERVER,
    CONF_PREFIX,
    CONF_WEBHOOK_ID,
    DEFAULTS,
    DOMAIN,
    MAP_ENTITY,
    MAP_FEEDBACK,
    MAP_KIND,
    MAP_NAME,
    MAP_TRANSITION,
    OPT_FEEDBACK_INTERVAL,
    OPT_RECEIVE_HTTP,
    SUBENTRY_LIGHT,
)

HA_IP = "192.0.2.20"  # documentation addresses (RFC 5737)
MINISERVER = "192.0.2.10"
WEBHOOK_ID = "0123456789abcdef0123456789abcdef"
ADAPTERS = [{"name": "eth0", "enabled": True, "ipv4": [{"address": HA_IP, "network_prefix": 24}], "ipv6": []}]

COLOR_LIGHT = {
    "supported_color_modes": ["color_temp", "xy"],
    "supported_features": 32,
    "min_color_temp_kelvin": 2000,
    "max_color_temp_kelvin": 6500,
}
WHITE_LIGHT = {"supported_color_modes": ["color_temp"], "min_color_temp_kelvin": 2200, "max_color_temp_kelvin": 6500}


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations: Any) -> None:
    """Load the integration from custom_components."""


@pytest.fixture(autouse=True)
def network() -> Generator[None]:
    with (
        patch("homeassistant.components.network.async_get_adapters", AsyncMock(return_value=ADAPTERS)),
        patch("homeassistant.components.network.async_get_source_ip", AsyncMock(return_value=HA_IP)),
    ):
        yield


@pytest.fixture(autouse=True)
def port_free() -> Generator[MagicMock]:
    with patch("custom_components.loxone_light_bridge.config_flow._port_free", return_value=True) as mock:
        yield mock


@pytest.fixture
def transport() -> MagicMock:
    return MagicMock()


@pytest.fixture
def udp(hass: Any, transport: MagicMock) -> Generator[AsyncMock]:
    """Replace both UDP sockets (receiver and sender) with one fake transport."""
    endpoint = AsyncMock(return_value=(transport, None))
    with patch.object(hass.loop, "create_datagram_endpoint", endpoint):
        yield endpoint


def mapping(name: str, entity_id: str, kind: str = "auto", feedback: bool = True) -> ConfigSubentryData:
    return ConfigSubentryData(
        data={MAP_NAME: name, MAP_ENTITY: entity_id, MAP_KIND: kind, MAP_TRANSITION: 0.4, MAP_FEEDBACK: feedback},
        subentry_type=SUBENTRY_LIGHT,
        title=name,
        unique_id=name,
    )


@pytest.fixture
def entry(hass: Any) -> MockConfigEntry:
    hass.states.async_set("light.desk", "off", COLOR_LIGHT)
    hass.states.async_set("light.hall", "off", WHITE_LIGHT)
    entry = MockConfigEntry(
        domain=DOMAIN,
        title=f"Miniserver {MINISERVER}",
        unique_id=MINISERVER,
        data={CONF_MINISERVER: MINISERVER, CONF_PREFIX: "LB", CONF_WEBHOOK_ID: WEBHOOK_ID},
        options={**DEFAULTS, OPT_RECEIVE_HTTP: True, OPT_FEEDBACK_INTERVAL: 0.0},
        subentries_data=[mapping("desk", "light.desk"), mapping("hall", "light.hall", feedback=False)],
    )
    entry.add_to_hass(hass)
    return entry


@pytest.fixture
async def loaded(hass: Any, entry: MockConfigEntry, udp: AsyncMock) -> MockConfigEntry:
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


@pytest.fixture(autouse=True)
def no_panel() -> Generator[AsyncMock]:
    """The sidebar page needs the frontend package, which the test environment does not have."""
    with (
        patch("custom_components.loxone_light_bridge.panel.async_register", AsyncMock()) as mock,
        patch("custom_components.loxone_light_bridge.panel.async_unregister", MagicMock()),
    ):
        yield mock
