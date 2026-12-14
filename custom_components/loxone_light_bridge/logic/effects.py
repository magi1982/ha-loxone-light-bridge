"""Light effects from Loxone (effect number and speed). No Home Assistant imports.

Loxone sends three values per light, each from an own circuit of the lighting controller:
- ``<prefix>;<name>;<v>``        colour and brightness, as before
- ``<prefix>;<name>#fx;<v>``     effect number (dimmer 0 … 100). 0 = no effect.
- ``<prefix>;<name>#tempo;<v>``  speed (dimmer 0 … 100). 0 = standard speed of the effect.

The effect number is read with a table (an option), e.g. ``10:sparkle, 30:candle``.
A value between two entries takes the nearest entry. Values below half of the first entry mean "no effect".

For Hue lights the bridge sends one CLIP v2 request with ``effects_v2`` (effect, colour, speed),
because the Home Assistant Hue integration can set only the effect name.
"""

from __future__ import annotations

import re
from collections.abc import Iterable
from dataclasses import dataclass
from typing import Any

CHANNEL_COLOR = ""
CHANNEL_EFFECT = "fx"
CHANNEL_SPEED = "tempo"
CHANNEL_ALIASES = {"fx": CHANNEL_EFFECT, "effect": CHANNEL_EFFECT, "tempo": CHANNEL_SPEED, "speed": CHANNEL_SPEED}

NO_EFFECT = "no_effect"
EFFECT_RE = re.compile(r"^[a-z][a-z_]{1,24}$")
MAX_ENTRIES = 20

DEFAULT_TABLE = "10:sparkle, 20:glisten, 30:candle, 40:fire, 50:opal, 60:prism, 70:underwater, 80:cosmos, 90:sunbeam, 100:enchant"

MIREK_MIN = 153
MIREK_MAX = 500


class BadTableError(ValueError):
    """The effect table has a wrong format."""


def split_channel(name: str) -> tuple[str, str]:
    """``desk#fx`` → (``desk``, ``fx``). A name without ``#`` is the colour channel."""
    base, sep, channel = name.partition("#")
    if not sep:
        return name, CHANNEL_COLOR
    return base, CHANNEL_ALIASES.get(channel.lower(), "?")


def parse_table(text: Any) -> dict[int, str]:
    """Read ``10:sparkle, 30:candle`` (comma, semicolon or new line). Raises BadTableError."""
    table: dict[int, str] = {}
    parts = [p.strip() for p in re.split(r"[,;\n]+", str(text or "")) if p.strip()]
    if not parts or len(parts) > MAX_ENTRIES:
        raise BadTableError(text)
    for part in parts:
        number, sep, effect = (x.strip() for x in part.partition(":"))
        if not sep or not number.isdigit():
            raise BadTableError(part)
        value = int(number)
        effect = effect.lower()
        if not 1 <= value <= 100 or not EFFECT_RE.match(effect) or value in table:
            raise BadTableError(part)
        table[value] = effect
    return dict(sorted(table.items()))


def format_table(table: dict[int, str]) -> str:
    return ", ".join(f"{k}:{v}" for k, v in sorted(table.items()))


def effect_for(value: float | None, table: dict[int, str]) -> str | None:
    """The effect name for a Loxone value, or None (no effect)."""
    if value is None or not table or value <= 0:
        return None
    keys = sorted(table)
    if value < keys[0] / 2:
        return None
    nearest = min(keys, key=lambda k: (abs(k - value), k))
    return table[nearest]


def speed_for(value: float | None) -> float | None:
    """Hue speed 0 … 1 for a Loxone value 1 … 100. None for 0: the standard speed of the effect."""
    if value is None or value <= 0:
        return None
    return round(max(1.0, min(float(value), 100.0)) / 100.0, 2)


def rgb_to_xy(rgb: Iterable[int]) -> tuple[float, float]:
    """sRGB (0 … 255) → CIE xy. Black gives the white point."""
    r, g, b = (max(0, min(int(c), 255)) / 255 for c in rgb)

    def lin(c: float) -> float:
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    r, g, b = lin(r), lin(g), lin(b)
    x_ = 0.4124 * r + 0.3576 * g + 0.1805 * b
    y_ = 0.2126 * r + 0.7152 * g + 0.0722 * b
    z_ = 0.0193 * r + 0.1192 * g + 0.9505 * b
    total = x_ + y_ + z_
    if total <= 0:
        return 0.3127, 0.329
    return round(x_ / total, 4), round(y_ / total, 4)


def kelvin_to_mirek(kelvin: int) -> int:
    return max(MIREK_MIN, min(round(1_000_000 / max(int(kelvin), 1)), MIREK_MAX))


@dataclass(frozen=True)
class Look:
    """Colour and brightness of a light, read from a planned `light.turn_on` (codec.plan)."""

    brightness: float | None = None  # 1 … 100 %
    xy: tuple[float, float] | None = None
    mirek: int | None = None

    @classmethod
    def from_command_data(cls, data: dict[str, Any]) -> Look:
        brightness = data.get("brightness_pct")
        xy = None
        mirek = None
        if data.get("rgb_color") is not None:
            xy = rgb_to_xy(data["rgb_color"])
        elif data.get("color_temp_kelvin") is not None:
            mirek = kelvin_to_mirek(int(data["color_temp_kelvin"]))
        return cls(float(brightness) if brightness is not None else None, xy, mirek)


def hue_payload(look: Look, effect: str | None, speed: float | None, supported: Iterable[str] | None) -> dict[str, Any]:
    """One CLIP v2 PUT body for a light resource.

    - With an effect the light can do: on + brightness + ``effects_v2`` (effect, colour, speed).
    - Without an effect, or one the light cannot do: on + brightness + colour, and ``no_effect``
      only when the light knows effects (to stop a running effect).
    """
    allowed = set(supported) if supported is not None else set()
    body: dict[str, Any] = {"on": {"on": True}}
    if look.brightness is not None:
        body["dimming"] = {"brightness": round(max(1.0, min(look.brightness, 100.0)), 1)}
    if effect and effect in allowed:
        params: dict[str, Any] = {}
        if look.xy is not None:
            params["color"] = {"xy": {"x": look.xy[0], "y": look.xy[1]}}
        elif look.mirek is not None:
            params["color_temperature"] = {"mirek": look.mirek}
        if speed is not None:
            params["speed"] = speed
        action: dict[str, Any] = {"effect": effect}
        if params:
            action["parameters"] = params
        body["effects_v2"] = {"action": action}
        return body
    if look.xy is not None:
        body["color"] = {"xy": {"x": look.xy[0], "y": look.xy[1]}}
    elif look.mirek is not None:
        body["color_temperature"] = {"mirek": look.mirek}
    if NO_EFFECT in allowed:
        body["effects_v2"] = {"action": {"effect": NO_EFFECT}}
    return body


def supported_effects(resource: Any) -> list[str]:
    """Effect names of a CLIP v2 light resource (``effects_v2.action.effect_values``, else ``effects.effect_values``)."""
    if not isinstance(resource, dict):
        return []
    for key in ("effects_v2", "effects"):
        block = resource.get(key)
        if not isinstance(block, dict):
            continue
        values = block.get("action", {}).get("effect_values") if key == "effects_v2" else block.get("effect_values")
        if isinstance(values, list):
            return [str(v) for v in values if isinstance(v, str)]
    return []


NOT_EFFECTS = frozenset({"off", "none", NO_EFFECT})


def light_effects(effect_list: Any) -> list[str]:
    """Effect names of a Home Assistant light (attribute ``effect_list``), without "off" / "none". Max. 40 names."""
    if not isinstance(effect_list, list | tuple):
        return []
    names = [str(x).strip()[:40] for x in effect_list if isinstance(x, str) and x.strip()]
    return [x for x in dict.fromkeys(names) if x.lower() not in NOT_EFFECTS][:40]


def table_rows(table: dict[int, str]) -> list[dict[str, Any]]:
    """The effect table for the panel: ``[{"value": 10, "effect": "sparkle"}, …]``, sorted by value."""
    return [{"value": k, "effect": v} for k, v in sorted(table.items())]


@dataclass
class Channels:
    """The last effect and speed values from Loxone for one name."""

    effect_value: float | None = None
    speed_value: float | None = None
    color_value: float | None = None
    used: bool = False  # True once an effect or speed value came: then colour values wait for the collect window
    active: bool = False  # True while the bridge has an effect running on the light
