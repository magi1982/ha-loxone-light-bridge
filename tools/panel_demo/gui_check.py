"""Check the Light Bridge page in a real browser: every tab, light/dark, desktop/phone, German/English.

Checks: JavaScript errors, text that runs out of its box, buttons without a name, English words in the German page,
and that every button can be clicked. Saves screenshots to the output folder.

Usage: python3 tools/panel_demo/gui_check.py http://127.0.0.1:8766/ /tmp/gui
"""

from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

from playwright.sync_api import sync_playwright

TABS = ["overview", "lights", "log", "loxone"]
SIZES = {"desktop": (1280, 900), "phone": (390, 844)}
# English words that must not appear in the German page
ENGLISH = ["Overview", "Lights", "Add light", "Search", "Received", "Rejected", "Commands", "Download", "Copy", "Cancel", "Save"]

OVERFLOW_JS = """
() => {
  const root = document.querySelector('loxone-light-bridge-panel').shadowRoot;
  const bad = [];
  root.querySelectorAll('*').forEach(el => {
    if (['INPUT','TEXTAREA','SELECT','svg','path','STYLE','OPTION','OPTGROUP'].includes(el.tagName) || el.closest('svg')) return;
    if (el.classList.contains('tabs') || el.closest('.tabs') || el.classList.contains('filters')) return;
    const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden') return;
    if (cs.textOverflow === 'ellipsis') return;
    if (el.scrollWidth > el.clientWidth + 2 && cs.overflowX !== 'auto' && cs.overflowX !== 'scroll') {
      bad.push(el.tagName + '.' + el.className + ': ' + (el.textContent || '').trim().slice(0, 50));
    }
    const r = el.getBoundingClientRect();
    if (r.width && r.right > window.innerWidth + 1 && !el.closest('.tabs')) {
      bad.push('outside viewport: ' + el.tagName + '.' + el.className);
    }
  });
  root.querySelectorAll('button').forEach(b => {
    if (!(b.textContent.trim() || b.getAttribute('aria-label'))) bad.push('button without name: ' + b.outerHTML.slice(0, 80));
  });
  return bad;
}
"""


def run(base: str, out: Path) -> int:
    out.mkdir(parents=True, exist_ok=True)
    problems: list[str] = []
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        for lang in ("de", "en"):
            for theme in ("light", "dark"):
                for size, (w, h) in SIZES.items():
                    page = browser.new_page(viewport={"width": w, "height": h})
                    errors: list[str] = []
                    page.on("pageerror", lambda e, errors=errors: errors.append(str(e)))
                    page.on("console", lambda m, errors=errors: m.type == "error" and errors.append(m.text))
                    page.goto(f"{base}?lang={lang}&theme={theme}")
                    page.wait_for_timeout(500)
                    for tab in TABS:
                        page.locator(f'loxone-light-bridge-panel >> button[data-v="{tab}"]').first.click()
                        page.wait_for_timeout(350)
                        if tab == "lights":
                            for det in page.locator("loxone-light-bridge-panel >> details summary").all():
                                det.click()
                            page.wait_for_timeout(250)
                        tag = f"{lang}-{theme}-{size}-{tab}"
                        page.screenshot(path=str(out / f"{tag}.png"), full_page=True)
                        for item in page.evaluate(OVERFLOW_JS):
                            problems.append(f"{tag}: {item}")
                        if lang == "de":
                            text = page.evaluate("() => document.querySelector('loxone-light-bridge-panel').shadowRoot.textContent")
                            for word in ENGLISH:
                                if f" {word} " in f" {text} ":
                                    problems.append(f"{tag}: English word in German page: {word}")
                    problems += [f"{lang}-{theme}-{size}: JS error {e}" for e in errors]
                    page.close()
        problems += interactions(browser, base, out)
        browser.close()
    for line in problems:
        print("PROBLEM", line)
    print(f"{len(problems)} problem(s); screenshots in {out}")
    return 1 if problems else 0


def interactions(browser, base: str, out: Path) -> list[str]:
    """Click through the main actions and check that each one calls the right websocket command."""
    problems: list[str] = []
    page = browser.new_page(viewport={"width": 1280, "height": 900})
    errors: list[str] = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(f"{base}?lang=de")
    page.wait_for_timeout(500)
    panel = "loxone-light-bridge-panel >> "

    def calls() -> list[str]:
        return [c["type"].split("/", 1)[1] for c in page.evaluate("() => window.WS_CALLS")]

    def click(sel: str) -> None:
        page.locator(panel + sel).first.click()
        page.wait_for_timeout(300)

    click('button[data-a="test"]')
    click('button[data-a="send"]')
    click('button[data-a="options"]')
    click('button[data-v="lights"]')
    click('button[data-a="add"]')
    page.locator(panel + 'select[data-a="f-ent"]').select_option("light.kitchen_island")
    page.wait_for_timeout(200)
    name = page.locator(panel + 'input[data-a="f-name"]').input_value()
    if name != "kitchen_island":
        problems.append(f"dialog: suggested name {name!r} (expected 'kitchen_island')")
    page.screenshot(path=str(out / "dialog-add.png"))
    page.locator(panel + 'input[data-a="f-name"]').fill("taken")
    click('button[data-a="dlg-save"]')
    if "bereits" not in page.locator(panel + ".dlg").inner_text() and "schon" not in page.locator(panel + ".dlg").inner_text():
        problems.append("dialog: error 'name taken' not shown")
    page.locator(panel + 'input[data-a="f-name"]').fill("kitchen_island")
    click('button[data-a="dlg-save"]')
    if page.locator(panel + ".dlg").count():
        problems.append("dialog: still open after save")
    click('button[data-a="edit"]')
    click('button[data-a="dlg-close"]')
    click('button[data-a="del"]')
    click('button[data-a="del-yes"]')
    page.wait_for_timeout(2000)
    page.locator(panel + 'details[data-a="sug-open"] summary').click()
    page.wait_for_timeout(300)
    click('button[data-a="sug-all"]')
    click('button[data-a="sug-add"]')
    page.locator(panel + 'details[data-a="imp-open"] summary').click()
    page.locator(panel + 'textarea[data-a="imp-text"]').fill('{"mappings": []}')
    click('button[data-a="imp-check"]')
    page.screenshot(path=str(out / "import.png"), full_page=True)
    click('button[data-a="imp-take"]')
    click('button[data-v="log"]')
    click('button[data-a="logf"][data-v="rej"]')
    click('button[data-v="loxone"]')
    page.wait_for_timeout(300)
    click('button[data-a="secret"]')
    click('button[data-a="dl"]')
    want = {"state", "test", "send_state", "suggestions", "light/save", "light/delete", "light/add_many", "import", "templates"}
    missing = want - set(calls())
    if missing:
        problems.append(f"interactions: websocket commands not called: {sorted(missing)}")
    adds = [c for c in page.evaluate("() => window.WS_CALLS") if c["type"].endswith("light/add_many")]
    if adds and {"name": "kitchen", "entity_id": "light.kitchen_island"} not in adds[-1]["items"]:
        problems.append(f"import: unexpected items {json.dumps(adds[-1]['items'])}")
    problems += [f"interactions: JS error {e}" for e in errors]
    page.close()
    return problems


if __name__ == "__main__":
    sys.exit(
        run(
            sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8766/",
            Path(sys.argv[2] if len(sys.argv) > 2 else Path(tempfile.gettempdir()) / "gui"),
        )
    )
