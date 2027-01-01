"""Build docs/images/banner.png and banner.de.png from SVG (rsvg-convert). Example data only."""

from __future__ import annotations

import base64
import subprocess  # nosec B404 – fixed command, no user input
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ICON = (ROOT / "tools" / "brand" / "icon.svg").resolve()

TEXT = {
    "en": {
        "kicker": "HOME ASSISTANT INTEGRATION",
        "sub": "Switch any Home Assistant light from Loxone.",
        "pills": ["UDP or HTTP", "State back to Loxone", "Any HA light"],
        "chip": "LB;lounge_lamp;201002700",
        "card": "Lights",
        "rows": [
            ("lounge_lamp", "light.lounge_lamp", "On · 2700 K"),
            ("desk", "light.desk_strip", "RGB 40 %"),
            ("hall", "light.hall_group", "Off"),
        ],
    },
    "de": {
        "kicker": "HOME-ASSISTANT-INTEGRATION",
        "sub": "Jede Lampe in Home Assistant aus Loxone schalten.",
        "pills": ["UDP oder HTTP", "Zustand zurück", "Jede HA-Lampe"],
        "chip": "LB;lounge_leuchte;201002700",
        "card": "Lampen",
        "rows": [
            ("lounge_leuchte", "light.lounge_leuchte", "Ein · 2700 K"),
            ("schreibtisch", "light.desk_strip", "RGB 40 %"),
            ("studio", "light.studio_gruppe", "Aus"),
        ],
    },
}
DOTS = ["#22d3ee", "#ff3b8b", "#a3e635"]
VERSION = "0.3.1"


def _width(text: str, size: int) -> float:
    """Width of bold Liberation Sans text (Pillow), so that no pill runs into the card."""
    from PIL import ImageFont

    font = ImageFont.truetype("LiberationSans-Bold.ttf", size)
    return float(font.getlength(text))


def _icon() -> str:
    return "data:image/svg+xml;base64," + base64.b64encode(ICON.read_bytes()).decode()


def svg(lang: str) -> str:
    t = TEXT[lang]
    pills, x = [], 72
    for i, label in enumerate(t["pills"]):
        w = 48 + _width(label, 17)
        pills.append(
            f'<rect x="{x}" y="318" width="{w:.0f}" height="38" rx="19" fill="#ffffff" fill-opacity="0.08" stroke="#ffffff" stroke-opacity="0.15"/>'
            f'<circle cx="{x + 20}" cy="337" r="5" fill="{DOTS[i]}"/>'
            f'<text x="{x + 34}" y="343" font-size="17" font-weight="700" fill="#e8eefc">{label}</text>'
        )
        x += w + 12
    if x > 700:
        raise SystemExit(f"pills too wide for {lang}: {x:.0f} px")
    rows = []
    for i, (name, entity, state) in enumerate(t["rows"]):
        y = 150 + i * 62
        rows.append(
            f'<rect x="742" y="{y}" width="440" height="50" rx="12" fill="#f4f6fb"/>'
            f'<circle cx="770" cy="{y + 25}" r="12" fill="{DOTS[i]}"/>'
            f'<text x="794" y="{y + 22}" font-size="16" font-weight="700" fill="#1b2130" font-family="Liberation Mono, monospace">{name}</text>'
            f'<text x="794" y="{y + 41}" font-size="13" fill="#5b6475">{entity}</text>'
            f'<text x="1166" y="{y + 31}" font-size="16" font-weight="700" fill="#1e7fe0" text-anchor="end">{state}</text>'
        )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 400" font-family="Liberation Sans, Arial, sans-serif">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0d1330"/><stop offset="1" stop-color="#1b1145"/></linearGradient>
    <radialGradient id="glow" cx="0.75" cy="0.4" r="0.6"><stop offset="0" stop-color="#2f7cff" stop-opacity="0.35"/><stop offset="1" stop-color="#2f7cff" stop-opacity="0"/></radialGradient>
  </defs>
  <rect width="1280" height="400" fill="url(#bg)"/>
  <rect width="1280" height="400" fill="url(#glow)"/>
  <image href="{_icon()}" x="72" y="56" width="92" height="92"/>
  <text x="72" y="196" font-size="17" font-weight="700" letter-spacing="3" fill="#ffd60a">{t["kicker"]}</text>
  <text x="72" y="256" font-size="58" font-weight="700" fill="#ffffff">Loxone <tspan fill="#ffd60a">Light Bridge</tspan></text>
  <text x="72" y="296" font-size="24" fill="#c9d3ea">{t["sub"]}</text>
  {"".join(pills)}
  <text x="72" y="382" font-size="14" font-weight="700" letter-spacing="2" fill="#8c97b3">MAGI BUILDS · v{VERSION}</text>
  <rect x="716" y="70" width="492" height="290" rx="22" fill="#ffffff"/>
  <text x="742" y="112" font-size="14" fill="#5b6475">Loxone Light Bridge</text>
  <text x="742" y="136" font-size="22" font-weight="700" fill="#1b2130">{t["card"]}</text>
  {"".join(rows)}
  <rect x="760" y="24" width="{32 + len(t["chip"]) * 9.1:.0f}" height="30" rx="8" fill="#000" fill-opacity="0.35" stroke="#ffd60a" stroke-opacity="0.5"/>
  <text x="776" y="45" font-size="15" fill="#ffd60a" font-family="Liberation Mono, monospace">{t["chip"]}</text>
</svg>"""


def main() -> None:
    out = ROOT / "docs" / "images"
    out.mkdir(parents=True, exist_ok=True)
    for lang, name in (("en", "banner.png"), ("de", "banner.de.png")):
        src = out / f".{lang}.svg"
        src.write_text(svg(lang), encoding="utf-8")
        subprocess.run(["rsvg-convert", "-w", "1280", str(src), "-o", str(out / name)], check=True)  # noqa: S603, S607  # nosec B603 B607 – fixed command, no user input
        src.unlink()
    sys.stdout.write("banners written\n")


if __name__ == "__main__":
    main()
