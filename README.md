<p align="center">
  <img src="https://raw.githubusercontent.com/magi1982/ha-loxone-light-bridge/main/docs/images/banner.png" width="100%" alt="Loxone Light Bridge – switch any Home Assistant light from Loxone">
</p>

# Loxone Light Bridge for Home Assistant

<p align="center">
  <a href="https://github.com/magi1982/ha-loxone-light-bridge/releases"><img src="https://img.shields.io/badge/version-0.2.0-1E63E9" alt="Version"></a>
  <a href="https://www.home-assistant.io/"><img src="https://img.shields.io/badge/Home%20Assistant-2025.6%2B-18A0D8" alt="Home Assistant"></a>
  <a href="https://github.com/magi1982/ha-loxone-light-bridge/actions/workflows/ci.yaml"><img src="https://github.com/magi1982/ha-loxone-light-bridge/actions/workflows/ci.yaml/badge.svg" alt="CI"></a>
  <a href="https://github.com/magi1982/ha-loxone-light-bridge/blob/main/LICENSE"><img src="https://img.shields.io/badge/License-MIT-2DA44E" alt="License: MIT"></a>
  <a href="https://buymeacoffee.com/magibuilds"><img src="https://img.shields.io/badge/Buy%20me%20a%20coffee-%E2%98%95-FFDD00" alt="Buy me a coffee"></a>
</p>

<p align="center">🇬🇧 <b>English</b> · 🇩🇪 <a href="#deutsch">Deutsch</a></p>

> Status: **0.2.0** · Home Assistant 2025.6 or newer

Loxone Light Bridge lets your **Loxone Miniserver switch any light in Home Assistant** – Philips Hue, Zigbee (ZHA, Zigbee2MQTT), IKEA, Shelly, WLED, Matter and every other light or light group. Home Assistant sends the state of the light back to Loxone, so the Loxone app shows the correct state.

It replaces separate bridge containers such as loxHueBridge. You need no extra Docker container, no own Hue token and no extra hardware. Home Assistant already talks to your lights – the bridge only connects Loxone to them.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/magi1982/ha-loxone-light-bridge/main/docs/images/screenshot-01-overview-dark.png">
  <img src="https://raw.githubusercontent.com/magi1982/ha-loxone-light-bridge/main/docs/images/screenshot-01-overview.png" width="100%" alt="Light Bridge page: overview with live tiles">
</picture>

> The screenshots use example data.

## Highlights
- **Own page in the sidebar** – overview with live tiles, lights, log and a Loxone guide. Light and dark, German and English, works on the phone.
- **Every light in Home Assistant**, not only Hue. Light groups work too.
- **Fast setup:** suggestions per room and a take-over of your loxHueBridge `config.json`.
- **You select the transport.** UDP in both directions (recommended), or HTTP (local webhook) for commands from Loxone.
- **State back to Loxone** over UDP, with a limit per light and no echo of Loxone's own changes.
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
| **Loxone → Home Assistant** (commands) | ✅ recommended – virtual UDP output | ✅ virtual output → local webhook | planned (0.3) |
| **Home Assistant → Loxone** (states) | ✅ recommended – virtual UDP input | ❌ not offered | planned (0.3), with limits |

HTTP from Home Assistant to Loxone is **not offered on purpose**: every call needs a Miniserver user and password, the Miniserver handles HTTP slowly and only a few calls at a time, and it locks an address after failed logins. When you dim or turn a dial, values pile up or get lost. UDP is made for this.

The Loxone MQTT plugin is limited to 16 subscriptions and 16 publishes and needs a broker. It is planned as an option for a few values.

## Installation

<table>
  <tr>
    <td width="58%" valign="top">
      <ul>
        <li><b>Home Assistant 2026.11 and newer:</b> <i>Settings → Marketplace</i> → <i>Add from link</i> → <code>https://github.com/magi1982/ha-loxone-light-bridge</code></li>
        <li><b>Home Assistant 2025.6 – 2026.10:</b> HACS → ⋮ → <i>Custom repositories</i> → <code>https://github.com/magi1982/ha-loxone-light-bridge</code>, type <i>Integration</i> → install → restart Home Assistant.</li>
      </ul>
      <p><b>Then:</b> <i>Settings → Devices &amp; services → Add integration → Loxone Light Bridge</i>.</p>
      <p>Enter the IPv4 address of your Miniserver. Keep the other fields: UDP for commands on port <code>7010</code>, states to Loxone on port <code>7011</code>.</p>
    </td>
    <td width="42%" valign="top">
      <b>☕ Buy me a coffee</b>
      <p>Enjoy Loxone Light Bridge? A coffee keeps magi builds going – thank you!</p>
      <p><a href="https://buymeacoffee.com/magibuilds"><img src="https://img.shields.io/badge/Buy%20me%20a%20coffee-%E2%98%95-FFDD00?style=for-the-badge" alt="Buy me a coffee"></a></p>
    </td>
  </tr>
</table>

## The Light Bridge page
After the setup, **Light Bridge** appears in the sidebar (administrators only).

| Tab | What you do there |
|---|---|
| **Overview** | Counters, the active transports and a live tile for every light: real colour, last value from Loxone, buttons *On*, *Off* and *Send to Loxone*. |
| **Lights** | Search, filter by room, add, change and delete lights. **Suggestions per room** add many lights at once. **Take over from loxHueBridge** reads its `config.json`. |
| **Log** | The last 100 messages: commands, states, rejected messages and tests. |
| **Loxone** | The three steps for Loxone Config: addresses, commands, copy buttons and the templates as downloads. |

<table>
  <tr>
    <td width="50%" valign="top"><img src="https://raw.githubusercontent.com/magi1982/ha-loxone-light-bridge/main/docs/images/screenshot-02-lights.png" width="100%" alt="Lights"><br><b>Lights</b><br><sub>Suggestions per room and the take-over from loxHueBridge.</sub></td>
    <td width="50%" valign="top"><img src="https://raw.githubusercontent.com/magi1982/ha-loxone-light-bridge/main/docs/images/screenshot-03-loxone.png" width="100%" alt="Loxone"><br><b>Loxone</b><br><sub>Every address and command for Loxone Config, with downloads.</sub></td>
  </tr>
</table>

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
1. Settings → Devices & services → Loxone Light Bridge → ⋮ → **Delete**.
2. Uninstall it in the Marketplace or in HACS, then restart Home Assistant.
3. In Loxone Config, delete the virtual output and the virtual UDP input.

## Limits
- UDP has no authentication. Keep the sender filter and do not open the ports to the internet.
- *Automatic* reads `1` as "on", not as 1 %. Select *Dimmer* if you need 1 %.
- Pure red on an RGB circuit has no leading digits (`100`). Select *Colour* for RGB circuits.
- The templates for Loxone Config follow the format of exported Loxone templates. Check the first import.
- The file format of loxHueBridge is not documented. The take-over finds the usual fields. Check the list before you take it over.
- MQTT, sensors and buttons to Loxone are planned for 0.3.

## Credits
Inspired by [loxHueBridge](https://github.com/bausi2k/loxhuebridge) by bausi2k. No code is copied. The Loxone value formats are the same as in [Loxone Logger](https://github.com/magi1982/ha-loxone-logger). Loxone is a trademark of Loxone Electronics GmbH. Philips Hue is a trademark of Signify. This project is not connected to either company.

---


<!-- magi-builds-more:start:en -->
## More from magi builds

| Project | What it does |
|---|---|
| [Loxone Logger](https://github.com/magi1982/ha-loxone-logger) | Any Loxone value in Home Assistant through the Loxone UDP logger – no virtual outputs. |
| [Family Planer](https://github.com/magi1982/ha-family-planer) | Chores with fair coins, rewards, calendars, school timetable and pets – the family dashboard for Home Assistant. |
| [Family Lists](https://github.com/magi1982/ha-family-lists) | Every to-do and shopping list, sorted like the aisles of your shop – with an optional secure web page. |
| [Bifrost](https://github.com/magi1982/ha-bifrost) | Local, explainable presence detection: is the house empty? With confidence and reasons. |
| [Worldmap](https://github.com/magi1982/ha-worldmap) | All your trips on one map – from GPS, photos and Google Timeline, with a travel film and postcards. |
<!-- magi-builds-more:end:en -->

<a id="deutsch"></a>

<p align="center">
  <img src="https://raw.githubusercontent.com/magi1982/ha-loxone-light-bridge/main/docs/images/banner.de.png" width="100%" alt="Loxone Light Bridge – jede Lampe in Home Assistant aus Loxone schalten">
</p>

# Loxone Light Bridge für Home Assistant (Deutsch)

<p align="center">🇬🇧 <a href="#loxone-light-bridge-for-home-assistant">English</a> · 🇩🇪 <b>Deutsch</b></p>

> Stand: **0.2.0** · Home Assistant 2025.6 oder neuer

Mit Loxone Light Bridge **schaltet dein Loxone Miniserver jede Lampe in Home Assistant** – Philips Hue, Zigbee (ZHA, Zigbee2MQTT), IKEA, Shelly, WLED, Matter und jede andere Lampe oder Lichtgruppe. Home Assistant sendet den Zustand der Lampe an Loxone zurück. So zeigt die Loxone-App den richtigen Zustand.

Die Integration ersetzt eigene Brücken-Container wie loxHueBridge. Du brauchst keinen zusätzlichen Docker-Container, keinen eigenen Hue-Schlüssel und keine zusätzliche Hardware. Home Assistant spricht schon mit deinen Lampen – die Brücke verbindet nur Loxone damit.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/magi1982/ha-loxone-light-bridge/main/docs/images/screenshot-01-overview-dark.de.png">
  <img src="https://raw.githubusercontent.com/magi1982/ha-loxone-light-bridge/main/docs/images/screenshot-01-overview.de.png" width="100%" alt="Seite Light Bridge: Übersicht mit Live-Kacheln">
</picture>

> Die Screenshots zeigen Beispieldaten.

## Das Wichtigste
- **Eigene Seite in der Seitenleiste** – Übersicht mit Live-Kacheln, Lampen, Protokoll und Loxone-Anleitung. Hell und dunkel, Deutsch und Englisch, auch am Handy.
- **Jede Lampe in Home Assistant**, nicht nur Hue. Lichtgruppen gehen auch.
- **Schnell eingerichtet:** Vorschläge pro Raum und Übernahme deiner loxHueBridge-`config.json`.
- **Du wählst den Weg.** UDP in beide Richtungen (empfohlen) oder HTTP (lokaler Webhook) für Befehle von Loxone.
- **Zustand zurück an Loxone** über UDP, mit Grenze pro Lampe und ohne Echo von Änderungen, die Loxone selbst geschickt hat.
- **Loxone-Formate eingebaut:** Ein/Aus, 0–100 %, RGB (`BBBGGGRRR`) und Tunable White (`20BBBKKKK`). RGB an einer reinen Weiss-Lampe wird zur Farbtemperatur.
- **Vorlagen für Loxone Config:** Eine Aktion erstellt den virtuellen Ausgang und den virtuellen UDP-Eingang mit einem Befehl pro Lampe.
- **Nur lokal.** Keine Cloud, kein Passwort für den Miniserver, Absenderfilter von Anfang an aktiv.

## So funktioniert es
```
Loxone-Lichtkreis ──► virtueller Ausgang ──UDP/HTTP──► Loxone Light Bridge ──► light.turn_on / turn_off ──► deine Lampe
Lampe ändert sich ──► Loxone Light Bridge ──UDP──► virtueller UDP-Eingang ──► Loxone-App zeigt den Zustand
```
1. In Home Assistant verbindest du den Miniserver und fügst deine Lampen hinzu. Jede Lampe bekommt einen **Loxone-Namen**, zum Beispiel `lounge_leuchte`.
2. In Loxone Config sendet ein virtueller Ausgang den Wert des Lichtkreises mit diesem Namen.
3. Die Brücke liest den Wert und schaltet die Lampe. Ändert sich die Lampe, sendet die Brücke den neuen Wert an einen virtuellen UDP-Eingang.

### Welcher Weg?
| Richtung | UDP | HTTP | MQTT |
|---|---|---|---|
| **Loxone → Home Assistant** (Befehle) | ✅ empfohlen – virtueller UDP-Ausgang | ✅ virtueller Ausgang → lokaler Webhook | geplant (0.3) |
| **Home Assistant → Loxone** (Zustände) | ✅ empfohlen – virtueller UDP-Eingang | ❌ nicht angeboten | geplant (0.3), mit Grenzen |

HTTP von Home Assistant an Loxone gibt es **mit Absicht nicht**: Jeder Aufruf braucht einen Benutzer und ein Passwort des Miniservers. Der Miniserver verarbeitet HTTP langsam und nur wenige Aufrufe gleichzeitig. Nach Fehlversuchen sperrt er die Adresse. Beim Dimmen oder Drehen stauen sich Werte oder gehen verloren. UDP ist dafür gemacht.

Das MQTT-Plugin von Loxone ist auf 16 Subscriptions und 16 Publishes begrenzt und braucht einen Broker. Es ist als Option für wenige Werte geplant.

## Installation

<table>
  <tr>
    <td width="58%" valign="top">
      <ul>
        <li><b>Home Assistant 2026.11 und neuer:</b> <i>Einstellungen → Marketplace</i> → <i>Über Link hinzufügen</i> → <code>https://github.com/magi1982/ha-loxone-light-bridge</code></li>
        <li><b>Home Assistant 2025.6 – 2026.10:</b> HACS → ⋮ → <i>Benutzerdefinierte Repositories</i> → <code>https://github.com/magi1982/ha-loxone-light-bridge</code>, Typ <i>Integration</i> → installieren → Home Assistant neu starten.</li>
      </ul>
      <p><b>Danach:</b> <i>Einstellungen → Geräte &amp; Dienste → Integration hinzufügen → Loxone Light Bridge</i>.</p>
      <p>Gib die IPv4-Adresse deines Miniservers ein. Lass die anderen Felder: UDP für Befehle auf Port <code>7010</code>, Zustände an Loxone auf Port <code>7011</code>.</p>
    </td>
    <td width="42%" valign="top">
      <b>☕ Spendier mir einen Kaffee</b>
      <p>Gefällt dir Loxone Light Bridge? Ein Kaffee hält magi builds am Laufen – danke!</p>
      <p><a href="https://buymeacoffee.com/magibuilds"><img src="https://img.shields.io/badge/Buy%20me%20a%20coffee-%E2%98%95-FFDD00?style=for-the-badge" alt="Buy me a coffee"></a></p>
    </td>
  </tr>
</table>

## Die Seite Light Bridge
Nach der Einrichtung erscheint **Light Bridge** in der Seitenleiste (nur für Administratoren).

| Tab | Was du dort machst |
|---|---|
| **Übersicht** | Zähler, die aktiven Wege und eine Live-Kachel pro Lampe: echte Farbe, letzter Wert von Loxone, Knöpfe *Ein*, *Aus* und *An Loxone senden*. |
| **Lampen** | Suchen, nach Raum filtern, Lampen hinzufügen, ändern und löschen. **Vorschläge pro Raum** fügen viele Lampen auf einmal hinzu. **Von loxHueBridge übernehmen** liest ihre `config.json`. |
| **Protokoll** | Die letzten 100 Meldungen: Befehle, Zustände, abgelehnte Meldungen und Tests. |
| **Loxone** | Die drei Schritte für Loxone Config: Adressen, Befehle, Kopier-Knöpfe und die Vorlagen zum Herunterladen. |

<table>
  <tr>
    <td width="50%" valign="top"><img src="https://raw.githubusercontent.com/magi1982/ha-loxone-light-bridge/main/docs/images/screenshot-02-lights.de.png" width="100%" alt="Lampen"><br><b>Lampen</b><br><sub>Vorschläge pro Raum und die Übernahme aus loxHueBridge.</sub></td>
    <td width="50%" valign="top"><img src="https://raw.githubusercontent.com/magi1982/ha-loxone-light-bridge/main/docs/images/screenshot-03-loxone.de.png" width="100%" alt="Loxone"><br><b>Loxone</b><br><sub>Jede Adresse und jeder Befehl für Loxone Config, mit Downloads.</sub></td>
  </tr>
</table>

## Lampen hinzufügen
**Auf der Seite:** *Light Bridge → Lampen → Lampe hinzufügen*, oder Vorschläge pro Raum auswählen.

**In den Einstellungen:** *Einstellungen → Geräte & Dienste → Loxone Light Bridge → **Lampe hinzufügen***

| Feld | Bedeutung |
|---|---|
| Loxone-Name | Der Name in Loxone Config, zum Beispiel `lounge_leuchte`. Buchstaben, Ziffern, `-` und `_`. Nicht `all`, `alle` oder `alles` (die schalten alle Lampen). |
| Lampe | Jede Lampe oder Lichtgruppe in Home Assistant. |
| Loxone-Wert | *Automatisch* erkennt das Format am Wert (1 = ein). Wähle *Farbe* für einen RGB-Kreis: Dann ist 1–100 reines Rot. *Dimmer* liest 1–100 als %. *Schalter* liest jeden Wert über 0 als ein. |
| Übergang | Zeit für das Überblenden (Standard 0,4 s). Nur wenn die Lampe überblenden kann. |
| Zustand an Loxone senden | Home Assistant sendet jede Änderung dieser Lampe zurück. |

Ändern oder löschen kannst du eine Lampe mit ⋮ daneben.

## Loxone Config einrichten
**Am schnellsten:** Öffne *Light Bridge → Loxone* und lade die Vorlagen herunter.

**Mit einer Aktion:** Erstelle die Vorlagen mit der Aktion **Vorlagen für Loxone Config erstellen** (*Entwicklerwerkzeuge → Aktionen → Loxone Light Bridge: Vorlagen für Loxone Config erstellen*, Miniserver wählen, *Als Dateien speichern* einschalten). Die Dateien liegen im Ordner `loxone_light_bridge` im Konfigurationsordner von Home Assistant:

| Datei | Wofür |
|---|---|
| `virtual_out_udp.xml` | Virtueller Ausgang, UDP – Befehle von Loxone (empfohlen) |
| `virtual_out_http.xml` | Virtueller Ausgang, HTTP – Befehle von Loxone über den Webhook (*Befehle über HTTP empfangen* einschalten) |
| `virtual_in_udp.xml` | Virtueller UDP-Eingang – Zustände von Home Assistant |

Kopiere die Dateien in den Vorlagen-Ordner von Loxone Config und importiere sie (*Virtuelle Ausgänge / Virtuelle Eingänge → Vordefinierte Geräte*). Prüfe den ersten Import: Loxone dokumentiert das Vorlagen-Format nicht.

**Von Hand:**
1. **Befehle (UDP):** *Virtuelle Ausgänge* → virtuellen Ausgang mit der Adresse `/dev/udp/<IP von Home Assistant>/7010` anlegen. Pro Lampe einen virtuellen Ausgang Befehl: *Befehl bei EIN* = `LB;lounge_leuchte;<v>`, *Als Digitalausgang verwenden* aus. Mit dem Ausgang des Lichtkreises verbinden (zum Beispiel `AQ1` der *Lichtsteuerung* oder dem Farbausgang).
2. **Befehle (HTTP, optional):** virtueller Ausgang mit der Adresse `http://<IP von Home Assistant>:8123`. *Befehl bei EIN* = `/api/webhook/<Webhook-ID>?n=lounge_leuchte&v=<v>`. Die Aktion oben zeigt den ganzen Befehl mit deiner Webhook-ID. Halte die Webhook-ID geheim.
3. **Zustände (UDP):** *Virtuelle Eingänge* → virtueller UDP-Eingang, Port `7011`, Absender = IP von Home Assistant. Pro Lampe einen virtuellen UDP-Eingang Befehl: *Befehlserkennung* = `LB;lounge_leuchte;\v`. Mit dem Status-Eingang des Kreises oder einem Status-Baustein verbinden.

`LB` ist das Präfix aus der Einrichtung. Die Namen müssen in Loxone und in Home Assistant gleich sein.

## Loxone-Werte
| Loxone-Ausgang | Wert | Beispiel |
|---|---|---|
| Schalter | 0 / 1 | `1` = ein |
| Dimmer | 0–100 % | `50` |
| RGB | Blau% · 1 000 000 + Grün% · 1000 + Rot% | `100100100` = Weiss 100 %, `50000000` = Blau 50 % |
| Tunable White | 200 000 000 + Helligkeit% · 10 000 + Kelvin | `201002700` = 100 %, 2700 K |

Die Brücke sendet den Zustand im selben Format zurück. Eine Lampe mit Farbe sendet RGB, eine Weiss-Lampe sendet Tunable White, ein Dimmer sendet %. Mit *Schalter* sendet sie 0 / 1.

## Optionen
*Einstellungen → Geräte & Dienste → Loxone Light Bridge → Konfigurieren*

| Option | Standard | Bedeutung |
|---|---|---|
| Befehle über UDP empfangen | ein | Loxone sendet mit einem virtuellen UDP-Ausgang. |
| UDP-Port für Befehle | 7010 | Home Assistant hört auf diesem Port. |
| Auf dieser Adresse empfangen | Automatisch | Adresse von Home Assistant, an die Loxone sendet. *Alle Netzwerkkarten* ist nicht empfohlen. |
| Befehle über HTTP empfangen | aus | Loxone sendet an einen lokalen Webhook. |
| Zustand der Lampen über UDP an Loxone senden | ein | Zustände gehen an einen virtuellen UDP-Eingang. |
| UDP-Port des Miniservers | 7011 | Port des virtuellen UDP-Eingangs. |
| Webhook: nur den Miniserver annehmen | ein | Der Webhook lehnt andere Geräte ab. |
| Mindestabstand zwischen zwei Zuständen | 0,3 s | Höchstens eine Meldung pro Lampe in dieser Zeit. Der letzte Zustand kommt immer an. |
| Auch Änderungen senden, die Loxone ausgelöst hat | aus | Aus: kein Echo an Loxone. Einschalten, wenn Loxone einen falschen Zustand zeigt. |

Die Adresse des Miniservers oder das Präfix änderst du mit ⋮ → **Neu konfigurieren**. Deine Lampen bleiben.

## Umstieg von loxHueBridge
1. Richte in Home Assistant die offizielle **Philips-Hue**-Integration ein (falls noch nicht geschehen).
2. Installiere Loxone Light Bridge, verbinde den Miniserver und füge deine Hue-Lampen mit **denselben Namen** wie in loxHueBridge hinzu.
3. Stelle in Loxone Config die virtuellen Ausgänge auf Home Assistant um (UDP oder HTTP, siehe oben) und passe bei Bedarf den Port des virtuellen UDP-Eingangs an.
4. Teste jede Lampe. Stoppe danach den loxHueBridge-Container. Lösche ihn erst, wenn alles läuft.

**Schneller:** Öffne *Light Bridge → Lampen → Von loxHueBridge übernehmen* und wähle die `config.json` aus dem Ordner `data` des Containers. Die Brücke findet die Hue-Lampen über ihre Hue-ID oder ihren Namen. Prüfe die Liste und wähle dann *Übernehmen*.

## Ohne Loxone testen
```bash
python3 tools/send_command.py <HA-IP> 7010 lounge_leuchte 201002700   # 100 %, 2700 K
python3 tools/listen_feedback.py 7011                                # zeigt die Zustände, die zurückkommen
```
Die Brücke nimmt nur die Adresse des Miniservers an. Für einen Test vom PC trägst du kurz die PC-Adresse als Miniserver ein (⋮ → Neu konfigurieren).

## Aktualisierung der Daten
Die Brücke arbeitet nur mit Push. Loxone sendet bei jeder Änderung des Kreises einen Befehl. Home Assistant sendet bei jeder Änderung der Lampe einen Zustand. Nichts wird abgefragt.

## Unterstützte Geräte
Jede Entität der Domäne `light` in Home Assistant, auch Lichtgruppen. Die ersten Tests laufen mit Philips Hue (offizielle Integration). Miniserver Gen 1 und Gen 2 (UDP und HTTP brauchen keine besondere Firmware).

## Anwendungsfälle
- Hue-Lampen im Garten in einer Loxone-Lichtsteuerung, mit Stimmungen und Präsenz.
- Zigbee-Lampen oder WLED-Streifen in Loxone-Szenen, ohne zusätzliche Loxone-Hardware.
- Ein Loxone-Name für eine Lichtgruppe in Home Assistant: Alle Lampen schalten gleichzeitig.
- `LB;alles;0` schaltet alle verbundenen Lampen aus (zum Beispiel mit der *Alles aus*-Funktion von Loxone).

## Diagnose
Das Gerät *Loxone Light Bridge* hat diese Diagnose-Sensoren: *Empfangene Befehle*, *Ausgeführte Befehle*, *Gesendete Zustände*, *Abgelehnte Meldungen* (Gründe als Attribute), *Letzter Befehl*, *Lampen*. *Diagnose herunterladen* und die Seite zeigen die letzten 100 Meldungen. Webhook-ID und Adressen sind entfernt.

## Fehlerbehebung
- **Nichts passiert:** Schau auf *Empfangene Befehle*. Bleibt der Wert bei 0, prüfe Adresse und Port des virtuellen Ausgangs. Steigt *Abgelehnte Meldungen*, lies den Grund: `other_sender` (falsche Miniserver-Adresse), `unknown_name` (Name nicht hinzugefügt), `other_prefix`, `bad_value`.
- **„Port ist nicht frei“:** Wähle in den Optionen einen anderen Port und ändere ihn in Loxone Config.
- **Loxone zeigt den alten Zustand:** Prüfe den Port des virtuellen UDP-Eingangs und die Befehlserkennung `LB;<Name>;\v`. Wenn Hue-Änderungen ohne ihre Quelle ankommen, schalte *Auch Änderungen senden, die Loxone ausgelöst hat* ein.
- **Farben stimmen nicht:** Wähle *Farbe* für einen RGB-Kreis, *Dimmer* für einen Dimmer.

## Sicherheit und Datenschutz
- **Nur lokal.** Keine Cloud, keine Telemetrie. Die Brücke spricht nur mit Home Assistant und deinem Miniserver.
- **Kein Passwort für Loxone.** Die Brücke meldet sich nie am Miniserver an. Zustände gehen nur über UDP.
- **Absenderfilter.** UDP-Befehle kommen nur von der Adresse des Miniservers an. Der Webhook ist nur lokal erreichbar und nimmt standardmässig nur den Miniserver an.
- **Strenge Prüfung der Eingaben.** Grössengrenzen, erlaubte Zeichen für Namen und Präfix, Zahlenbereiche für Werte. Nur Lampen, die du hinzugefügt hast, werden geschaltet. Nichts wird ausgeführt.
- **Geheime Webhook-ID.** Bei der Einrichtung entsteht eine zufällige ID. Sie ist aus der Diagnose entfernt. Nur Administratoren können die Vorlagen erstellen, die sie enthalten.

Details und wie du eine Sicherheitslücke meldest: [SECURITY.md](SECURITY.md).

## Integration entfernen
1. Einstellungen → Geräte & Dienste → Loxone Light Bridge → ⋮ → **Löschen**.
2. Im Marketplace oder in HACS deinstallieren, danach Home Assistant neu starten.
3. In Loxone Config den virtuellen Ausgang und den virtuellen UDP-Eingang löschen.

## Grenzen
- UDP hat keine Anmeldung. Lass den Absenderfilter an und öffne die Ports nicht ins Internet.
- *Automatisch* liest `1` als „ein“, nicht als 1 %. Wähle *Dimmer*, wenn du 1 % brauchst.
- Reines Rot an einem RGB-Kreis hat keine führenden Ziffern (`100`). Wähle *Farbe* für RGB-Kreise.
- Die Vorlagen für Loxone Config folgen dem Format exportierter Loxone-Vorlagen. Prüfe den ersten Import.
- Das Dateiformat von loxHueBridge ist nicht dokumentiert. Die Übernahme findet die üblichen Felder. Prüfe die Liste vor der Übernahme.
- MQTT, Sensoren und Taster an Loxone sind für 0.3 geplant.

## Dank
Inspiriert von [loxHueBridge](https://github.com/bausi2k/loxhuebridge) von bausi2k. Es ist kein Code übernommen. Die Loxone-Wertformate sind dieselben wie im [Loxone Logger](https://github.com/magi1982/ha-loxone-logger). Loxone ist eine Marke der Loxone Electronics GmbH. Philips Hue ist eine Marke von Signify. Dieses Projekt steht mit keiner der beiden Firmen in Verbindung.

<!-- magi-builds-more:start:de -->
## Mehr von magi builds

| Projekt | Was es macht |
|---|---|
| [Loxone Logger](https://github.com/magi1982/ha-loxone-logger) | Jeder Loxone-Wert in Home Assistant über den UDP-Logger von Loxone – ohne virtuelle Ausgänge. |
| [Family Planer](https://github.com/magi1982/ha-family-planer) | Ämtli mit fairen Münzen, Belohnungen, Kalender, Stundenplan und Tierchen – das Familien-Dashboard für Home Assistant. |
| [Family Lists](https://github.com/magi1982/ha-family-lists) | Alle To-do- und Einkaufslisten, sortiert wie die Gänge im Laden – mit optionaler sicherer Webseite. |
| [Bifrost](https://github.com/magi1982/ha-bifrost) | Lokale, erklärbare Anwesenheitserkennung: Ist das Haus leer? Mit Sicherheit und Begründung. |
| [Worldmap](https://github.com/magi1982/ha-worldmap) | Alle Reisen auf einer Karte – aus GPS, Fotos und Google Timeline, mit Reisefilm und Postkarten. |
<!-- magi-builds-more:end:de -->
