<p align="center">
  <img src="https://raw.githubusercontent.com/magi1982/ha-loxone-light-bridge/main/docs/images/banner.de.png" width="100%" alt="Loxone Light Bridge – jede Lampe in Home Assistant aus Loxone schalten">
</p>

<h1 align="center">Jede Lampe in Home Assistant aus Loxone schalten.</h1>

<p align="center">
  <a href="https://github.com/magi1982/ha-loxone-light-bridge/releases"><img src="https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmagi1982%2Fha-loxone-light-bridge%2Fmain%2Fcustom_components%2Floxone_light_bridge%2Fmanifest.json&amp;query=%24.version&amp;label=version&amp;color=1E63E9&amp;style=for-the-badge" alt="Version"></a>
  <a href="https://www.home-assistant.io/"><img src="https://img.shields.io/badge/Home%20Assistant-2025.6%2B-18A0D8?style=for-the-badge" alt="Home Assistant"></a>
  <a href="https://github.com/magi1982/ha-loxone-light-bridge/actions/workflows/ci.yaml"><img src="https://img.shields.io/github/actions/workflow/status/magi1982/ha-loxone-light-bridge/ci.yaml?branch=main&amp;label=CI&amp;style=for-the-badge" alt="CI"></a>
  <a href="https://github.com/magi1982/ha-loxone-light-bridge/blob/main/LICENSE"><img src="https://img.shields.io/badge/License-MIT-2DA44E?style=for-the-badge" alt="License: MIT"></a>
</p>

<p align="center">
  <a href="README.md"><img src="https://raw.githubusercontent.com/magi1982/ha-loxone-light-bridge/main/docs/images/readme/pill-en-off.png" height="32" alt="English"></a>
  <a href="README.de.md"><img src="https://raw.githubusercontent.com/magi1982/ha-loxone-light-bridge/main/docs/images/readme/pill-de-on.png" height="32" alt="Deutsch"></a>
</p>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/magi1982/ha-loxone-light-bridge/main/docs/images/readme/stats-de-dark.png">
  <img src="https://raw.githubusercontent.com/magi1982/ha-loxone-light-bridge/main/docs/images/readme/stats-de-light.png" width="100%" alt="Zahlen">
</picture>

> Stand: Home Assistant 2025.6 oder neuer · Qualitätsstufe: **Platinum** (Selbsteinschätzung, siehe [quality_scale.yaml](custom_components/loxone_light_bridge/quality_scale.yaml))

Mit Loxone Light Bridge **schaltet dein Loxone Miniserver jede Lampe in Home Assistant** – Philips Hue, Zigbee (ZHA, Zigbee2MQTT), IKEA, Shelly, WLED, Matter und jede andere Lampe oder Lichtgruppe. Home Assistant sendet den Zustand der Lampe an Loxone zurück. So zeigt die Loxone-App den richtigen Zustand.

Die Integration ersetzt eigene Brücken-Container wie loxHueBridge. Du brauchst keinen zusätzlichen Docker-Container und keine zusätzliche Hardware. Zum Schalten brauchst du keinen eigenen Hue-Schlüssel. Home Assistant spricht schon mit deinen Lampen – die Brücke verbindet nur Loxone damit.

> Die Screenshots zeigen Beispieldaten.

<!-- magi-glance:start -->
### Auf einen Blick

- **Was es macht:** Loxone Light Bridge lässt einen Loxone Miniserver jede Lampe in Home Assistant schalten – Philips Hue und jede andere Licht-Entität. Loxone sendet Befehle über UDP oder einen lokalen Webhook. Die Bridge sendet den Zustand per UDP an Loxone zurück. Sie spielt auch Hue-Effekte (Kerze, Feuer, Funkeln …) mit Farbe und Tempo aus Loxone-Stimmungen ab.
- **Für wen:** Loxone-Nutzer mit Lampen in Home Assistant (zum Beispiel Hue), die diese mit Loxone-Tastern, Szenen und der Loxone-App steuern wollen.
- **Was es ersetzt:** Ein Ersatz für den loxHueBridge-Container. Läuft in Home Assistant und kann eine bestehende loxHueBridge-Konfiguration übernehmen. Funktioniert mit Miniserver Gen 1 und Gen 2.
<!-- magi-glance:end -->

## Das Wichtigste

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/magi1982/ha-loxone-light-bridge/main/docs/images/readme/tiles-de-dark.png">
  <img src="https://raw.githubusercontent.com/magi1982/ha-loxone-light-bridge/main/docs/images/readme/tiles-de-light.png" width="100%" alt="Das Wichtigste">
</picture>

<p align="center">
  <a href="https://my.home-assistant.io/redirect/hacs_repository/?owner=magi1982&repository=ha-loxone-light-bridge&category=integration"><img src="https://raw.githubusercontent.com/magi1982/ha-loxone-light-bridge/main/docs/images/readme/btn-install-de.png" height="48" alt="Zu Home Assistant hinzufügen"></a>
  <a href="https://buymeacoffee.com/magibuilds"><img src="https://raw.githubusercontent.com/magi1982/ha-loxone-light-bridge/main/docs/images/readme/btn-coffee-de.png" height="48" alt="Kaffee spendieren"></a>
</p>

- **Eigene Seite in der Seitenleiste** – Übersicht mit Live-Kacheln, Lampen, Verlauf und Loxone-Anleitung. Hell und dunkel, Deutsch und Englisch, auch am Handy.
- **Jede Lampe in Home Assistant**, nicht nur Hue. Lichtgruppen gehen auch.
- **Schnell eingerichtet:** Vorschläge pro Raum und Übernahme deiner loxHueBridge-`config.json`.
- **Du wählst den Weg.** UDP in beide Richtungen (empfohlen) oder HTTP (lokaler Webhook) für Befehle von Loxone.
- **Zustand zurück an Loxone** über UDP, mit Grenze pro Lampe und ohne Echo von Änderungen, die Loxone selbst geschickt hat.
- **Hue-Effekte aus Loxone-Stimmungen:** Kerze, Feuer, Funkeln, Prisma und mehr – in der Farbe des Kreises und mit eigenem Tempo. Zwei zusätzliche Dimmer-Kreise pro Lampe. Für Farbe und Tempo koppelst du die Hue Bridge einmal (Link-Knopf).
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
| **Loxone → Home Assistant** (Befehle) | ✅ empfohlen – virtueller UDP-Ausgang | ✅ virtueller Ausgang → lokaler Webhook | geplant |
| **Home Assistant → Loxone** (Zustände) | ✅ empfohlen – virtueller UDP-Eingang | ❌ nicht angeboten | geplant, mit Grenzen |

HTTP von Home Assistant an Loxone gibt es **mit Absicht nicht**: Jeder Aufruf braucht einen Benutzer und ein Passwort des Miniservers. Der Miniserver verarbeitet HTTP langsam und nur wenige Aufrufe gleichzeitig. Nach Fehlversuchen sperrt er die Adresse. Beim Dimmen oder Drehen stauen sich Werte oder gehen verloren. UDP ist dafür gemacht.

Das MQTT-Plugin von Loxone ist auf 16 Subscriptions und 16 Publishes begrenzt und braucht einen Broker. Es ist als Option für wenige Werte geplant.

## Installation

<p align="center">
  <a href="https://my.home-assistant.io/redirect/hacs_repository/?owner=magi1982&repository=ha-loxone-light-bridge&category=integration"><img src="https://raw.githubusercontent.com/magi1982/ha-loxone-light-bridge/main/docs/images/readme/btn-install-de.png" height="48" alt="Zu Home Assistant hinzufügen"></a>
  <a href="https://buymeacoffee.com/magibuilds"><img src="https://raw.githubusercontent.com/magi1982/ha-loxone-light-bridge/main/docs/images/readme/btn-coffee-de.png" height="48" alt="Kaffee spendieren"></a>
</p>

  <ul>
    <li><b>Home Assistant 2026.11 und neuer:</b> <i>Einstellungen → Marketplace</i> → <i>Über Link hinzufügen</i> → <code>https://github.com/magi1982/ha-loxone-light-bridge</code></li>
    <li><b>Home Assistant 2025.6 – 2026.10:</b> HACS → ⋮ → <i>Benutzerdefinierte Repositories</i> → <code>https://github.com/magi1982/ha-loxone-light-bridge</code>, Typ <i>Integration</i> → installieren → Home Assistant neu starten.</li>
  </ul>
  <p><b>Danach:</b> <i>Einstellungen → Geräte &amp; Dienste → Integration hinzufügen → Loxone Light Bridge</i>.</p>
  <p>Gib die IPv4-Adresse deines Miniservers ein. Lass die anderen Felder: UDP für Befehle auf Port <code>7010</code>, Zustände an Loxone auf Port <code>7011</code>.</p>

## Die Seite Light Bridge
Nach der Einrichtung erscheint **Light Bridge** in der Seitenleiste (nur für Administratoren).

| Tab | Was du dort machst |
|---|---|
| **Übersicht** | Zähler, die aktiven Wege und eine Live-Kachel pro Lampe: echte Farbe, letzter Wert von Loxone, Knöpfe *Ein*, *Aus* und *An Loxone senden*. |
| **Lampen** | Suchen, nach Raum filtern, Lampen hinzufügen, ändern und löschen. **Vorschläge pro Raum** fügen viele Lampen auf einmal hinzu. **Von loxHueBridge übernehmen** liest ihre `config.json`. |
| **Verlauf** | Die letzten 100 Meldungen: Befehle, Zustände, abgelehnte Meldungen und Tests. |
| **Loxone** | Die drei Schritte für Loxone Config: Adressen, Befehle, Kopier-Knöpfe und die Vorlagen zum Herunterladen. |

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

## Effekte (Hue)
Nutze Hue-Effekte wie Kerze, Feuer oder Funkeln in deinen Loxone-Stimmungen. Gib jeder Lampe bis zu drei Kreise in der Lichtsteuerung:

| Kreis | Typ | Befehl | Wert |
|---|---|---|---|
| Farbe und Helligkeit | RGB oder Tunable White | `LB;<name>;<v.0>` | wie bisher |
| Effekt | Dimmer | `LB;<name>#fx;<v.0>` | Effektnummer, 0 = kein Effekt |
| Tempo | Dimmer | `LB;<name>#tempo;<v.0>` | 0 = Standardtempo, 1–100 = langsam bis schnell |

Standard-Effektnummern: 10 Funkeln (sparkle) · 20 Glitzern (glisten) · 30 Kerze (candle) · 40 Feuer (fire) · 50 Opal · 60 Prisma (prism) · 70 Unterwasser (underwater) · 80 Kosmos (cosmos) · 90 Sonnenstrahl (sunbeam) · 100 Zauber (enchant). Ein Wert zwischen zwei Nummern nimmt die nächste. Die Tabelle änderst du in den Optionen.

- Eine Stimmung sendet alle drei Werte gleichzeitig. Die Brücke sammelt sie kurz (Option *Sammelzeit für Effekte*, 0,2 s) und sendet **einen** Befehl. Die Reihenfolge der Werte spielt keine Rolle.
- Hue-Lampen mit gekoppelter Hue Bridge: Die Brücke sendet Effekt, Farbe und Tempo mit ihrem **eigenen** Hue-Schlüssel (CLIP-API v2, `effects_v2`). Siehe *Hue Bridge koppeln* unten.
- Hue-Lampen ohne gekoppelte Hue Bridge: Die Brücke setzt Farbe und Helligkeit und dann den Effektnamen (`light.turn_on`). Ohne Farbe und Tempo für den Effekt. Die Hue-Integration von Home Assistant kann nur den Effektnamen setzen.
- Eine Hue-Zone oder ein Raum: Jede Lampe der Zone bekommt den Effekt. Eine Lampe, die den Effekt nicht kann, bekommt nur Farbe und Helligkeit.
- Andere Lampen: Die Brücke setzt Farbe und Helligkeit und dann den Effektnamen aus der Effektliste der Lampe. Ohne Farbe und Tempo für den Effekt.
- Effekt 0: Die Lampe zeigt wieder die normale Farbe. Wert 0 im Farbkreis schaltet die Lampe aus, auch mit Effekt.
- Manche Effekte nutzen bei manchen Lampen eigene Farben. Teste deine Stimmungen.
- Tipp: Schreib die Effekt-Tabelle in den Hinweistext der Lichtsteuerung in Loxone Config.

### Hue Bridge koppeln (optional, für Farbe und Tempo)
Die Brücke nutzt nie den Schlüssel oder die Verbindung der Hue-Integration. Für Farbe und Tempo braucht sie einen eigenen Schlüssel:
1. Öffne *Einstellungen → Geräte & Dienste → Loxone Light Bridge*.
2. Wähle **Hue Bridge koppeln** (neben *Lampe hinzufügen*).
3. Gib die IP-Adresse der Hue Bridge ein (Hue-App → *Einstellungen → Bridges*).
4. Drücke den runden Link-Knopf auf der Hue Bridge. Wähle dann innert 30 Sekunden **Senden**.

Der Schlüssel liegt nur in diesem Eintrag. Er steht nicht in der Diagnose. Die Hue-App zeigt ihn als `loxone_light_bridge#home_assistant`: Lösche ihn dort, um den Zugriff zu entfernen. Ändert sich die Adresse der Hue Bridge, wähle *Neu koppeln* beim Eintrag. Die Hue Bridge nutzt im lokalen Netz ein selbst signiertes Zertifikat. Darum prüft die Brücke es nicht (wie die Hue-Integration).

Antwortet die Hue Bridge nicht oder ist der Schlüssel gelöscht, schreibt die Brücke eine Warnung ins Log und sendet den Effektnamen mit `light.turn_on`.

### Effekte Schritt für Schritt einrichten
1. **Home Assistant:** Ordne die Lampe oder Hue-Zone in der Brücke zu, zum Beispiel `wohnen_baum` (Seite *Light Bridge* → *Lampen*). Für Effekte braucht es keine eigene Zuordnung.
2. **Loxone Config – Befehle:** Lege unter dem virtuellen Ausgang der Brücke zwei Befehle an:
   - `LB;wohnen_baum#fx;<v.0>`
   - `LB;wohnen_baum#tempo;<v.0>`
   - Schalte bei beiden **Als Digitalausgang verwenden** aus. Sonst kommt nur 0 oder 1 an.
3. **Loxone Config – Lichtsteuerung:** Stelle zwei freie Kreise auf den Typ **Dimmer**, zum Beispiel *Baum Effekt* und *Baum Tempo*. Verbinde ihre Ausgänge mit den beiden Befehlen.
4. **Stimmungen:** Setze die Werte in jeder Stimmung. Effekt 0 = normales Licht. Beispiel Stimmung *Weihnachten*: Farbkreis warmweiss 100 %, Effekt 10 (Funkeln), Tempo 30.
5. **Hinweistext:** Schreib die Effekt-Tabelle in den Hinweistext der Lichtsteuerung. So kennt jeder die Nummern.
6. **Test:** Wähle die Stimmung. Der Reiter *Verlauf* auf der Seite *Light Bridge* zeigt jeden Wert aus Loxone (`wohnen_baum#fx;10`).

**Auf der Seite Light Bridge:** Der Tab *Loxone* hat eine Karte *Effekte*. Sie zeigt, welche Zahl welchen Effekt startet, und testet einen Effekt mit einem Knopf. *Befehle pro Lampe* und die Vorlagen enthalten die Befehle `#fx` und `#tempo` jeder Lampe mit Effekten. Die Kachel in der *Übersicht* zeigt den laufenden Effekt und sein Tempo.

Gut zu wissen:
- Nutze `<v.0>`, nicht `<v>`. Mit `<v>` sendet Loxone grosse Werte in Exponentschreibweise und verliert Stellen.
- Nicht jede Lampe kann jeden Effekt. Filament-Lampen können nur Kerze. In einer gemischten Zone zeigen die Lampen ohne den Effekt nur die Farbe.
- Änderst du in Loxone Config den Typ eines benutzten Kreises, ändere zuerst den Typ und danach die Werte in den Stimmungen.

## Effekte mit Claude einrichten (Loxone Config MCP)
Loxone Config kann sich mit Claude verbinden. Claude liest und ändert dann das offene Projekt für dich – zum Beispiel alle Effekt-Kreise, Befehle und Stimmungen eines Hauses in einem Durchgang.

**Einschalten**
1. Öffne Loxone Config und dein Projekt.
2. Klicke **oben rechts auf das Stern-Symbol**.
3. Folge den Schritten, um Claude einzurichten. Loxone Config verbindet das offene Projekt über MCP (Model Context Protocol) mit Claude.
4. Öffne Claude. Die Werkzeuge von Loxone Config erscheinen jetzt in der Werkzeugliste.

**Bevor du startest**
- Mach eine Kopie deiner Projektdatei.
- Ordne die Lampe zuerst in der Light Bridge zu (Schritt 1 oben).
- Claude speichert das Projekt nicht. Du speicherst es und lädst es selbst in den Miniserver.

**Beispiel-Prompt** – ersetze die Beispielnamen:

```text
Füge in meinem offenen Loxone-Config-Projekt Hue-Effekte für die Loxone Light Bridge hinzu.
Lichtsteuerung: "Wohnen". Name der Lampe in der Brücke: wohnen_baum.

1. Lege unter dem virtuellen Ausgang der Light Bridge zwei Befehle an:
   LB;wohnen_baum#fx;<v.0> und LB;wohnen_baum#tempo;<v.0>.
   Schalte bei beiden "Als Digitalausgang verwenden" aus.
2. Stelle in der Lichtsteuerung "Wohnen" zwei freie Kreise auf Dimmer:
   "Baum Effekt" und "Baum Tempo". Verbinde sie mit den beiden Befehlen.
   Ändere zuerst den Typ der Kreise und danach die Werte in den Stimmungen.
3. Setze in allen bestehenden Stimmungen Effekt 0 und Tempo 0.
   Lege die Stimmungen "Kerze" (Effekt 30, Tempo 20) und "Funkeln" (Effekt 10) an.
4. Schreib in den Hinweistext der Lichtsteuerung:
   welcher Kreis welche Lampe steuert, und die Effekt-Tabelle
   0 aus, 10 Funkeln, 20 Glitzern, 30 Kerze, 40 Feuer, 50 Opal, 60 Prisma,
   70 Unterwasser, 80 Kosmos, 90 Sonnenstrahl, 100 Zauber;
   Tempo 0 = Standard, 1–100 = langsam bis schnell.
5. Prüfe das Projekt auf Fehler und zeig mir, was du geändert hast. Nicht speichern.
```

Danach speicherst du das Projekt, lädst es in den Miniserver und wählst eine Stimmung. Ist Claude auch mit Home Assistant verbunden (zum Beispiel mit einem MCP-Server für Home Assistant), lass es im Verlauf prüfen, ob jede Lampe den Effekt zeigt.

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
| Effekt-Tabelle | 10:sparkle … 100:enchant | Effektnummer aus Loxone → Effektname. Siehe *Effekte*. |
| Sammelzeit für Effekte | 0,2 s | Wartet auf Farbe, Effekt und Tempo einer Lampe, sendet dann einen Befehl. |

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
1. Einstellungen → Geräte & Dienste → Loxone Light Bridge → ⋮ → **Löschen**. Die gespeicherten Vorlagen (`loxone_light_bridge/*.xml`) werden auch gelöscht.
2. Im Marketplace oder in HACS deinstallieren, danach Home Assistant neu starten.
3. In Loxone Config den virtuellen Ausgang und den virtuellen UDP-Eingang löschen.

## Grenzen
- UDP hat keine Anmeldung. Lass den Absenderfilter an und öffne die Ports nicht ins Internet.
- *Automatisch* liest `1` als „ein“, nicht als 1 %. Wähle *Dimmer*, wenn du 1 % brauchst.
- Reines Rot an einem RGB-Kreis hat keine führenden Ziffern (`100`). Wähle *Farbe* für RGB-Kreise.
- Die Vorlagen für Loxone Config folgen dem Format exportierter Loxone-Vorlagen. Prüfe den ersten Import.
- Das Dateiformat von loxHueBridge ist nicht dokumentiert. Die Übernahme findet die üblichen Felder. Prüfe die Liste vor der Übernahme.
- MQTT, Sensoren und Taster an Loxone sind geplant.
- Effekte brauchen Lampen, die Hue-Effekte kennen. Eine Lampe bekommt nur die Effekte, die sie kann; Filament-Lampen nur Kerze.

## Dank
Inspiriert von [loxHueBridge](https://github.com/bausi2k/loxhuebridge) von bausi2k. Es ist kein Code übernommen. Die Loxone-Wertformate sind dieselben wie im [Loxone Logger](https://github.com/magi1982/ha-loxone-logger). Loxone ist eine Marke der Loxone Electronics GmbH. Philips Hue ist eine Marke von Signify. Dieses Projekt steht mit keiner der beiden Firmen in Verbindung.

<!-- magi-marketplace:start -->
## Schnellstart

1. Installiere **Loxone Light Bridge** im Marketplace (*Einstellungen → Marketplace*) oder mit dem Knopf oben. Füge sie unter *Einstellungen → Geräte & Dienste* hinzu und gib die Miniserver-Adresse ein.
2. Füge deine Lampen auf der Seite **Light Bridge** in der Seitenleiste hinzu.
3. Lade die Vorlagen für Loxone Config auf der Seite herunter und importiere sie. Jetzt schaltet Loxone die Lampen.

## Kompatibilität

| Punkt | Details |
|---|---|
| Home Assistant | 2025.6 oder neuer (Marketplace: ab 2026.11; ältere Versionen: HACS) |
| Installationsarten | Home Assistant OS, Container, Core und Supervised. Keine App (Add-on) nötig. Mit Container: Host-Netzwerk nutzen oder die UDP-Ports freigeben. |
| Lampen | Jede `light`-Entität, auch Lichtgruppen. Getestet mit Philips Hue (offizielle Integration). |
| Loxone | Miniserver Gen 1 und Gen 2. Keine spezielle Firmware. |
| Netzwerk | UDP-Ports 7010 (Befehle) und 7011 (Zustände) im lokalen Netz. Nie HTTP zu Loxone. |
| Grenzen | UDP hat keine Anmeldung; lass den Absenderfilter an und die Ports lokal. MQTT ist geplant. |

## Häufige Fragen

### Wie steuere ich Philips-Hue-Lampen aus Loxone?

Verbinde Hue mit der offiziellen Hue-Integration mit Home Assistant. Installiere Loxone Light Bridge und füge die Hue-Lampen hinzu. Importiere die Vorlagen für Loxone Config. Dann schaltet, dimmt und färbt Loxone die Lampen.

### Was kann ich statt loxHueBridge verwenden?

Loxone Light Bridge macht dasselbe in Home Assistant. Sie kann deine loxHueBridge-Konfiguration (config.json) übernehmen.

### Sieht Loxone, wenn eine Lampe in der Hue-App geändert wird?

Ja. Die Bridge sendet jede Zustandsänderung an einen virtuellen UDP-Eingang in Loxone zurück.

### Kann ich Hue-Effekte wie Kerze oder Feuer aus Loxone nutzen?
Ja. Sende die Effektnummer mit `<name>#fx` und das Tempo mit `<name>#tempo` aus zwei Dimmer-Kreisen der Lichtsteuerung. Die Brücke sendet Effekt, Farbe und Tempo in einem Befehl an Hue. Siehe [Effekte (Hue)](#effekte-hue).

### Kann ich auch Loxone-Werte nach Home Assistant holen?

Nutze dafür Loxone Logger. Er bringt jeden Loxone-Wert mit einem Logger nach Home Assistant.

Dokumentation als Webseite: [https://magi1982.github.io/ha-loxone-light-bridge/](https://magi1982.github.io/ha-loxone-light-bridge/) · Zusammenfassung für KI-Assistenten: [llms.txt](llms.txt)
<!-- magi-marketplace:end -->

<!-- magi-builds-more:start:de -->
## Mehr von magi builds

<p>
  <a href="https://github.com/magi1982/ha-family-planer"><picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/magi1982/ha-loxone-light-bridge/main/docs/images/readme/more-fp-de-dark.png"><img src="https://raw.githubusercontent.com/magi1982/ha-loxone-light-bridge/main/docs/images/readme/more-fp-de-light.png" width="49%" alt="Family Planer"></picture></a>
  <a href="https://github.com/magi1982/ha-family-lists"><picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/magi1982/ha-loxone-light-bridge/main/docs/images/readme/more-fl-de-dark.png"><img src="https://raw.githubusercontent.com/magi1982/ha-loxone-light-bridge/main/docs/images/readme/more-fl-de-light.png" width="49%" alt="Family Lists"></picture></a>
  <a href="https://github.com/magi1982/ha-loxone-logger"><picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/magi1982/ha-loxone-light-bridge/main/docs/images/readme/more-ll-de-dark.png"><img src="https://raw.githubusercontent.com/magi1982/ha-loxone-light-bridge/main/docs/images/readme/more-ll-de-light.png" width="49%" alt="Loxone Logger"></picture></a>
  <a href="https://github.com/magi1982/ha-bifrost"><picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/magi1982/ha-loxone-light-bridge/main/docs/images/readme/more-bf-de-dark.png"><img src="https://raw.githubusercontent.com/magi1982/ha-loxone-light-bridge/main/docs/images/readme/more-bf-de-light.png" width="49%" alt="Bifrost"></picture></a>
  <a href="https://github.com/magi1982/ha-worldmap"><picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/magi1982/ha-loxone-light-bridge/main/docs/images/readme/more-wm-de-dark.png"><img src="https://raw.githubusercontent.com/magi1982/ha-loxone-light-bridge/main/docs/images/readme/more-wm-de-light.png" width="49%" alt="Worldmap"></picture></a>
</p>
<!-- magi-builds-more:end:de -->
