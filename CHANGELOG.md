# Changelog

All notable changes are listed here. Format: [Keep a Changelog](https://keepachangelog.com/), versions: [SemVer](https://semver.org/).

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
