"""Loxone light values ↔ Home Assistant light commands."""

import pytest

from logic import codec
from logic.codec import Caps, LightValue

FULL = Caps(color=True, color_temp=True, dim=True, transition=True, kelvin_min=2000, kelvin_max=6500)
WHITE = Caps(color_temp=True, dim=True, kelvin_min=2200, kelvin_max=6500)
DIM = Caps(dim=True)
ONOFF = Caps()


@pytest.mark.parametrize(
    ("raw", "expected"),
    [("50", 50.0), (" 50.5 ", 50.5), ("50,5", 50.5), ("0", 0.0), ("201002700", 201002700.0)],
)
def test_to_number(raw, expected):
    assert codec.to_number(raw) == expected


@pytest.mark.parametrize("raw", ["", "abc", "-1", "nan", "inf", "1e300", "999999999", "1" * 17, None])
def test_to_number_rejects(raw):
    with pytest.raises(codec.BadValueError):
        codec.to_number(raw)


def test_decode_off_switch_dimmer():
    assert codec.decode(0) == LightValue(False)
    assert codec.decode(1) == LightValue(True)  # auto: 1 = on (switch output)
    assert codec.decode(1, codec.KIND_DIMMER) == LightValue(True, 1)
    assert codec.decode(50) == LightValue(True, 50)
    assert codec.decode(50.4) == LightValue(True, 50)
    assert codec.decode(0.2) == LightValue(True, 1)
    assert codec.decode(77, codec.KIND_SWITCH) == LightValue(True)


def test_decode_rgb():
    assert codec.decode(100100100) == LightValue(True, 100, (100, 100, 100))
    assert codec.decode(50000000) == LightValue(True, 50, (0, 0, 50))  # blue 50 %
    assert codec.decode(30020010) == LightValue(True, 30, (10, 20, 30))
    # pure red has no leading digits: only the colour kind reads it as red
    assert codec.decode(100) == LightValue(True, 100)
    assert codec.decode(40, codec.KIND_COLOR) == LightValue(True, 40, (40, 0, 0))


def test_decode_tunable_white():
    assert codec.decode(201002700) == LightValue(True, 100, None, 2700)
    assert codec.decode(200504000) == LightValue(True, 50, None, 4000)
    assert codec.decode(200002700) == LightValue(False)  # brightness 0
    assert codec.decode(200500000) == LightValue(True, 50, None, None)


@pytest.mark.parametrize("value", [101, 150150150, 99999999, 300000000, -1, float("nan")])
def test_decode_rejects(value):
    with pytest.raises(codec.BadValueError):
        codec.decode(value)


def test_dimmer_kind_rejects_colour_values():
    with pytest.raises(codec.BadValueError):
        codec.decode(100100100, codec.KIND_DIMMER)


def test_unknown_kind_falls_back_to_auto():
    assert codec.decode(50, "something") == LightValue(True, 50)


def test_caps_from_attributes():
    caps = Caps.from_attributes(
        {
            "supported_color_modes": ["color_temp", "xy"],
            "supported_features": 44,
            "min_color_temp_kelvin": 2000,
            "max_color_temp_kelvin": 6535,
        }
    )
    assert caps == Caps(color=True, color_temp=True, dim=True, transition=True, kelvin_min=2000, kelvin_max=6535)
    assert Caps.from_attributes({"supported_color_modes": ["onoff"]}) == Caps()
    assert Caps.from_attributes({"supported_color_modes": ["brightness"]}).dim
    bad = Caps.from_attributes({"min_color_temp_kelvin": "x", "max_color_temp_kelvin": None})
    assert (bad.kelvin_min, bad.kelvin_max) == codec.DEFAULT_KELVIN_RANGE
    swapped = Caps.from_attributes({"min_color_temp_kelvin": 6000, "max_color_temp_kelvin": 3000})
    assert (swapped.kelvin_min, swapped.kelvin_max) == (3000, 6000)


def test_plan_off_and_transition():
    assert codec.plan(LightValue(False), FULL, 0.4) == codec.Command("turn_off", {"transition": 0.4})
    assert codec.plan(LightValue(False), ONOFF, 0.4) == codec.Command("turn_off", {})
    assert codec.plan(LightValue(True), ONOFF) == codec.Command("turn_on", {})


def test_plan_dimmer():
    assert codec.plan(LightValue(True, 30), DIM).data == {"brightness_pct": 30}
    assert codec.plan(LightValue(True), DIM).data == {"brightness_pct": 100}


def test_plan_rgb_on_colour_light():
    cmd = codec.plan(LightValue(True, 50, (0, 0, 50)), FULL)
    assert cmd.data == {"brightness_pct": 50, "rgb_color": (0, 0, 255)}
    cmd = codec.plan(LightValue(True, 100, (100, 50, 0)), FULL)
    assert cmd.data["rgb_color"] == (255, 128, 0)


def test_plan_rgb_on_white_light_becomes_kelvin():
    warm = codec.plan(LightValue(True, 100, (100, 60, 20)), WHITE).data
    cold = codec.plan(LightValue(True, 100, (70, 80, 100)), WHITE).data
    assert warm["color_temp_kelvin"] < cold["color_temp_kelvin"]
    assert 2200 <= warm["color_temp_kelvin"] <= 6500
    assert "rgb_color" not in warm


def test_plan_rgb_on_dimmer_keeps_brightness_only():
    assert codec.plan(LightValue(True, 40, (40, 0, 0)), DIM).data == {"brightness_pct": 40}


def test_plan_kelvin():
    assert codec.plan(LightValue(True, 80, None, 2700), FULL).data == {"brightness_pct": 80, "color_temp_kelvin": 2700}
    assert codec.plan(LightValue(True, 80, None, 1500), WHITE).data["color_temp_kelvin"] == 2200  # clamped
    rgb_only = Caps(color=True, dim=True)
    assert codec.plan(LightValue(True, 80, None, 2700), rgb_only).data["rgb_color"][0] == 255


def test_rgb_to_kelvin_and_back():
    assert 6000 <= codec.rgb_to_kelvin((100, 100, 100)) <= 7000  # D65 white
    assert codec.rgb_to_kelvin((0, 0, 0)) == 4000
    assert codec.rgb_to_kelvin((100, 0, 0)) >= codec.KELVIN_MIN
    assert min(codec.kelvin_to_rgb(6600)) >= 250  # near white
    r, g, b = codec.kelvin_to_rgb(2700)
    assert r == 255 and g < 255 and b < g
    assert codec.kelvin_to_rgb(1000)[2] == 0
    assert codec.kelvin_to_rgb(10000)[2] == 255


def test_encode_state():
    assert codec.encode_state("off", {}) == 0
    assert codec.encode_state("unavailable", {}) is None
    assert codec.encode_state("on", {"color_mode": "onoff"}) == 1
    assert codec.encode_state("on", {"color_mode": "onoff"}, codec.KIND_DIMMER) == 100
    assert codec.encode_state("on", {"brightness": 128, "color_mode": "brightness"}) == 50
    assert codec.encode_state("on", {"brightness": 255}, codec.KIND_SWITCH) == 1
    assert codec.encode_state("on", {"brightness": 255, "color_mode": "hs", "rgb_color": [0, 0, 255]}) == 100000000
    assert codec.encode_state("on", {"brightness": 128, "color_mode": "xy", "rgb_color": [255, 255, 255]}) == 50050050
    assert codec.encode_state("on", {"brightness": 255, "color_mode": "color_temp", "color_temp_kelvin": 2700}) == 201002700
    assert codec.encode_state("on", {"brightness": 255, "color_mode": "hs", "rgb_color": [0, 0, 255]}, codec.KIND_DIMMER) == 100
    assert codec.encode_state("on", {"brightness": "x"}) == 100
    assert codec.encode_state("on", {"brightness": 255, "color_mode": "hs", "rgb_color": "bad"}) == 100
    assert codec.encode_state("on", {"brightness": 255, "color_mode": "color_temp", "color_temp_kelvin": "x"}) == 100


def test_round_trip_rgb_and_tw():
    for value in (100100100, 50000000, 30020010, 201002700, 200504000):
        decoded = codec.decode(value)
        if decoded.rgb:
            assert codec.encode_rgb(decoded.rgb) == value
        else:
            assert codec.encode_tw(decoded.brightness, decoded.kelvin) == value
