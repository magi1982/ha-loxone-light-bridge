"""Own pairing with a Hue bridge (no Home Assistant imports).

The bridge asks the Hue bridge for its own application key (link button). It never uses the connection or the key
of the Home Assistant Hue integration (HACS review hacs/default#15815).
"""

from __future__ import annotations

import ipaddress
import re
from typing import Any

DEVICE_TYPE = "loxone_light_bridge#home_assistant"  # name of the key in the Hue app (max. 40 characters)
HOST_RE = re.compile(r"^(?=.{1,253}$)[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?(?:\.[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?)*$")
KEY_RE = re.compile(r"^[A-Za-z0-9_-]{20,80}$")
BRIDGE_ID_RE = re.compile(r"^[0-9a-f]{16}$")
RID_RE = re.compile(r"^[0-9a-f-]{8,64}$")
LINK_NOT_PRESSED = 101


class PairError(Exception):
    """Pairing failed. ``reason``: link_not_pressed, bad_answer."""

    def __init__(self, reason: str) -> None:
        super().__init__(reason)
        self.reason = reason


def check_host(value: Any) -> str | None:
    """IPv4 address or host name of the Hue bridge in the local network. None if not valid."""
    text = str(value or "").strip().lower()
    try:
        addr = ipaddress.ip_address(text)
    except ValueError:
        return text if HOST_RE.match(text) and not text.replace(".", "").isdigit() else None
    if addr.version != 4 or addr.is_multicast or addr.is_unspecified or addr.is_loopback:
        return None
    return str(addr)


def pair_body() -> dict[str, Any]:
    return {"devicetype": DEVICE_TYPE, "generateclientkey": True}


def parse_pair(answer: Any) -> str:
    """Application key from the answer of ``POST /api``. Raises PairError."""
    item = answer[0] if isinstance(answer, list) and answer else answer
    if not isinstance(item, dict):
        raise PairError("bad_answer")
    error = item.get("error")
    if isinstance(error, dict) and error.get("type") == LINK_NOT_PRESSED:
        raise PairError("link_not_pressed")
    key = (item.get("success") or {}).get("username") if isinstance(item.get("success"), dict) else None
    if not isinstance(key, str) or not KEY_RE.match(key):
        raise PairError("bad_answer")
    return key


def parse_bridge_id(config: Any) -> str:
    """Bridge id from ``GET /api/0/config`` (no key needed). Raises PairError."""
    raw = config.get("bridgeid") if isinstance(config, dict) else None
    bridge_id = str(raw or "").lower()
    if not BRIDGE_ID_RE.match(bridge_id):
        raise PairError("bad_answer")
    return bridge_id


def resources(answer: Any) -> list[dict[str, Any]]:
    """The ``data`` list of a CLIP v2 answer."""
    data = answer.get("data") if isinstance(answer, dict) else None
    return [r for r in data if isinstance(r, dict)] if isinstance(data, list) else []


def owner(grouped_light: dict[str, Any]) -> tuple[str, str] | None:
    """(rtype, rid) of the room or zone of a grouped_light."""
    own = grouped_light.get("owner")
    if isinstance(own, dict) and own.get("rtype") in ("room", "zone", "bridge_home") and RID_RE.match(str(own.get("rid", ""))):
        return str(own["rtype"]), str(own["rid"])
    return None


def children(group: dict[str, Any]) -> tuple[list[str], list[str]]:
    """(light ids, device ids) of a room or zone. A zone lists lights, a room lists devices."""
    lights: list[str] = []
    devices: list[str] = []
    for child in group.get("children") or []:
        if not isinstance(child, dict) or not RID_RE.match(str(child.get("rid", ""))):
            continue
        if child.get("rtype") == "light":
            lights.append(str(child["rid"]))
        elif child.get("rtype") == "device":
            devices.append(str(child["rid"]))
    return lights, devices


def device_lights(device: dict[str, Any]) -> list[str]:
    """Light services of a Hue device."""
    return [
        str(s["rid"])
        for s in device.get("services") or []
        if isinstance(s, dict) and s.get("rtype") == "light" and RID_RE.match(str(s.get("rid", "")))
    ]
