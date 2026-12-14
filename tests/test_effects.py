"""Effects: channel names, effect table, speed, colour, Hue request body."""

from __future__ import annotations

import pytest

from logic import effects, protocol
from logic.effects import Look


def test_split_channel() -> None:
    assert effects.split_channel("desk") == ("desk", "")
    assert effects.split_channel("desk#fx") == ("desk", "fx")
    assert effects.split_channel("desk#effect") == ("desk", "fx")
    assert effects.split_channel("desk#tempo") == ("desk", "tempo")
    assert effects.split_channel("desk#speed") == ("desk", "tempo")
    assert effects.split_channel("desk#xyz") == ("desk", "?")


def test_protocol_accepts_channels_only_with_known_suffix() -> None:
    msg = protocol.parse_line("LB;Desk#FX;30", "LB")
    assert isinstance(msg, protocol.Message) and msg.name == "desk#fx"
    assert isinstance(protocol.parse_line("LB;desk#tempo;20", "LB"), protocol.Message)
    assert isinstance(protocol.parse_line("LB;desk#color;20", "LB"), protocol.Rejected)
    assert isinstance(protocol.parse_line("LB;desk#;20", "LB"), protocol.Rejected)
    assert isinstance(protocol.parse_line("LB;#fx;20", "LB"), protocol.Rejected)
    # mapping names stay without channel
    assert protocol.check_name("desk#fx") is None
    hook = protocol.parse_webhook({"n": "desk#fx", "v": "30"})
    assert isinstance(hook[0], protocol.Message) and hook[0].name == "desk#fx"


def test_parse_table() -> None:
    table = effects.parse_table("30:Candle; 10:sparkle\n40:fire")
    assert table == {10: "sparkle", 30: "candle", 40: "fire"}
    assert effects.format_table(table) == "10:sparkle, 30:candle, 40:fire"
    assert len(effects.parse_table(effects.DEFAULT_TABLE)) == 10


@pytest.mark.parametrize(
    "text",
    [
        "",
        "10",
        "x:candle",
        "0:candle",
        "101:candle",
        "10:candle,10:fire",
        "10:Candle!",
        "10:<script>",
        ",".join(f"{i}:fire" for i in range(1, 30)),
    ],
)
def test_parse_table_rejects(text: str) -> None:
    with pytest.raises(effects.BadTableError):
        effects.parse_table(text)


def test_effect_for() -> None:
    table = effects.parse_table(effects.DEFAULT_TABLE)
    assert effects.effect_for(None, table) is None
    assert effects.effect_for(0, table) is None
    assert effects.effect_for(4, table) is None
    assert effects.effect_for(5, table) == "sparkle"
    assert effects.effect_for(30, table) == "candle"
    assert effects.effect_for(33, table) == "candle"
    assert effects.effect_for(35, table) == "candle"  # tie: lower number
    assert effects.effect_for(100, table) == "enchant"


def test_speed_for() -> None:
    assert effects.speed_for(None) is None
    assert effects.speed_for(0) is None
    assert effects.speed_for(0.5) == 0.01
    assert effects.speed_for(20) == 0.2
    assert effects.speed_for(150) == 1.0


def test_colour_maths() -> None:
    assert effects.rgb_to_xy((0, 0, 0)) == (0.3127, 0.329)
    x, y = effects.rgb_to_xy((255, 0, 0))
    assert x == pytest.approx(0.64, abs=0.01) and y == pytest.approx(0.33, abs=0.01)
    assert effects.kelvin_to_mirek(2700) == 370
    assert effects.kelvin_to_mirek(10000) == effects.MIREK_MIN
    assert effects.kelvin_to_mirek(1000) == effects.MIREK_MAX


def test_look_from_command() -> None:
    look = Look.from_command_data({"brightness_pct": 70, "rgb_color": (255, 0, 0)})
    assert look.brightness == 70 and look.xy is not None and look.mirek is None
    look = Look.from_command_data({"brightness_pct": 40, "color_temp_kelvin": 2500})
    assert look.mirek == 400 and look.xy is None
    assert Look.from_command_data({}) == Look()


def test_hue_payload_with_effect() -> None:
    look = Look(70, (0.64, 0.33), None)
    body = effects.hue_payload(look, "candle", 0.2, ["no_effect", "candle", "fire"])
    assert body == {
        "on": {"on": True},
        "dimming": {"brightness": 70.0},
        "effects_v2": {"action": {"effect": "candle", "parameters": {"color": {"xy": {"x": 0.64, "y": 0.33}}, "speed": 0.2}}},
    }
    assert "color" not in body  # colour only inside the effect: a plain colour would stop it


def test_hue_payload_standard_speed_and_white() -> None:
    body = effects.hue_payload(Look(50, None, 370), "fire", None, ["no_effect", "fire"])
    assert body["effects_v2"]["action"] == {"effect": "fire", "parameters": {"color_temperature": {"mirek": 370}}}


def test_hue_payload_effect_not_supported() -> None:
    body = effects.hue_payload(Look(50, (0.5, 0.4), None), "fire", 0.5, ["no_effect", "candle"])
    assert body == {
        "on": {"on": True},
        "dimming": {"brightness": 50.0},
        "color": {"xy": {"x": 0.5, "y": 0.4}},
        "effects_v2": {"action": {"effect": "no_effect"}},
    }


def test_hue_payload_light_without_effects() -> None:
    body = effects.hue_payload(Look(50, None, 300), "fire", None, [])
    assert body == {"on": {"on": True}, "dimming": {"brightness": 50.0}, "color_temperature": {"mirek": 300}}


def test_supported_effects() -> None:
    assert effects.supported_effects({"effects_v2": {"action": {"effect_values": ["no_effect", "candle"]}}}) == ["no_effect", "candle"]
    assert effects.supported_effects({"effects": {"effect_values": ["no_effect", "fire"]}}) == ["no_effect", "fire"]
    assert effects.supported_effects({}) == []
    assert effects.supported_effects(None) == []


def test_default_table_is_the_same_in_const() -> None:
    from const import DEFAULT_EFFECT_TABLE

    assert DEFAULT_EFFECT_TABLE == effects.DEFAULT_TABLE


def test_light_effects_and_table_rows() -> None:
    assert effects.light_effects(["off", "candle", "None", "candle", "fire", 3, " "]) == ["candle", "fire"]
    assert effects.light_effects(None) == [] and effects.light_effects("candle") == []
    assert len(effects.light_effects([f"e{i}" for i in range(60)])) == 40
    assert effects.table_rows({30: "candle", 10: "sparkle"}) == [{"value": 10, "effect": "sparkle"}, {"value": 30, "effect": "candle"}]
