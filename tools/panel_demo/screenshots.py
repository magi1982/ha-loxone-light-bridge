"""Screenshots of the page with example data for the README (docs/images). Needs the demo server (serve.py)."""

from __future__ import annotations

import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

OUT = Path(__file__).resolve().parents[2] / "docs" / "images"
SHOTS = [  # (file, tab, theme, width, height)
    ("screenshot-01-overview", "overview", "light", 1200, 760),
    ("screenshot-01-overview-dark", "overview", "dark", 1200, 760),
    ("screenshot-02-lights", "lights", "light", 1200, 900),
    ("screenshot-03-loxone", "loxone", "dark", 1200, 900),
]


def main(base: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        for lang in ("en", "de"):
            for name, tab, theme, w, h in SHOTS:
                page = browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=1.5 if w < 500 else 1)
                page.goto(f"{base}?lang={lang}&theme={theme}")
                page.wait_for_timeout(400)
                page.locator(f'loxone-light-bridge-panel >> button[data-v="{tab}"]').first.click()
                page.wait_for_timeout(400)
                if tab == "lights":
                    page.locator('loxone-light-bridge-panel >> details[data-a="sug-open"] summary').click()
                    page.wait_for_timeout(200)
                suffix = "" if lang == "en" else ".de"
                page.screenshot(path=str(OUT / f"{name}{suffix}.png"))
                page.close()
        browser.close()


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8766/")
