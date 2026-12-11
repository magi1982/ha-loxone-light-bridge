"""Messages between Loxone and the bridge. No Home Assistant imports.

Loxone → bridge
- UDP (virtual UDP output):  ``<prefix>;<name>;<value>``  e.g. ``LB;kitchen_island;100100100``
  Effect and speed: ``<prefix>;<name>#fx;<value>`` and ``<prefix>;<name>#tempo;<value>`` (logic/effects.py).
  One datagram can hold several lines.
- HTTP (virtual output → Home Assistant webhook):  ``…/api/webhook/<id>?n=<name>&v=<value>``
  or a POST body ``<name>;<value>``.

Bridge → Loxone (UDP to a virtual UDP input)
- ``<prefix>;<name>;<value>``  – the command recognition in Loxone is ``<prefix>;<name>;\\v``.
"""

from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

MAX_DATAGRAM = 4096  # bytes
MAX_LINES = 32
MAX_BODY = 1024  # bytes of a webhook POST

NAME_RE = re.compile(r"^[A-Za-z0-9_\-]{1,40}$")
# A message name may carry a channel: ``desk#fx`` (effect) or ``desk#tempo`` (speed), see logic/effects.py
MESSAGE_NAME_RE = re.compile(r"^[A-Za-z0-9_\-]{1,40}(?:#(?:fx|effect|tempo|speed))?$", re.IGNORECASE)
PREFIX_RE = re.compile(r"^[A-Za-z0-9_\-]{1,10}$")
ALL_NAMES = frozenset({"all", "alle", "alles"})  # reserved: switch every mapped light

# Reasons for rejected messages (counted for the diagnostics)
R_TOO_BIG = "too_big"
R_FORMAT = "bad_format"
R_PREFIX = "other_prefix"
R_NAME = "bad_name"
R_VALUE = "bad_value"


@dataclass(frozen=True)
class Message:
    name: str  # lower case
    raw: str  # the value text, checked later by the codec


@dataclass(frozen=True)
class Rejected:
    reason: str
    text: str  # short, for the diagnostics


def check_name(name: Any) -> str | None:
    """The Loxone name in lower case, or None when it is not allowed."""
    text = str(name or "").strip()
    return text.lower() if NAME_RE.match(text) else None


def check_message_name(name: Any) -> str | None:
    """Like check_name, but also accepts a channel suffix (``#fx``, ``#tempo``)."""
    text = str(name or "").strip()
    return text.lower() if MESSAGE_NAME_RE.match(text) else None


def _short(text: str) -> str:
    text = "".join(ch if ch.isprintable() else "?" for ch in text)
    return text[:80]


def parse_datagram(data: bytes, prefix: str) -> list[Message | Rejected]:
    """All messages of one UDP datagram. Lines with another prefix are rejected (counted, not used)."""
    if len(data) > MAX_DATAGRAM:
        return [Rejected(R_TOO_BIG, f"{len(data)} bytes")]
    text = data.decode("utf-8", errors="replace")
    out: list[Message | Rejected] = []
    lines = [line.strip() for line in re.split(r"[\r\n\x00]+", text) if line.strip()]
    for line in lines[:MAX_LINES]:
        out.append(parse_line(line, prefix))
    if len(lines) > MAX_LINES:
        out.append(Rejected(R_TOO_BIG, f"{len(lines)} lines"))
    return out


def parse_line(line: str, prefix: str) -> Message | Rejected:
    parts = [p.strip() for p in line.split(";")]
    if len(parts) != 3:
        return Rejected(R_FORMAT, _short(line))
    if parts[0].lower() != prefix.lower():
        return Rejected(R_PREFIX, _short(line))
    name = check_message_name(parts[1])
    if name is None:
        return Rejected(R_NAME, _short(line))
    if not parts[2] or len(parts[2]) > 16:
        return Rejected(R_VALUE, _short(line))
    return Message(name, parts[2])


def parse_webhook(query: Mapping[str, str], body: bytes = b"") -> list[Message | Rejected]:
    """Messages of one webhook call: query ``n`` / ``v`` (or ``name`` / ``value``) or a body ``name;value``."""
    name = query.get("n", query.get("name"))
    value = query.get("v", query.get("value"))
    if name is not None or value is not None:
        clean = check_message_name(name)
        if clean is None:
            return [Rejected(R_NAME, _short(str(name)))]
        if not value or len(str(value)) > 16:
            return [Rejected(R_VALUE, _short(str(value)))]
        return [Message(clean, str(value).strip())]
    if len(body) > MAX_BODY:
        return [Rejected(R_TOO_BIG, f"{len(body)} bytes")]
    text = body.decode("utf-8", errors="replace").strip()
    if not text:
        return [Rejected(R_FORMAT, "empty")]
    out: list[Message | Rejected] = []
    for line in [x.strip() for x in text.splitlines() if x.strip()][:MAX_LINES]:
        parts = [p.strip() for p in line.split(";")]
        if len(parts) != 2:
            out.append(Rejected(R_FORMAT, _short(line)))
            continue
        clean = check_message_name(parts[0])
        if clean is None:
            out.append(Rejected(R_NAME, _short(line)))
        elif not parts[1] or len(parts[1]) > 16:
            out.append(Rejected(R_VALUE, _short(line)))
        else:
            out.append(Message(clean, parts[1]))
    return out


def feedback_line(prefix: str, name: str, value: int) -> bytes:
    """One UDP line for a virtual UDP input of Loxone."""
    return f"{prefix};{name};{int(value)}".encode("ascii")


class Throttle:
    """Limit the feedback per name: at most one datagram per `interval`, the last value wins, no repeats.

    `offer` returns the delay in seconds after which `take` must be called (0 = send now), or None when the
    value needs no datagram (same as the last one sent, or a send is already planned).
    """

    def __init__(self, interval: float) -> None:
        self.interval = max(0.0, float(interval))
        self.last_sent: dict[str, tuple[float, int]] = {}
        self.pending: dict[str, int] = {}

    def offer(self, name: str, value: int, now: float) -> float | None:
        if name in self.pending:
            self.pending[name] = value
            return None
        last = self.last_sent.get(name)
        if last is not None and last[1] == value:
            return None
        self.pending[name] = value
        if last is None:
            return 0.0
        return max(0.0, self.interval - (now - last[0]))

    def take(self, name: str, now: float) -> int | None:
        """The value to send now (None: nothing, e.g. it equals the last one sent)."""
        value = self.pending.pop(name, None)
        if value is None:
            return None
        last = self.last_sent.get(name)
        if last is not None and last[1] == value:
            return None
        self.last_sent[name] = (now, value)
        return value

    def forget(self, name: str) -> None:
        self.last_sent.pop(name, None)
        self.pending.pop(name, None)
