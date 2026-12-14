"""Templates for Loxone Config (Virtual Outputs / Virtual UDP Inputs). No Home Assistant imports.

Import in Loxone Config: copy the file to the template folder of Loxone Config
(Windows: Documents\\Loxone\\Loxone Config\\Templates\\VirtualOut or …\\VirtualIn) or use
"Virtual Outputs → Predefined devices → Import template".
"""

from __future__ import annotations

from collections.abc import Iterable
from html import escape

MIN_VERSION = "16011106"  # Loxone Config 16.1 – older versions ignore the info element


def _a(value: object) -> str:
    """A quoted, escaped XML attribute value (& < > " ' are escaped)."""
    return '"' + escape(str(value), quote=True) + '"'


def _names(names: Iterable[str]) -> list[str]:
    return sorted(dict.fromkeys(names))


def _out_names(names: Iterable[str], fx_names: Iterable[str]) -> list[str]:
    """Command names of a virtual output: every light, plus ``<name>#fx`` and ``<name>#tempo`` for lights with effects."""
    out = _names(names)
    fx = set(fx_names)
    return [x for name in out for x in ([name, f"{name}#fx", f"{name}#tempo"] if name in fx else [name])]


def virtual_out_http(title: str, base_url: str, webhook_id: str, names: Iterable[str], fx_names: Iterable[str] = ()) -> str:
    """Virtual output (HTTP) with one analog command per mapping: GET /api/webhook/<id>?n=<name>&v=<v>.

    Lights in ``fx_names`` get two more commands (effect and speed). ``#`` is written as ``%23``: in a URL it starts a fragment.
    """
    lines = [
        '<?xml version="1.0" encoding="utf-8"?>',
        f'<VirtualOut Title={_a(title)} Comment="Loxone Light Bridge" Address={_a(base_url.rstrip("/"))} '
        'CmdInit="" CloseAfterSend="true" CmdSep="">',
        f'\t<Info templateType="3" minVersion="{MIN_VERSION}"/>',
    ]
    for name in _out_names(names, fx_names):
        cmd = f"/api/webhook/{webhook_id}?n={name.replace('#', '%23')}&v=<v>"
        lines.append(
            f'\t<VirtualOutCmd Title={_a(name)} Comment="" CmdOnMethod="GET" CmdOn={_a(cmd)} CmdOnHTTP="" CmdOnPost="" '
            'CmdOffMethod="GET" CmdOff="" CmdOffHTTP="" CmdOffPost="" CmdAnswer="" HintText="" Analog="true" Repeat="0" RepeatRate="0"/>'
        )
    lines.append("</VirtualOut>")
    return "\n".join(lines) + "\n"


def virtual_out_udp(title: str, host: str, port: int, prefix: str, names: Iterable[str], fx_names: Iterable[str] = ()) -> str:
    """Virtual output (UDP) with one analog command per mapping: <prefix>;<name>;<v>. Lights in ``fx_names`` also get #fx and #tempo."""
    lines = [
        '<?xml version="1.0" encoding="utf-8"?>',
        f'<VirtualOut Title={_a(title)} Comment="Loxone Light Bridge" Address={_a(f"/dev/udp/{host}/{int(port)}")} '
        'CmdInit="" CloseAfterSend="true" CmdSep="">',
        f'\t<Info templateType="3" minVersion="{MIN_VERSION}"/>',
    ]
    for name in _out_names(names, fx_names):
        cmd = f"{prefix};{name};<v>"
        lines.append(
            f'\t<VirtualOutCmd Title={_a(name)} Comment="" CmdOnMethod="GET" CmdOn={_a(cmd)} CmdOnHTTP="" CmdOnPost="" '
            'CmdOffMethod="GET" CmdOff="" CmdOffHTTP="" CmdOffPost="" CmdAnswer="" HintText="" Analog="true" Repeat="0" RepeatRate="0"/>'
        )
    lines.append("</VirtualOut>")
    return "\n".join(lines) + "\n"


def virtual_in_udp(title: str, port: int, prefix: str, names: Iterable[str], sender: str = "") -> str:
    """Virtual UDP input with one analog command per mapping: command recognition <prefix>;<name>;\\v."""
    lines = [
        '<?xml version="1.0" encoding="utf-8"?>',
        f'<VirtualInUdp Title={_a(title)} Comment="Loxone Light Bridge" Address={_a(sender)} Port="{int(port)}">',
        f'\t<Info templateType="1" minVersion="{MIN_VERSION}"/>',
    ]
    for name in _names(names):
        check = f"{prefix};{name};\\v"
        lines.append(
            f'\t<VirtualInUdpCmd Title={_a(name)} Comment="" Address="" Check={_a(check)} Signed="true" Analog="true" '
            'SourceValLow="0" DestValLow="0" SourceValHigh="100" DestValHigh="100" DefVal="0" '
            'MinVal="-2147483648" MaxVal="2147483647" Unit="&lt;v&gt;" HintText=""/>'
        )
    lines.append("</VirtualInUdp>")
    return "\n".join(lines) + "\n"
