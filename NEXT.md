# NEXT – Loxone Light Bridge

## 0.1.0 – built (2026-12-06), first test at the maintainer's house open
- Transport per direction (UDP / webhook in, UDP out), light mappings as subentries, Loxone formats, feedback throttle, no echo, template export, diagnostics, CI and security like Loxone Logger.

### Test plan 0.1.0 (example names)
1. Install, connect the Miniserver, add 1 Hue light with the same name as in loxHueBridge.
2. Export the templates, import the virtual UDP output and input in Loxone Config. Note if the import works (format is not documented).
3. Test: on/off, dim, RGB, tunable white, transition, "all off", state back in the Loxone app.
4. Test HTTP: switch on *Receive commands over HTTP*, use the HTTP template.
5. Then switch the other lights, stop the loxHueBridge container (keep it until all works).

## 0.2.0 – built (2026-12-06)
- Sidebar page (Overview, Lights, Log, Loxone), suggestions per room, loxHueBridge take-over, test buttons, template downloads, websocket API (admin only), demo + GUI check tools.

## 0.2.0 – original ideas (for reference)
- Own panel in Home Assistant (HA style, light/dark): overview with live tiles, mappings table with search and room filter, test button per light and per transport, live log (light / feedback / rejected), Loxone export with download buttons.
- Setup assistant: suggestions per area (all lights of a room at once, names from the area + light name, ä → ae).
- Import of a loxHueBridge `config.json` (Hue id → HA entity).
- Targets: area and scene, not only lights and light groups.
- Health per transport: messages per minute, errors, unreachable lights.

## 0.3.0 – ideas
- MQTT as optional transport (Loxone MQTT plugin: 16 subscriptions / 16 publishes, broker needed) with a counter "x/16" and a warning.
- Report other entities to Loxone: motion, lux, temperature, battery (warning threshold), buttons and Tap Dial via `event` entities (click, hold, cw/ccw).
- Repairs: "Miniserver sends from another address", "light missing".
- Quality scale (Platinum like Loxone Logger): coverage ≥ 95 %, config flow 100 %, `mypy --strict`, `quality_scale.yaml`.

## 0.4.0 – built (2026-12-11): effects with colour and speed
- `<name>#fx` / `<name>#tempo`, collect window, Hue CLIP v2 `effects_v2` through the connection of the Hue integration, fallback to the effect name.
- Test at the maintainer's house: candle/fire with own colour, speed, zone with lights that cannot do effects, mood change (order of values), effect 0.
- Ideas: show effect and speed in the panel tile; Loxone templates with `#fx` / `#tempo` commands; effect list per light in the Lights tab.

## Open questions
- Verify the Loxone template XML format with a real import.
- Does the MQTT plugin limit messages per day (forum reports, not official)?
- Smart Actor / Lumitech values on virtual outputs: same format? Test with `<v>`.
- License of loxHueBridge: not checked yet (GitHub page was not reachable). No code is copied; README names it as inspiration.
