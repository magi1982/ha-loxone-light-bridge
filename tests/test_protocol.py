"""Messages, throttle and Loxone Config templates (example names only)."""

import xml.etree.ElementTree as ET  # noqa: N817

from logic import protocol, templates
from logic.protocol import Message, Rejected


def test_parse_datagram_lines_and_prefix():
    out = protocol.parse_datagram(b"LB;Kitchen_Island;100100100\r\nLB;porch;0\nXX;other;1\n", "LB")
    assert out[0] == Message("kitchen_island", "100100100")
    assert out[1] == Message("porch", "0")
    assert out[2].reason == protocol.R_PREFIX


def test_parse_datagram_limits():
    assert protocol.parse_datagram(b"x" * 5000, "LB") == [Rejected(protocol.R_TOO_BIG, "5000 bytes")]
    many = "\n".join(f"LB;l{i};1" for i in range(40)).encode()
    out = protocol.parse_datagram(many, "LB")
    assert len(out) == 33 and out[-1].reason == protocol.R_TOO_BIG


def test_parse_line_rejects():
    assert protocol.parse_line("LB;a;b;c", "LB").reason == protocol.R_FORMAT
    assert protocol.parse_line("LB;bad name;1", "LB").reason == protocol.R_NAME
    assert protocol.parse_line("LB;<script>;1", "LB").reason == protocol.R_NAME
    assert protocol.parse_line("LB;ok;", "LB").reason == protocol.R_VALUE
    assert protocol.parse_line("LB;ok;" + "1" * 17, "LB").reason == protocol.R_VALUE
    assert protocol.parse_line("lb;ok;1", "LB") == Message("ok", "1")  # prefix ignores case
    bad = protocol.parse_line("LB;\x07bell;1", "LB")
    assert "\x07" not in bad.text


def test_parse_webhook_query_and_body():
    assert protocol.parse_webhook({"n": "Desk", "v": "50"}) == [Message("desk", "50")]
    assert protocol.parse_webhook({"name": "desk", "value": "0"}) == [Message("desk", "0")]
    assert protocol.parse_webhook({"n": "bad name", "v": "1"})[0].reason == protocol.R_NAME
    assert protocol.parse_webhook({"n": "desk"})[0].reason == protocol.R_VALUE
    assert protocol.parse_webhook({}, b"desk;50\nhall;0\nbroken\nbad name;1\nok;") == [
        Message("desk", "50"),
        Message("hall", "0"),
        Rejected(protocol.R_FORMAT, "broken"),
        Rejected(protocol.R_NAME, "bad name;1"),
        Rejected(protocol.R_VALUE, "ok;"),
    ]
    assert protocol.parse_webhook({}, b"")[0].reason == protocol.R_FORMAT
    assert protocol.parse_webhook({}, b"x" * 2000)[0].reason == protocol.R_TOO_BIG


def test_check_name():
    assert protocol.check_name(" Studio_Lamp ") == "studio_lamp"
    assert protocol.check_name("a" * 41) is None
    assert protocol.check_name(None) is None
    assert protocol.check_name("ä") is None
    assert protocol.PREFIX_RE.match("LB") and not protocol.PREFIX_RE.match("L;B")


def test_feedback_line():
    assert protocol.feedback_line("LB", "desk", 50) == b"LB;desk;50"


def test_throttle():
    t = protocol.Throttle(0.5)
    assert t.offer("a", 10, 0.0) == 0.0
    assert t.take("a", 0.0) == 10
    assert t.offer("a", 10, 0.1) is None  # same value
    assert t.offer("a", 20, 0.1) == 0.4  # wait for the interval
    assert t.offer("a", 30, 0.2) is None  # already planned, last value wins
    assert t.take("a", 0.5) == 30
    assert t.take("a", 0.6) is None  # nothing pending
    assert t.offer("a", 40, 5.0) == 0.0
    t.pending["a"] = 30  # back to the last sent value before the timer fires
    assert t.take("a", 5.0) is None
    t.forget("a")
    assert t.offer("a", 30, 6.0) == 0.0
    assert protocol.Throttle(-1).interval == 0.0


def _parse(xml):
    return ET.fromstring(xml.split("\n", 1)[1])  # noqa: S314 – our own string


def test_virtual_out_http():
    xml = templates.virtual_out_http("Light Bridge", "http://192.0.2.20:8123/", "abc123", ["desk", "hall", "desk"])
    root = _parse(xml)
    assert root.tag == "VirtualOut" and root.get("Address") == "http://192.0.2.20:8123"
    cmds = root.findall("VirtualOutCmd")
    assert [c.get("Title") for c in cmds] == ["desk", "hall"]
    assert cmds[0].get("CmdOn") == "/api/webhook/abc123?n=desk&v=<v>"
    assert cmds[0].get("Analog") == "true"


def test_virtual_out_udp_and_in_udp():
    out = _parse(templates.virtual_out_udp("Light Bridge", "192.0.2.20", 7010, "LB", ["desk"]))
    assert out.get("Address") == "/dev/udp/192.0.2.20/7010"
    assert out.find("VirtualOutCmd").get("CmdOn") == "LB;desk;<v>"
    inp = _parse(templates.virtual_in_udp("Light Bridge", 7011, "LB", ["desk"], "192.0.2.20"))
    assert inp.tag == "VirtualInUdp" and inp.get("Port") == "7011" and inp.get("Address") == "192.0.2.20"
    assert inp.find("VirtualInUdpCmd").get("Check") == "LB;desk;\\v"


def test_templates_with_effects():
    udp = _parse(templates.virtual_out_udp("Light Bridge", "192.0.2.20", 7010, "LB", ["hall", "desk"], ["desk"]))
    assert [c.get("CmdOn") for c in udp.findall("VirtualOutCmd")] == ["LB;desk;<v>", "LB;desk#fx;<v>", "LB;desk#tempo;<v>", "LB;hall;<v>"]
    http = _parse(templates.virtual_out_http("Light Bridge", "http://h", "abc", ["desk"], ["desk", "unknown"]))
    cmds = [c.get("CmdOn") for c in http.findall("VirtualOutCmd")]
    assert cmds == ["/api/webhook/abc?n=desk&v=<v>", "/api/webhook/abc?n=desk%23fx&v=<v>", "/api/webhook/abc?n=desk%23tempo&v=<v>"]
    assert protocol.parse_webhook({"n": "desk#fx", "v": "30"})[0].name == "desk#fx"  # %23 arrives decoded


def test_templates_escape_quotes():
    xml = templates.virtual_out_http('A "B" <C>', "http://h", "id", [])
    assert _parse(xml).get("Title") == 'A "B" <C>'


def test_tools():
    import listen_feedback
    import send_command

    assert send_command.line("LB", "desk", "50") == b"LB;desk;50"
    assert "LightValue(on=True, brightness=50" in listen_feedback.describe(b"LB;desk;50")
    assert "unknown format" in listen_feedback.describe(b"nonsense")
    assert "no light value" in listen_feedback.describe(b"LB;desk;abc")
