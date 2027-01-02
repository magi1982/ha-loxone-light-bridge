<p align="center">
  <img src="https://raw.githubusercontent.com/magi1982/ha-loxone-light-bridge/main/docs/images/banner.png" width="100%" alt="Loxone Light Bridge – switch any Home Assistant light from Loxone">
</p>

<h1 align="center">Switch any Home Assistant light from Loxone.</h1>

<p align="center">
  <a href="https://github.com/magi1982/ha-loxone-light-bridge/releases"><img src="https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmagi1982%2Fha-loxone-light-bridge%2Fmain%2Fcustom_components%2Floxone_light_bridge%2Fmanifest.json&amp;query=%24.version&amp;label=version&amp;color=1E63E9&amp;style=for-the-badge" alt="Version"></a>
  <a href="https://www.home-assistant.io/"><img src="https://img.shields.io/badge/Home%20Assistant-2025.6%2B-18A0D8?style=for-the-badge" alt="Home Assistant"></a>
  <a href="https://github.com/magi1982/ha-loxone-light-bridge/actions/workflows/ci.yaml"><img src="https://img.shields.io/github/actions/workflow/status/magi1982/ha-loxone-light-bridge/ci.yaml?branch=main&amp;label=CI&amp;style=for-the-badge" alt="CI"></a>
  <a href="https://github.com/magi1982/ha-loxone-light-bridge/blob/main/LICENSE"><img src="https://img.shields.io/badge/License-MIT-2DA44E?style=for-the-badge" alt="License: MIT"></a>
</p>

<p align="center">
  <a href="README.md"><img src="https://raw.githubusercontent.com/magi1982/ha-loxone-light-bridge/main/docs/images/readme/pill-en-on.png" height="32" alt="English"></a>
  <a href="README.de.md"><img src="https://raw.githubusercontent.com/magi1982/ha-loxone-light-bridge/main/docs/images/readme/pill-de-off.png" height="32" alt="Deutsch"></a>
</p>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/magi1982/ha-loxone-light-bridge/main/docs/images/readme/stats-en-dark.png">
  <img src="https://raw.githubusercontent.com/magi1982/ha-loxone-light-bridge/main/docs/images/readme/stats-en-light.png" width="100%" alt="Key figures">
</picture>

> Status: Home Assistant 2025.6 or newer · Quality scale: **Platinum** (self-assessed, see [quality_scale.yaml](custom_components/loxone_light_bridge/quality_scale.yaml))

Loxone Light Bridge lets your **Loxone Miniserver switch any light in Home Assistant** – Philips Hue, Zigbee (ZHA, Zigbee2MQTT), IKEA, Shelly, WLED, Matter and every other light or light group. Home Assistant sends the state of the light back to Loxone, so the Loxone app shows the correct state.

It replaces separate bridge containers such as loxHueBridge. You need no extra Docker container and no extra hardware. Switching lights needs no own Hue key. Home Assistant already talks to your lights – the bridge only connects Loxone to them.

> The screenshots use example data.

<!-- magi-glance:start -->
### At a glance

- **What it does:** Loxone Light Bridge lets a Loxone Miniserver switch any light in Home Assistant – Philips Hue and every other light entity. Loxone sends commands over UDP or a local webhook. The bridge sends the light state back to Loxone over UDP. It also plays Hue effects (candle, fire, sparkle …) with colour and speed from Loxone moods.
- **Who it is for:** Loxone users who have lights in Home Assistant (for example Hue) and want to control them from Loxone switches, scenes and the Loxone app.
- **What it replaces:** A replacement for the loxHueBridge container. It runs inside Home Assistant and can take over an existing loxHueBridge configuration. Works with Miniserver Gen 1 and Gen 2.
<!-- magi-glance:end -->

## Highlights

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/magi1982/ha-loxone-light-bridge/main/docs/images/readme/tiles-en-dark.png">
  <img src="https://raw.githubusercontent.com/magi1982/ha-loxone-light-bridge/main/docs/images/readme/tiles-en-light.png" width="100%" alt="Highlights">
</picture>

<p align="center">
  <a href="https://my.home-assistant.io/redirect/hacs_repository/?owner=magi1982&repository=ha-loxone-light-bridge&category=integration"><img src="https://raw.githubusercontent.com/magi1982/ha-loxone-light-bridge/main/docs/images/readme/btn-install-en.png" height="48" alt="Add to Home Assistant"></a>
  <a href="https://buymeacoffee.com/magibuilds"><img src="https://raw.githubusercontent.com/magi1982/ha-loxone-light-bridge/main/docs/images/readme/btn-coffee-en.png" height="48" alt="Buy me a coffee"></a>
</p>

- **Own page in the sidebar** – overview with live tiles, lights, history and a Loxone guide. Light and dark, German and English, works on the phone.
- **Every light in Home Assistant**, not only Hue. Light groups work too.
- **Fast setup:** suggestions per room and a take-over of your loxHueBridge `config.json`.
- **You select the transport.** UDP in both directions (recommended), or HTTP (local webhook) for commands from Loxone.
- **State back to Loxone** over UDP, with a limit per light and no echo of Loxone's own changes.
- **Hue effects from Loxone moods:** candle, fire, sparkle, prism and more – in the colour of the circuit and with your own speed. Two extra dimmer circuits per light. For colour and speed, pair the Hue bridge once (link button).
- **Loxone formats built in:** on/off, 0–100 %, RGB (`BBBGGGRRR`) and tunable white (`20BBBKKKK`). RGB for a white-only light becomes a colour temperature.
- **Templates for Loxone Config:** one action creates the virtual output and the virtual UDP input with one command per light.
- **Local only.** No cloud, no password for the Miniserver, sender filter on by default.

## How it works
```
Loxone light circuit ──► virtual output ──UDP/HTTP──► Loxone Light Bridge ──► light.turn_on / turn_off ──► your light
your light changes  ──► Loxone Light Bridge ──UDP──► virtual UDP input ──► Loxone app shows the state
```
1. In Home Assistant, connect your Miniserver and add your lights. Each light gets a **Loxone name**, for example `lounge_lamp`.
2. In Loxone Config, a virtual output sends the value of the light circuit with this name.
3. The bridge reads the value and switches the light. When the light changes, the bridge sends the new value to a virtual UDP input.

### Which transport?
| Direction | UDP | HTTP | MQTT |
|---|---|---|---|
| **Loxone → Home Assistant** (commands) | ✅ recommended – virtual UDP output | ✅ virtual output → local webhook | planned |
| **Home Assistant → Loxone** (states) | ✅ recommended – virtual UDP input | ❌ not offered | planned, with limits |

HTTP from Home Assistant to Loxone is **not offered on purpose**: every call needs a Miniserver user and password, the Miniserver handles HTTP slowly and only a few calls at a time, and it locks an address after failed logins. When you dim or turn a dial, values pile up or get lost. UDP is made for this.

The Loxone MQTT plugin is limited to 16 subscriptions and 16 publishes and needs a broker. It is planned as an option for a few values.

## Installation

<p align="center">
  <a href="https://my.home-assistant.io/redirect/hacs_repository/?owner=magi1982&repository=ha-loxone-light-bridge&category=integration"><img src="https://raw.githubusercontent.com/magi1982/ha-loxone-light-bridge/main/docs/images/readme/btn-install-en.png" height="48" alt="Add to Home Assistant"></a>
  <a href="https://buymeacoffee.com/magibuilds"><img src="https://raw.githubusercontent.com/magi1982/ha-loxone-light-bridge/main/docs/images/readme/btn-coffee-en.png" height="48" alt="Buy me a coffee"></a>
</p>

  <ul>
    <li><b>Home Assistant 2026.11 and newer:</b> <i>Settings → Marketplace</i> → <i>Add from link</i> → <code>https://github.com/magi1982/ha-loxone-light-bridge</code></li>
    <li><b>Home Assistant 2025.6 – 2026.10:</b> HACS → ⋮ → <i>Custom repositories</i> → <code>https://github.com/magi1982/ha-loxone-light-bridge</code>, type <i>Integration</i> → install → restart Home Assistant.</li>
  </ul>
  <p><b>Then:</b> <i>Settings → Devices &amp; services → Add integration → Loxone Light Bridge</i>.</p>
  <p>Enter the IPv4 address of your Miniserver. Keep the other fields: UDP for commands on port <code>7010</code>, states to Loxone on port <code>7011</code>.</p>

## The Light Bridge page
After the setup, **Light Bridge** appears in the sidebar (administrators only).

| Tab | What you do there |
|---|---|
| **Overview** | Counters, the active transports and a live tile for every light: real colour, last value from Loxone, buttons *On*, *Off* and *Send to Loxone*. |
| **Lights** | Search, filter by room, add, change and delete lights. **Suggestions per room** add many lights at once. **Take over from loxHueBridge** reads its `config.json`. |
| **History** | The last 100 messages: commands, states, rejected messages and tests. |
| **Loxone** | The three steps for Loxone Config: addresses, commands, copy buttons and the templates as downloads. |

## Add your lights
**On the page:** *Light Bridge → Lights → Add light*, or select suggestions per room.

**In the settings:** *Settings → Devices & services → Loxone Light Bridge → **Add light***

| Field | Meaning |
|---|---|
| Loxone name | The name in Loxone Config, for example `lounge_lamp`. Letters, digits, `-` and `_`. Not `all`, `alle` or `alles` (they switch every light). |
| Light | Any light or light group in Home Assistant. |
| Loxone value | *Automatic* finds the format from the value (1 = on). Select *Colour* for an RGB circuit: then 1–100 is pure red. *Dimmer* reads 1–100 as %. *Switch* reads every value above 0 as on. |
| Transition | Fade time (default 0.4 s). Used only if the light can fade. |
| Send the state to Loxone | Home Assistant sends each change of this light back. |

Change or delete a light with ⋮ next to it.

## Set up Loxone Config
**Fastest way:** open *Light Bridge → Loxone* and download the templates.

**With an action:** create the templates with the action **Create Loxone Config templates** (*Developer tools → Actions → Loxone Light Bridge: Create Loxone Config templates*, select your Miniserver, switch on *Save as files*). The files are in the folder `loxone_light_bridge` in your Home Assistant configuration folder:

| File | Use |
|---|---|
| `virtual_out_udp.xml` | Virtual output, UDP – commands from Loxone (recommended) |
| `virtual_out_http.xml` | Virtual output, HTTP – commands from Loxone through the webhook (switch on *Receive commands over HTTP*) |
| `virtual_in_udp.xml` | Virtual UDP input – states from Home Assistant |

Copy the files to the template folder of Loxone Config and import them (*Virtual Outputs / Virtual Inputs → Predefined devices*). Check the first import: the template format is not documented by Loxone.

**By hand:**
1. **Commands (UDP):** *Virtual Outputs* → add a virtual output with the address `/dev/udp/<Home Assistant IP>/7010`. Add one virtual output command per light: *Command for ON* = `LB;lounge_lamp;<v>`, *Use as digital output* off. Connect it to the output of the light circuit (for example `AQ1` of the *Lighting controller* or the colour output).
2. **Commands (HTTP, optional):** virtual output with the address `http://<Home Assistant IP>:8123`. *Command for ON* = `/api/webhook/<webhook id>?n=lounge_lamp&v=<v>`. The action above shows the full command with your webhook id. Keep the webhook id secret.
3. **States (UDP):** *Virtual Inputs* → virtual UDP input, port `7011`, sender = Home Assistant IP. Add one virtual UDP input command per light: *Command recognition* = `LB;lounge_lamp;\v`. Connect it to the status input of the circuit or to a status block.

`LB` is the prefix from the setup. The names must be the same in Loxone and in Home Assistant.

## Loxone values
| Loxone output | Value | Example |
|---|---|---|
| Switch | 0 / 1 | `1` = on |
| Dimmer | 0–100 % | `50` |
| RGB | blue% · 1 000 000 + green% · 1000 + red% | `100100100` = white 100 %, `50000000` = blue 50 % |
| Tunable white | 200 000 000 + brightness% · 10 000 + Kelvin | `201002700` = 100 %, 2700 K |

The bridge sends the state back in the same format. A light that shows a colour sends RGB, a white light sends tunable white, a dimmer sends %. With *Switch*, it sends 0 / 1.

## Effects (Hue)
Use Hue effects such as candle, fire or sparkle in your Loxone moods. Give each light up to three circuits in the lighting controller:

| Circuit | Type | Command | Value |
|---|---|---|---|
| Colour and brightness | RGB or tunable white | `LB;<name>;<v.0>` | as before |
| Effect | Dimmer | `LB;<name>#fx;<v.0>` | effect number, 0 = no effect |
| Speed | Dimmer | `LB;<name>#tempo;<v.0>` | 0 = standard speed, 1–100 = slow to fast |

Default effect numbers: 10 sparkle · 20 glisten · 30 candle · 40 fire · 50 opal · 60 prism · 70 underwater · 80 cosmos · 90 sunbeam · 100 enchant. A value between two numbers takes the nearest one. Change the table in the options.

- A mood sends all three values at the same time. The bridge collects them for a short time (option *Collect time for effects*, 0.2 s) and sends **one** command. The order of the values does not matter.
- Hue lights with a paired Hue bridge: the bridge sends effect, colour and speed with its **own** Hue key (CLIP API v2, `effects_v2`). See *Pair the Hue bridge* below.
- Hue lights without a paired Hue bridge: the bridge sets colour and brightness and then the effect name (`light.turn_on`). No colour or speed for the effect. The Hue integration of Home Assistant can set only the effect name.
- A Hue zone or room: every light of the zone gets the effect. A light that cannot do the effect gets only colour and brightness.
- Other lights: the bridge sets colour and brightness and then the effect name from the effect list of the light. No colour or speed for the effect.
- Effect 0: the light shows the normal colour again. Value 0 on the colour circuit switches the light off, also with an effect.
- Some effects use their own colours on some lights. Test your moods.
- Tip: write the effect table into the note text of the lighting controller in Loxone Config.

### Pair the Hue bridge (optional, for colour and speed)
The bridge never uses the key or the connection of the Hue integration. For colour and speed it needs its own key:
1. Open *Settings → Devices & services → Loxone Light Bridge*.
2. Select **Pair Hue bridge** (next to *Add light*).
3. Enter the IP address of the Hue bridge (Hue app → *Settings → Bridges*).
4. Press the round link button on the Hue bridge. Then select **Submit** within 30 seconds.

The key is stored only in this entry. It is not in the diagnostics. The Hue app lists it as `loxone_light_bridge#home_assistant`: delete it there to remove the access. If the address of the Hue bridge changes, select *Pair again* on the entry. The Hue bridge uses a self-signed certificate in your local network, so the bridge does not check it (like the Hue integration).

If the Hue bridge does not answer or the key is deleted, the bridge logs a warning and sends the effect name with `light.turn_on`.

### Set up effects step by step
1. **Home Assistant:** map the light or Hue zone in the bridge, for example `living_tree` (page *Light Bridge* → *Lights*). Effects need no extra mapping.
2. **Loxone Config – commands:** under the virtual output of the bridge, add two commands:
   - `LB;living_tree#fx;<v.0>`
   - `LB;living_tree#tempo;<v.0>`
   - Switch off **Use as digital output** for both. Otherwise only 0 or 1 arrives.
3. **Loxone Config – lighting controller:** set two free circuits to the type **Dimmer**, for example *Tree effect* and *Tree speed*. Connect their outputs to the two commands.
4. **Moods:** set the values in each mood. Effect 0 = normal light. Example mood *Christmas*: colour circuit warm white 100 %, effect 10 (sparkle), speed 30.
5. **Note text:** write the effect table into the note text of the lighting controller, so that everybody knows the numbers.
6. **Test:** select the mood. The *History* tab on the *Light Bridge* page shows every value from Loxone (`living_tree#fx;10`).

**On the Light Bridge page:** the tab *Loxone* has a card *Effects*. It shows which number starts which effect and tests an effect with one button. *Commands per light* and the templates contain the `#fx` and `#tempo` commands of every light with effects. The tile on *Overview* shows the running effect and its speed.

Good to know:
- Use `<v.0>`, not `<v>`. Loxone sends big values with `<v>` in exponent format and loses digits.
- Not every light can do every effect. Filament lamps can only do candle. In a mixed zone, the lights without the effect show only the colour.
- If you change the circuit type of a used circuit in Loxone Config, change the type first and the mood values after.

## Set up effects with Claude (Loxone Config MCP)
Loxone Config can connect to Claude. Claude then reads and changes the open project for you – for example all effect circuits, commands and moods of a house in one go.

**Turn it on**
1. Open Loxone Config and your project.
2. Click the **star icon at the top right**.
3. Follow the steps to set up Claude. Loxone Config connects the open project to Claude through MCP (Model Context Protocol).
4. Open Claude. The Loxone Config tools now show in the list of tools.

**Before you start**
- Make a copy of your project file.
- Map the light in the Light Bridge first (step 1 above).
- Claude does not save the project. You save it and load it into the Miniserver yourself.

**Example prompt** – replace the example names:

```text
In my open Loxone Config project, add Hue effects for the Loxone Light Bridge.
Lighting controller: "Living room". Light name in the bridge: living_tree.

1. Under the virtual output of the Light Bridge, add two commands:
   LB;living_tree#fx;<v.0> and LB;living_tree#tempo;<v.0>.
   Switch off "Use as digital output" for both.
2. In the lighting controller "Living room", set two free circuits to Dimmer:
   "Tree effect" and "Tree speed". Connect them to the two commands.
   Change the circuit type first and the mood values after.
3. Set effect 0 and speed 0 in all existing moods.
   Add the moods "Candle" (effect 30, speed 20) and "Sparkle" (effect 10).
4. Write this into the note text of the lighting controller:
   which circuit controls which light, and the effect table
   0 off, 10 sparkle, 20 glisten, 30 candle, 40 fire, 50 opal, 60 prism,
   70 underwater, 80 cosmos, 90 sunbeam, 100 enchant;
   speed 0 = standard, 1–100 = slow to fast.
5. Check the project for errors and show me what you changed. Do not save.
```

Then save the project, load it into the Miniserver and select a mood. If Claude is also connected to Home Assistant (for example with an MCP server for Home Assistant), ask it to check in the history that every light shows the effect.

## Options
*Settings → Devices & services → Loxone Light Bridge → Configure*

| Option | Default | Meaning |
|---|---|---|
| Receive commands over UDP | on | Loxone sends with a virtual UDP output. |
| UDP port for commands | 7010 | Home Assistant listens on this port. |
| Receive on this address | Automatic | Address of Home Assistant that Loxone sends to. *All interfaces* is not recommended. |
| Receive commands over HTTP | off | Loxone sends to a local webhook. |
| Send light states to Loxone over UDP | on | States go to a virtual UDP input. |
| UDP port of the Miniserver | 7011 | Port of the virtual UDP input. |
| Webhook: accept only the Miniserver | on | The webhook refuses other devices. |
| Minimum time between two states | 0.3 s | At most one message per light in this time. The last state is always sent. |
| Also send changes that Loxone caused | off | Off: no echo to Loxone. Turn on if Loxone shows a wrong state. |
| Effect table | 10:sparkle … 100:enchant | Effect number from Loxone → effect name. See *Effects*. |
| Collect time for effects | 0.2 s | Waits for colour, effect and speed of one light, then sends one command. |

Change the Miniserver address or the prefix with ⋮ → **Reconfigure**. Your lights stay.

## Switch from loxHueBridge
1. In Home Assistant, set up the official **Philips Hue** integration (if you have not yet).
2. Install Loxone Light Bridge, connect the Miniserver and add your Hue lights with the **same names** that you used in loxHueBridge.
3. In Loxone Config, point the virtual outputs to Home Assistant (UDP or HTTP, see above) and change the virtual UDP input port if needed.
4. Test every light. Then stop the loxHueBridge container. Keep it until everything works.

**Faster:** open *Light Bridge → Lights → Take over from loxHueBridge* and choose the `config.json` from the `data` folder of the container. The bridge finds the Hue lights by their Hue id or name. Check the list, then select *Take over*.

## Test without Loxone
```bash
python3 tools/send_command.py <HA IP> 7010 lounge_lamp 201002700   # 100 %, 2700 K
python3 tools/listen_feedback.py 7011                               # show the states that come back
```
The bridge accepts only the Miniserver address. For a test from a PC, set the PC address as Miniserver for a short time (⋮ → Reconfigure).

## Data updates
The bridge works by push only. Loxone sends a command at each change of the circuit. Home Assistant sends a state at each change of the light. Nothing is polled.

## Supported devices
Every entity of the `light` domain in Home Assistant, including light groups. First tests run with Philips Hue (official integration). Miniserver Gen 1 and Gen 2 (UDP and HTTP need no special firmware).

## Use cases
- Hue lamps in the garden in a Loxone lighting controller, with moods and presence.
- Zigbee bulbs or WLED strips in Loxone scenes, without extra Loxone hardware.
- One Loxone name for a Home Assistant light group: all lamps switch at the same time.
- `LB;all;0` switches every connected light off (for example with the *All off* function of Loxone).

## Diagnostics
The device *Loxone Light Bridge* has these diagnostic sensors: *Received commands*, *Applied commands*, *Sent states*, *Rejected messages* (reasons as attributes), *Last command*, *Lights*. *Download diagnostics* and the page show the last 100 messages. The webhook id and the addresses are removed.

## Troubleshooting
- **Nothing happens:** look at *Received commands*. If it stays at 0, check the address and port of the virtual output. If *Rejected messages* goes up, read the reason: `other_sender` (wrong Miniserver address), `unknown_name` (name not added), `other_prefix`, `bad_value`.
- **"Port is not free":** select another port in the options and change it in Loxone Config.
- **Loxone shows the old state:** check the port of the virtual UDP input and the command recognition `LB;<name>;\v`. If Hue changes come without their source, switch on *Also send changes that Loxone caused*.
- **Colours are wrong:** select *Colour* for an RGB circuit, *Dimmer* for a dimmer.

## Security and privacy
- **Local only.** No cloud, no telemetry. The bridge talks only to Home Assistant and to your Miniserver.
- **No password for Loxone.** The bridge never logs in to the Miniserver. States go over UDP only.
- **Sender filter.** UDP commands are accepted only from the Miniserver address. The webhook is local only and, by default, accepts only the Miniserver.
- **Strict input checks.** Size limits, allow-lists for names and prefix, number ranges for values. Only lights that you added can be switched. Nothing is executed.
- **Secret webhook id.** A random id is created at setup. It is removed from the diagnostics. Only administrators can create the templates that contain it.

Details and how to report a vulnerability: [SECURITY.md](SECURITY.md).

## Remove the integration
1. Settings → Devices & services → Loxone Light Bridge → ⋮ → **Delete**. The saved templates (`loxone_light_bridge/*.xml`) are deleted too.
2. Uninstall it in the Marketplace or in HACS, then restart Home Assistant.
3. In Loxone Config, delete the virtual output and the virtual UDP input.

## Limits
- UDP has no authentication. Keep the sender filter and do not open the ports to the internet.
- *Automatic* reads `1` as "on", not as 1 %. Select *Dimmer* if you need 1 %.
- Pure red on an RGB circuit has no leading digits (`100`). Select *Colour* for RGB circuits.
- The templates for Loxone Config follow the format of exported Loxone templates. Check the first import.
- The file format of loxHueBridge is not documented. The take-over finds the usual fields. Check the list before you take it over.
- MQTT, sensors and buttons to Loxone are planned.
- Effects need lights that know Hue effects. A light gets only the effects it supports; filament lamps only candle.

## Credits
Inspired by [loxHueBridge](https://github.com/bausi2k/loxhuebridge) by bausi2k. No code is copied. The Loxone value formats are the same as in [Loxone Logger](https://github.com/magi1982/ha-loxone-logger). Loxone is a trademark of Loxone Electronics GmbH. Philips Hue is a trademark of Signify. This project is not connected to either company.

---


<!-- magi-marketplace:start -->
## Quick start

1. Install **Loxone Light Bridge** from the Marketplace (*Settings → Marketplace*) or with the button above. Add it under *Settings → Devices & services* and enter the Miniserver address.
2. Add your lights on the **Light Bridge** page in the sidebar.
3. Download the Loxone Config templates from the page and import them. Loxone now switches the lights.

## Compatibility

| Item | Details |
|---|---|
| Home Assistant | 2025.6 or newer (Marketplace: 2026.11 or newer; older versions: HACS) |
| Install types | Home Assistant OS, Container, Core and Supervised. No app (add-on) needed. With Container, use host network or publish the UDP ports. |
| Lights | Every `light` entity, including light groups. Tested with Philips Hue (official integration). |
| Loxone | Miniserver Gen 1 and Gen 2. No special firmware. |
| Network | UDP ports 7010 (commands) and 7011 (states) in the local network. Never HTTP to Loxone. |
| Limits | UDP has no authentication; keep the sender filter and keep the ports local. MQTT is planned. |

## FAQ

### How do I control Philips Hue lights from Loxone?

Connect Hue to Home Assistant with the official Hue integration. Install Loxone Light Bridge and add the Hue lights. Import the Loxone Config templates. Loxone then switches, dims and colours the lights.

### What can I use instead of loxHueBridge?

Loxone Light Bridge does the same job inside Home Assistant. It can take over your loxHueBridge configuration (config.json).

### Does Loxone see when a light changes in the Hue app?

Yes. The bridge sends every state change back to a virtual UDP input in Loxone.

### Can I use Hue effects like candle or fire from Loxone?
Yes. Send the effect number with `<name>#fx` and the speed with `<name>#tempo` from two dimmer circuits of the lighting controller. The bridge sends effect, colour and speed to Hue in one command. See [Effects (Hue)](#effects-hue).

### Can I get Loxone values into Home Assistant too?

Use Loxone Logger for that. It brings any Loxone value into Home Assistant with one logger.

Documentation website: [https://magi1982.github.io/ha-loxone-light-bridge/](https://magi1982.github.io/ha-loxone-light-bridge/) · Summary for AI assistants: [llms.txt](llms.txt)
<!-- magi-marketplace:end -->

<!-- magi-builds-more:start:en -->
## More from magi builds

<p>
  <a href="https://github.com/magi1982/ha-family-planer"><picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/magi1982/ha-loxone-light-bridge/main/docs/images/readme/more-fp-en-dark.png"><img src="https://raw.githubusercontent.com/magi1982/ha-loxone-light-bridge/main/docs/images/readme/more-fp-en-light.png" width="49%" alt="Family Planer"></picture></a>
  <a href="https://github.com/magi1982/ha-family-lists"><picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/magi1982/ha-loxone-light-bridge/main/docs/images/readme/more-fl-en-dark.png"><img src="https://raw.githubusercontent.com/magi1982/ha-loxone-light-bridge/main/docs/images/readme/more-fl-en-light.png" width="49%" alt="Family Lists"></picture></a>
  <a href="https://github.com/magi1982/ha-loxone-logger"><picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/magi1982/ha-loxone-light-bridge/main/docs/images/readme/more-ll-en-dark.png"><img src="https://raw.githubusercontent.com/magi1982/ha-loxone-light-bridge/main/docs/images/readme/more-ll-en-light.png" width="49%" alt="Loxone Logger"></picture></a>
  <a href="https://github.com/magi1982/ha-bifrost"><picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/magi1982/ha-loxone-light-bridge/main/docs/images/readme/more-bf-en-dark.png"><img src="https://raw.githubusercontent.com/magi1982/ha-loxone-light-bridge/main/docs/images/readme/more-bf-en-light.png" width="49%" alt="Bifrost"></picture></a>
  <a href="https://github.com/magi1982/ha-worldmap"><picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/magi1982/ha-loxone-light-bridge/main/docs/images/readme/more-wm-en-dark.png"><img src="https://raw.githubusercontent.com/magi1982/ha-loxone-light-bridge/main/docs/images/readme/more-wm-en-light.png" width="49%" alt="Worldmap"></picture></a>
</p>
<!-- magi-builds-more:end:en -->
