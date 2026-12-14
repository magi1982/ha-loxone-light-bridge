# Spec: Hue effects visible and easy to use in the panel

Size: M · UI: yes · Security relevant: yes (websocket data, Loxone templates)

Goal: The panel shows the running effect of each light, the effect table (value → effect) and the `#fx` / `#tempo` commands. One button tests an effect.

Not in scope: edit the effect table in the panel (stays in the options), test the speed, read effect lists over the Hue CLIP API, change the websocket command `test`, new button/menu/tile types, HTTP to Loxone.

## Acceptance criteria
- K1 `ws state` gives per bridge `effect_table` ([{value, effect}], sorted) and per light `effects` (names from `effect_list` without off/none), `has_effects` (list not empty or Hue light), `effect` (running effect name or null) and `tempo` (last speed value or null). Test in tests_ha.
- K2 Tile: one line "Effect: candle · Speed 40" only while an effect runs. Without effect the tile stays as before.
- K3 Lights tab: lights with effects get one short line "Effects: candle, fire" (visible words, no tooltip-only text). No extra pill: the UX check says rows already have too many pills.
- K4 Loxone tab, "Commands per light": lights with effects get 2 more rows `<prefix>;<name>#fx;<v>` and `…#tempo;<v>`, each with a copy button. No overflow at 390 px.
- K5 `virtual_out_udp` / `virtual_out_http` contain `<name>#fx` and `<name>#tempo` for lights with effects. HTTP writes `#` as `%23`. The input template stays the same. Tests in tests/.
- K6 Loxone tab, new card "Effects": short hint, table value → effect always in `<details>`, text button "Change" (options). Light select (preselected when only one), effect select (starts with "No effect" = 0), exactly one main button "Test effect" → toast for success and failure. No light with effects: hint plus button to the Lights tab.
- K7 Texts in T.en and T.de with the same keys. mock.js has example data (2 lights with effects, 1 running). gui_check.py: 0 problems (DE/EN, light/dark, desktop/phone).
- K8 Version 0.5.0 everywhere, CHANGELOG (EN), README EN+DE 2–3 sentences. pytest, ruff, bandit, mypy green.

## Decisions (defaults, from the plan and the UX check)
- Effect names stay raw (candle, fire), monospace, with one sentence of explanation.
- Test card on the Loxone tab, next to the table. Speed is not tested (the bridge keeps the last speed).
