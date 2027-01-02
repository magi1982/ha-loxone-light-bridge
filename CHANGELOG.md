# Changelog

All notable changes are listed here. Format: [Keep a Changelog](https://keepachangelog.com/), versions: [SemVer](https://semver.org/).

## [Unreleased]

## [0.6.2] – 2027-01-01
### Privacy
- **Clean removal:** when you delete the integration, it also deletes the saved Loxone Config templates. They hold the names of your lights and the webhook id.
### Security
- Fixed versions for all test tools. SECURITY.md names the optional Hue bridge.

## [0.6.1] – 2026-12-20
### Changed
- **Release as a zip file:** each release now has `loxone_light_bridge.zip`. HACS and the Marketplace install this file (`zip_release` in `hacs.json`). GitHub counts the downloads, so the maintainer can see how often the integration is installed.
### Security
- The release zip gets a signed build provenance (GitHub attestation).

## [0.6.0] – 2026-12-14
### Changed
- **Own pairing with the Hue bridge** (HACS review): the bridge no longer uses the connection or the key of the Home Assistant Hue integration. For effects with colour and speed, pair the Hue bridge once: *Loxone Light Bridge → Pair Hue bridge*, press the link button, select *Submit*. The key stays in this entry and is not in the diagnostics.
- **Without a paired Hue bridge**, Hue lights get colour, brightness and the effect name over `light.turn_on` (no colour or speed for the effect). Before 0.6.0 this worked without pairing: pair the Hue bridge once after the update to keep colour and speed.
- Errors of the Hue bridge are logged as warnings. The bridge then falls back to `light.turn_on`.
### Privacy
- **Diagnostics** no longer contain light names, entity IDs or Loxone lines. They show only counts and settings.
### Security
- The action `export_loxone_templates` is registered as an admin service (admins, automations and scripts).
### Removed
- `hue_direct.py` (used the internal `runtime_data` of the Hue integration).
### Tests
- Pairing (link button, wrong address, other device, same bridge twice, pair again), effects over the own key, rooms and zones, fallback when the key is not accepted.

## [0.5.1] – 2026-12-14
### Changed
- **Shared design of all apps:** a 3 px accent line (violet, magenta, orange, teal) under the page header.
- The tab *Log* is now *History* (German: *Verlauf*), like in Home Assistant.
- **Lights tab:** each light shows at most 2 labels (Loxone name and kind). Area, transition, state feedback, effects and the entity ID are under *Details*.
- **Phone:** up to 870 px the tabs are a bar at the bottom.

## [0.5.0] – 2026-12-14
### Added
- **Effects in the page:** a new card *Effects* on the Loxone tab shows which number starts which effect and tests an effect with one button.
- The light tile shows the running effect and its speed. The Lights tab shows the effects each light knows.
- *Commands per light* and the Loxone templates (UDP and HTTP output) now contain `<name>#fx` and `<name>#tempo` for lights with effects. The HTTP template writes `#` as `%23`.
### Changed
- Light mode: darker accent colours for text, so that it is easy to read (contrast 4.5:1).
- Tile buttons: "Send to Loxone" instead of "Loxone"; "On" without icon, like "Off". Short label "To Loxone" for the sent counter.
- Example address in the setup dialog is now a documentation address (192.0.2.10).
### Security
- The new state fields are read only and need an administrator, like all commands of the page. No new command, no new port.
### Tests
- Effect data in the websocket state, effect commands in both templates, `%23` in the HTTP template.
### Docs
- README (English and German): effects step by step, a new section *Set up effects with Claude (Loxone Config MCP)* with an example prompt, a highlight, a limit and an FAQ entry.
- `llms.txt`: effects and the Claude setup.

## [0.4.1] – 2026-12-11
### Fixed
- The test command of the page and the websocket API now accept effect and speed names (`<name>#fx`, `<name>#tempo`).

## [0.4.0] – 2026-12-11
### Added
- **Effects with colour and speed (Hue):** send `<name>#fx` (effect number) and `<name>#tempo` (speed) from two more dimmer circuits of the Loxone lighting controller. Moods can now hold an effect, its colour and its speed.
- The bridge collects colour, effect and speed of one light for a short time and sends one command. The order of the values from Loxone does not matter.
- Hue lights, rooms and zones get one CLIP v2 request per light with `effects_v2` (effect, colour, speed). The bridge uses the connection of the Home Assistant Hue integration (no own key). Lights that cannot do the effect get only colour and brightness.
- Other lights: colour, brightness and the effect name from their effect list.
- Options: *Effect table* (effect number → effect name) and *Collect time for effects*.
### Security
- Effect and speed names are checked (only `#fx`, `#effect`, `#tempo`, `#speed`). The effect table accepts numbers 1–100 and lower-case effect names only. No new network port, no new secret.
### Tests
- Effect table, nearest effect, speed, colour maths, Hue request body, channel names; collect window, Hue request, fallback, off wins.

## [0.3.1] – 2026-12-06
### Changed
- **Marketplace ready:** `categories` in `manifest.json`; the HACS check now runs without `ignore` (brands, topics and description are set).
### Docs
- README (English and German): "At a glance" (what it does, who it is for, what it replaces), quick start, compatibility and FAQ.
- **`llms.txt`:** a short summary for AI assistants. A documentation website on GitHub Pages (English and German) is built from the README.
- Issue templates for bugs and ideas, `CONTRIBUTING.md`.
### Tests
- Version, changelog, Marketplace rules and the new findability files are checked.

## [0.3.0] – 2026-12-06
### Changed
- **Quality scale Platinum (self-assessed):** strict typing of the whole integration (`mypy --strict`), more than 95 % test coverage inside Home Assistant and 100 % for the setup dialog. The CI checks all three on every change. See `quality_scale.yaml`.
### Tests
- Setup dialog: a listen address that does not exist, a reserved receive port, no address for the listen choice, a wrong prefix when you reconfigure, and the port check itself.

## [0.2.0] – 2026-12-06
### Added
- **Own page in the sidebar: "Light Bridge"** (administrators only). Same look as Bifrost: Home Assistant colours, light and dark mode with neon accents, German or English (from Home Assistant). Works on the phone.
  - **Overview:** counters (lights, received, applied, sent to Loxone, rejected), the active transports at a glance, and a live tile for every light with its real colour, the last value from Loxone and buttons *On*, *Off* and *Send to Loxone*.
  - **Lights:** search, filter by room, add, change and delete lights in a dialog (the Loxone name is suggested from the room and the light name).
  - **Suggestions per room:** every light that is not connected yet, with a suggested name. Select and add many lights at once.
  - **Take over from loxHueBridge:** choose or paste its `config.json`. The bridge finds the Hue lights by their Hue id or name and shows the result first. Nothing is saved before you confirm.
  - **Log:** the last 100 messages (commands, states, rejected, tests) with filters.
  - **Loxone:** the three steps for Loxone Config with addresses, commands, copy buttons and downloads of the templates. The webhook id is hidden until you show it.
- Websocket API for the page (administrators only): state, suggestions, add/change/delete lights, add many, test, send state, import, templates.
- Tools: `tools/panel_demo/serve.py` (demo page with example data) and `tools/panel_demo/gui_check.py` (checks every tab in light/dark, desktop/phone, German/English: no text overflow, every button works, no JavaScript errors).
### Changed
- The setup dialog and the page use the same checks for a light (`logic/mapping.py`).
- Many changes at once (for example 10 suggestions) restart the bridge only once.
- The log keeps the last 100 messages (before: 30).
### Security
- Every websocket command checks its input with a schema and is for administrators only (a test checks this). The page loads no external files.

## [0.1.0] – 2026-12-06
### Added
- First test version. Loxone switches any Home Assistant light or light group: Philips Hue, Zigbee, Shelly, WLED, Matter and more.
- **Transport per direction:** commands from Loxone over UDP (virtual UDP output, recommended) and/or HTTP (local webhook, off by default). States back to Loxone over UDP (virtual UDP input). HTTP to Loxone is not offered on purpose.
- **Lights as config subentries:** *Add light* with Loxone name, light, value kind (automatic, switch, dimmer, colour), transition and "send the state to Loxone".
- Loxone value formats: on/off, 0–100 %, RGB (`BBBGGGRRR`), tunable white (`20BBBKKKK`). RGB on a white-only light becomes a colour temperature; tunable white on an RGB-only light becomes a colour.
- Reserved names `all` / `alle` / `alles` switch every mapped light.
- Feedback limit per light (option, default 0.3 s, last state always sent) and no echo of changes that Loxone caused (option).
- Action **Create Loxone Config templates** (administrators only): virtual output (HTTP and UDP) and virtual UDP input with one command per light, optionally saved as files.
- Diagnostic sensors (received, applied, sent, rejected with reasons, last command, lights) and diagnostics download (webhook id and addresses redacted).
- Setup, options and reconfigure dialogs in English and German, every field with a description.
- Tools: `tools/send_command.py` (send a command like Loxone), `tools/listen_feedback.py` (show the states that come back).
### Security
- UDP commands only from the Miniserver address; receiver on the main address of Home Assistant by default.
- Webhook: random id, local only, accepts only the Miniserver by default, size limit.
- Strict input checks: size and line limits, allow-lists for names and prefix, value ranges. Only mapped lights can be switched.
- CI: ruff, pytest, bandit, hassfest, HACS check, gitleaks secret scan; Dependabot for GitHub Actions.
