# Loxone Light Bridge – working notes for Claude

Home Assistant custom integration (`loxone_light_bridge`). Loxone switches any Home Assistant light (commands over UDP or a local webhook); the bridge sends the light state back to a Loxone virtual UDP input. Replaces loxHueBridge-style containers.

## Working rules (from the maintainer)
- Answer in **German**. Changelog and release notes in English; README in English **and** German.
- Ideas go to `NEXT.md` first; write code only after the maintainer says "mach es".
- Simple language (ASD-STE100) for answers, UI texts, README and changelog: short sentences, active voice, imperative for instructions.
- Every update: security check (input validation, permissions, no secrets, bandit), tests for new logic, all tests green, then show a checklist (Security, Tests, Privacy, Best practices, Docs).
- **Privacy:** never put real names, family data, addresses, room names of the maintainer's house or real Loxone lines into code, tests, docs or commits – use example data. Private context belongs in `CLAUDE.local.md` (git-ignored).
- Ask before every push, release or before the repository goes public.
- Every new function: check if it should be an option with a description.
- UI: Home Assistant look, light and dark. Mockups as HTML files. New repos get an own logo (Bifrost style, `tools/brand`).
- Bump the version in `manifest.json`, `const.py` and `pyproject.toml` together and add a `CHANGELOG.md` entry (a test checks this). The README banner (`docs/images/banner*.png`, design E «Aurora Bento») has no version number: do not regenerate it when the version changes. Never run `tools/banner/make_banner.py` – it is the old design and overwrites the banner. Make a new banner only when the maintainer asks (design scripts live outside this repo).
- Release (only after the maintainer agrees): Actions → Release → Run workflow on `main`. `.github/workflows/release.yaml` takes the version from `manifest.json` and the notes from `CHANGELOG.md`.
- Decision 2026-12-06: transport per direction. Loxone → HA: UDP (default) and/or HTTP webhook. HA → Loxone: UDP only (MQTT planned). **Never HTTP to Loxone** (a test checks this).

## Commands
```bash
pytest -q                                   # pure logic + repo checks
pytest -q tests tests_ha                    # with pytest-homeassistant-custom-component (CI job "ha")
ruff check . && ruff format --check .
bandit -q -r custom_components tools -c pyproject.toml
python3 tools/send_command.py <ha-ip> 7010 desk 50      # send a command like Loxone
python3 tools/listen_feedback.py 7011                   # show the states that come back
python3 tools/panel_demo/serve.py 8766                  # the page with example data: http://127.0.0.1:8766/?lang=de&theme=dark
python3 tools/panel_demo/gui_check.py http://127.0.0.1:8766/   # every tab: light/dark, desktop/phone, DE/EN, overflow, buttons, JS errors
python3 tools/panel_demo/screenshots.py                 # README screenshots (example data only)
```

## Architecture (custom_components/loxone_light_bridge)
- `logic/` – pure Python, no Home Assistant imports, fully tested:
  `codec.py` (Loxone value ↔ light command / state, RGB ↔ Kelvin), `protocol.py` (UDP lines, webhook, throttle, feedback line),
  `templates.py` (Loxone Config XML), `net.py` (receiver address, from Loxone Logger).
- `bridge.py` – UDP receiver (sender filter), webhook, light actions with own contexts, state listener, throttled UDP feedback, stats.
- `config_flow.py` – setup (Miniserver, prefix, transport), reconfigure, options, light mappings as config subentries (`light`).
- `__init__.py` – entry setup (debounced reload), action `export_loxone_templates` (admin only). `sensor.py` – diagnostic sensors. `diagnostics.py`.
- `logic/mapping.py` (checks for one light, used by the dialog and the page), `logic/naming.py` (Loxone names, suggestions per area), `logic/importer.py` (loxHueBridge config.json).
- `websocket.py` – API of the page, every command `require_admin` + voluptuous schema (a test checks this). `panel.py` – sidebar page (static path + panel_custom, admin only).
- `frontend/panel.js` – the whole page (plain web component, no build, no external files). Texts in `T.en` / `T.de` (same keys – a test checks this). Every UI change: run `gui_check.py`, look at light/dark/phone.

## Agent team (plugin `agenten-team`, repo `magi1982/claude-agents`)
- General rules, UX rules, shared HA design and security come from the plugin. This file wins where it is stricter.
- When the maintainer says "**mach es**": run skill `agenten-team:mach-es` (plan → build on a `claude/…` branch → UX → tester → security → review → reflect → report). Ask before push.
- If the plugin is not loaded: do the same steps with the built-in subagents and say so in the report.
- German texts: Swiss spelling, "ss", never the sharp s (pre-commit hook `no-sharp-s`).
- Specs of features go to `specs/<name>.md`. Demo page port: **8766** (`tools/panel_demo/serve.py`).
- Local hooks: `pip install pre-commit && pre-commit install` (gitleaks, ruff, YAML/JSON, sharp s).
