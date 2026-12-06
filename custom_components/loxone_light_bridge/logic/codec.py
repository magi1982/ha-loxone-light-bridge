"""Loxone light values ↔ Home Assistant light commands and states. No Home Assistant imports.

Formats of the Loxone light outputs (Lichtsteuerung, Farbwähler, virtual outputs):
- switch: 0 / 1
- dimmer: 0 … 100 (%)
- RGB: blue% · 1 000 000 + green% · 1000 + red%  (leading zeros drop: pure red 100 % = 100)
- tunable white / Lumitech: 200 000 000 + brightness% · 10 000 + Kelvin  (e.g. 201002700 = 100 %, 2700 K)

The same formulas are used by Loxone Logger (magi1982/ha-loxone-logger, MIT).
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any

# Kind of a mapping: how the Loxone value is read
KIND_AUTO = "auto"  # find the format from the value; 1 means "on"
KIND_SWITCH = "switch"  # every value > 0 means "on"
KIND_DIMMER = "dimmer"  # 1 … 100 is the brightness in %
KIND_COLOR = "color"  # RGB / tunable white circuit: 1 … 100 is pure red (RGB format without leading zeros)
KINDS = (KIND_AUTO, KIND_SWITCH, KIND_DIMMER, KIND_COLOR)

TW_BASE = 200_000_000
TW_MAX = TW_BASE + 100 * 10_000 + 9_999
RGB_MAX = 100_100_100
VALUE_MAX = TW_MAX  # nothing above this is a light value

KELVIN_MIN = 1000
KELVIN_MAX = 10000
DEFAULT_KELVIN_RANGE = (2000, 6500)

# Home Assistant colour modes (strings, so that this module needs no Home Assistant import)
COLOR_MODES = {"hs", "rgb", "rgbw", "rgbww", "xy"}
CT_MODE = "color_temp"
DIM_MODES = COLOR_MODES | {CT_MODE, "brightness", "white"}


class BadValueError(ValueError):
    """The value is no Loxone light value."""


@dataclass(frozen=True)
class LightValue:
    """A decoded Loxone value."""

    on: bool
    brightness: int | None = None  # 1 … 100 %; None = full or "keep"
    rgb: tuple[int, int, int] | None = None  # each 0 … 100 %, already includes the brightness
    kelvin: int | None = None


@dataclass(frozen=True)
class Caps:
    """What the target light can do (from its state attributes)."""

    color: bool = False
    color_temp: bool = False
    dim: bool = False
    transition: bool = False
    kelvin_min: int = DEFAULT_KELVIN_RANGE[0]
    kelvin_max: int = DEFAULT_KELVIN_RANGE[1]

    @classmethod
    def from_attributes(cls, attrs: dict[str, Any]) -> Caps:
        modes = set(attrs.get("supported_color_modes") or [])
        features = attrs.get("supported_features") or 0
        try:
            kmin = int(attrs.get("min_color_temp_kelvin") or DEFAULT_KELVIN_RANGE[0])
            kmax = int(attrs.get("max_color_temp_kelvin") or DEFAULT_KELVIN_RANGE[1])
        except (TypeError, ValueError):
            kmin, kmax = DEFAULT_KELVIN_RANGE
        if kmin > kmax:
            kmin, kmax = kmax, kmin
        return cls(
            color=bool(modes & COLOR_MODES),
            color_temp=CT_MODE in modes,
            dim=bool(modes & DIM_MODES),
            transition=bool(int(features) & 32),  # LightEntityFeature.TRANSITION
            kelvin_min=kmin,
            kelvin_max=kmax,
        )


@dataclass(frozen=True)
class Command:
    """A Home Assistant light action: `light.turn_on` or `light.turn_off` with its data."""

    service: str
    data: dict[str, Any] = field(default_factory=dict)


def _rgb_parts(value: int) -> tuple[int, int, int]:
    return value % 1000, (value // 1000) % 1000, value // 1_000_000


def to_number(raw: Any) -> float:
    """Read a value from Loxone. Accepts '50', '50.0', '50,0'. Raises BadValueError."""
    text = str(raw).strip().replace(",", ".")
    if not text or len(text) > 16:
        raise BadValueError(raw)
    try:
        number = float(text)
    except ValueError as err:
        raise BadValueError(raw) from err
    if not math.isfinite(number) or number < 0 or number > VALUE_MAX:
        raise BadValueError(raw)
    return number


def decode(value: float, kind: str = KIND_AUTO) -> LightValue:
    """Turn a Loxone value into on/off, brightness, colour and Kelvin. Raises BadValueError."""
    if kind not in KINDS:
        kind = KIND_AUTO
    if not math.isfinite(value) or value < 0 or value > VALUE_MAX:
        raise BadValueError(value)
    if value == 0:
        return LightValue(False)
    if kind == KIND_SWITCH:
        return LightValue(True)
    whole = value.is_integer()
    v = int(value)
    if whole and TW_BASE <= v <= TW_MAX and kind != KIND_DIMMER:
        x = v - TW_BASE
        brightness = min(x // 10_000, 100)
        kelvin = x % 10_000
        if brightness == 0:
            return LightValue(False)
        return LightValue(True, brightness, None, max(KELVIN_MIN, min(kelvin, KELVIN_MAX)) if kelvin else None)
    if value <= 100 and kind == KIND_COLOR and whole:
        return LightValue(True, v, (v, 0, 0), None)
    if value <= 100:
        if kind == KIND_AUTO and value == 1:
            return LightValue(True)
        return LightValue(True, max(1, min(round(value), 100)))
    if whole and v <= RGB_MAX and kind != KIND_DIMMER:
        r, g, b = _rgb_parts(v)
        if max(r, g, b) <= 100:
            return LightValue(True, max(r, g, b), (r, g, b), None)
    raise BadValueError(value)


# ---------- colour maths (sRGB, D65)


def _linear(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def rgb_to_kelvin(rgb: tuple[int, int, int]) -> int:
    """Approximate colour temperature of an RGB colour (McCamy). For lights that have no colour."""
    r, g, b = (_linear(max(0, min(c, 100)) / 100) for c in rgb)
    x_ = 0.4124 * r + 0.3576 * g + 0.1805 * b
    y_ = 0.2126 * r + 0.7152 * g + 0.0722 * b
    z_ = 0.0193 * r + 0.1192 * g + 0.9505 * b
    total = x_ + y_ + z_
    if total <= 0:
        return 4000
    x, y = x_ / total, y_ / total
    if abs(0.1858 - y) < 1e-9:
        return KELVIN_MAX
    n = (x - 0.3320) / (0.1858 - y)
    kelvin = 449 * n**3 + 3525 * n**2 + 6823.3 * n + 5520.33
    return round(max(KELVIN_MIN, min(kelvin, KELVIN_MAX)))


def kelvin_to_rgb(kelvin: int) -> tuple[int, int, int]:
    """Colour of a white light (Tanner Helland approximation), each 0 … 255."""
    t = max(KELVIN_MIN, min(kelvin, 40000)) / 100
    if t <= 66:
        r = 255.0
        g = 99.4708025861 * math.log(t) - 161.1195681661
        b = 0.0 if t <= 19 else 138.5177312231 * math.log(t - 10) - 305.0447927307
    else:
        r = 329.698727446 * (t - 60) ** -0.1332047592
        g = 288.1221695283 * (t - 60) ** -0.0755148492
        b = 255.0
    return tuple(round(max(0.0, min(c, 255.0))) for c in (r, g, b))  # type: ignore[return-value]


# ---------- Loxone → Home Assistant


def plan(value: LightValue, caps: Caps, transition: float | None = None) -> Command:
    """The Home Assistant action for a decoded value and the abilities of the light."""
    data: dict[str, Any] = {}
    if transition and caps.transition:
        data["transition"] = round(float(transition), 1)
    if not value.on:
        return Command("turn_off", data)
    if caps.dim:
        data["brightness_pct"] = value.brightness if value.brightness is not None else 100
    if value.rgb is not None and max(value.rgb) > 0:
        if caps.color:
            top = max(value.rgb)
            data["rgb_color"] = tuple(round(c * 255 / top) for c in value.rgb)
        elif caps.color_temp:
            data["color_temp_kelvin"] = max(caps.kelvin_min, min(rgb_to_kelvin(value.rgb), caps.kelvin_max))
    elif value.kelvin is not None:
        if caps.color_temp:
            data["color_temp_kelvin"] = max(caps.kelvin_min, min(value.kelvin, caps.kelvin_max))
        elif caps.color:
            data["rgb_color"] = kelvin_to_rgb(value.kelvin)
    return Command("turn_on", data)


# ---------- Home Assistant → Loxone


def encode_rgb(rgb_pct: tuple[int, int, int]) -> int:
    r, g, b = (max(0, min(int(c), 100)) for c in rgb_pct)
    return b * 1_000_000 + g * 1000 + r


def encode_tw(brightness_pct: int, kelvin: int) -> int:
    return TW_BASE + max(0, min(brightness_pct, 100)) * 10_000 + max(0, min(kelvin, 9_999))


def encode_state(state: str, attrs: dict[str, Any], kind: str = KIND_AUTO) -> int | None:
    """The Loxone value for a Home Assistant light state. None: unknown or unavailable (send nothing)."""
    if state == "off":
        return 0
    if state != "on":
        return None
    if kind == KIND_SWITCH:
        return 1
    raw = attrs.get("brightness")
    try:
        pct = max(1, min(round(int(raw) * 100 / 255), 100)) if raw is not None else 100
    except (TypeError, ValueError):
        pct = 100
    if kind == KIND_DIMMER:
        return pct
    mode = attrs.get("color_mode")
    if mode in COLOR_MODES:
        rgb = attrs.get("rgb_color")
        if isinstance(rgb, list | tuple) and len(rgb) == 3:
            try:
                return encode_rgb(tuple(round(int(c) * pct / 255) for c in rgb))  # type: ignore[arg-type]
            except (TypeError, ValueError):
                return pct
    if mode == CT_MODE:
        try:
            return encode_tw(pct, int(attrs.get("color_temp_kelvin") or 0))
        except (TypeError, ValueError):
            return pct
    if mode == "onoff" or (raw is None and mode is None):
        return 1 if kind == KIND_AUTO else 100
    return pct
