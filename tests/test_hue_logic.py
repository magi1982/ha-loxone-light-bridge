"""Own pairing with a Hue bridge: address check, pairing answer, rooms and zones (example data only)."""

from __future__ import annotations

import pytest

from custom_components.loxone_light_bridge.logic import hue

KEY = "AbCdEfGhIjKlMnOpQrStUvWxYz0123456789-_ab"
L1 = "11111111-1111-4111-8111-111111111111"
L2 = "22222222-2222-4222-8222-222222222222"
DEV = "33333333-3333-4333-8333-333333333333"


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("192.168.1.20", "192.168.1.20"),
        (" 192.0.2.30 ", "192.0.2.30"),
        ("Hue-Bridge.local", "hue-bridge.local"),
        ("", None),
        ("127.0.0.1", None),
        ("0.0.0.0", None),
        ("224.0.0.1", None),
        ("::1", None),
        ("999.1.1.1", None),
        ("http://192.0.2.30", None),
        ("bridge/../x", None),
        ("a" * 300, None),
    ],
)
def test_check_host(value: str, expected: str | None) -> None:
    assert hue.check_host(value) == expected


def test_pair_answers() -> None:
    assert hue.pair_body() == {"devicetype": "loxone_light_bridge#home_assistant", "generateclientkey": True}
    assert hue.parse_pair([{"success": {"username": KEY, "clientkey": "x"}}]) == KEY
    with pytest.raises(hue.PairError) as err:
        hue.parse_pair([{"error": {"type": 101, "description": "link button not pressed"}}])
    assert err.value.reason == "link_not_pressed"
    for bad in (None, [], [{"error": {"type": 7}}], [{"success": {"username": "short"}}], [{"success": {"username": "a b;c" * 10}}], "x"):
        with pytest.raises(hue.PairError) as err:
            hue.parse_pair(bad)
        assert err.value.reason == "bad_answer"


def test_bridge_id() -> None:
    assert hue.parse_bridge_id({"bridgeid": "001788FFFE123456"}) == "001788fffe123456"
    for bad in (None, {}, {"bridgeid": "nope"}, {"bridgeid": "001788FFFE12345G"}):
        with pytest.raises(hue.PairError):
            hue.parse_bridge_id(bad)


def test_rooms_zones_and_devices() -> None:
    assert hue.resources({"errors": [], "data": [{"id": L1}, "junk"]}) == [{"id": L1}]
    assert hue.resources(None) == [] and hue.resources({"data": "x"}) == []
    assert hue.owner({"owner": {"rid": L1, "rtype": "zone"}}) == ("zone", L1)
    assert hue.owner({"owner": {"rid": L1, "rtype": "device"}}) is None
    assert hue.owner({}) is None
    zone = {"children": [{"rid": L1, "rtype": "light"}, {"rid": DEV, "rtype": "device"}, {"rid": "<x>", "rtype": "light"}, "junk"]}
    assert hue.children(zone) == ([L1], [DEV])
    device = {"services": [{"rid": L2, "rtype": "light"}, {"rid": L1, "rtype": "zigbee_connectivity"}, {"rid": "bad id", "rtype": "light"}]}
    assert hue.device_lights(device) == [L2]
