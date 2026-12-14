"""Hue effects with colour and speed over the bridge's own Hue key (CLIP API v2).

The Home Assistant Hue integration sets only the effect name. For colour and speed the user pairs the Light Bridge
with the Hue bridge (link button, sub-entry "Hue bridge"). The key is stored in that sub-entry. Without a paired
Hue bridge the bridge uses ``light.turn_on`` with the effect name.

The Hue bridge has a self-signed certificate (local network): like the Hue integration, the connection does not
verify it.
"""

from __future__ import annotations

import logging
from typing import Any

import aiohttp
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .logic import effects, hue

LOG = logging.getLogger(__package__)

HUE_PLATFORM = "hue"  # entities of the Home Assistant Hue integration: their unique_id is the Hue resource id
TIMEOUT = aiohttp.ClientTimeout(total=5)


class HueError(Exception):
    """The Hue bridge cannot be reached or gave an error."""


async def async_pair(hass: HomeAssistant, host: str) -> tuple[str, str]:
    """Ask the Hue bridge for a key. The user pressed the link button before. Returns (bridge id, key)."""
    session = async_get_clientsession(hass, verify_ssl=False)
    try:
        async with session.get(f"https://{host}/api/0/config", timeout=TIMEOUT) as resp:
            bridge_id = hue.parse_bridge_id(await resp.json(content_type=None))
        async with session.post(f"https://{host}/api", json=hue.pair_body(), timeout=TIMEOUT) as resp:
            key = hue.parse_pair(await resp.json(content_type=None))
    except (aiohttp.ClientError, TimeoutError, ValueError) as err:
        raise HueError(str(err)) from err
    return bridge_id, key


class HueClient:
    """One paired Hue bridge."""

    def __init__(self, hass: HomeAssistant, host: str, key: str) -> None:
        self.host = host
        self._key = key
        self._session = async_get_clientsession(hass, verify_ssl=False)
        self._lights: dict[str, list[str]] = {}  # resource id (light or grouped_light) → light ids
        self._effects: dict[str, list[str]] = {}

    async def _request(self, method: str, path: str, body: dict[str, Any] | None = None) -> list[dict[str, Any]] | None:
        """CLIP v2 request. None when the resource is not on this bridge (404)."""
        url = f"https://{self.host}/clip/v2/resource/{path}"
        try:
            async with self._session.request(method, url, headers={"hue-application-key": self._key}, json=body, timeout=TIMEOUT) as resp:
                if resp.status == 404:
                    return None
                if resp.status in (401, 403):
                    raise HueError("key not accepted: pair the Hue bridge again")
                resp.raise_for_status()
                return hue.resources(await resp.json(content_type=None))
        except (aiohttp.ClientError, TimeoutError, ValueError) as err:
            raise HueError(str(err)) from err

    async def lights_of(self, rid: str) -> list[str]:
        """Light ids behind a Hue resource id (a light, or the grouped_light of a room or zone). [] if unknown."""
        if rid in self._lights:
            return self._lights[rid]
        ids: list[str] = []
        if await self._request("get", f"light/{rid}"):
            ids = [rid]
        elif grouped := await self._request("get", f"grouped_light/{rid}"):
            own = hue.owner(grouped[0])
            group = await self._request("get", f"{own[0]}/{own[1]}") if own else None
            if group:
                lights, devices = hue.children(group[0])
                ids = list(lights)
                for device_id in devices:
                    device = await self._request("get", f"device/{device_id}")
                    if device:
                        ids.extend(hue.device_lights(device[0]))
        self._lights[rid] = ids
        return ids

    async def effects_of(self, light_id: str) -> list[str]:
        if light_id not in self._effects:
            data = await self._request("get", f"light/{light_id}")
            self._effects[light_id] = effects.supported_effects(data[0]) if data else []
        return self._effects[light_id]

    async def send(self, light_ids: list[str], look: effects.Look, effect: str | None, speed: float | None) -> int:
        """Effect, colour and speed to every light. Returns the number of lights that took it."""
        done = 0
        for light_id in light_ids:
            try:
                body = effects.hue_payload(look, effect, speed, await self.effects_of(light_id))
                await self._request("put", f"light/{light_id}", body)
                done += 1
            except HueError as err:  # one light must not stop the others; the error is logged, not hidden
                LOG.warning("Hue light %s did not take the effect: %s", light_id, err)
        return done


async def async_targets(hass: HomeAssistant, clients: list[HueClient], entity_id: str) -> tuple[HueClient, list[str]] | None:
    """The paired Hue bridge and its lights for a Home Assistant light entity. None: use light.turn_on."""
    if not clients:
        return None
    reg = er.async_get(hass).async_get(entity_id)
    if reg is None or reg.platform != HUE_PLATFORM or not hue.RID_RE.match(str(reg.unique_id)):
        return None
    for client in clients:
        try:
            ids = await client.lights_of(str(reg.unique_id))
        except HueError as err:
            LOG.warning("Hue bridge %s: %s", client.host, err)
            continue
        if ids:
            return client, ids
    return None
