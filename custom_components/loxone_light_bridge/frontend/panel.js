/* Loxone Light Bridge – sidebar page for Home Assistant (administrators only).
   Plain web component, no build step, no external files. Same look as Bifrost: Home Assistant colours,
   light and dark, neon accents, one language (German or English, from Home Assistant). */
"use strict";

const DOMAIN = "loxone_light_bridge";
const VERSION = "0.6.0";

/* ---------- texts (one meaning per word, short sentences) ---------- */
const T = {
  en: {
    title: "Light Bridge", sub: "Loxone ↔ Home Assistant lights",
    tab_overview: "Overview", tab_lights: "Lights", tab_log: "History", details: "Details", tab_loxone: "Loxone",
    miniserver: "Miniserver", loading: "Loading…", none_loaded: "No Loxone Light Bridge is loaded.",
    none_loaded_hint: "Add the integration in Settings → Devices & services.",
    k_lights: "Lights", k_received: "Received", k_applied: "Applied", k_sent: "To Loxone", k_rejected: "Rejected",
    connection: "Connection", change: "Change",
    t_udp_in: "Commands over UDP", t_http_in: "Commands over HTTP", t_udp_out: "States to Loxone (UDP)",
    on: "On", off: "Off", unavailable: "Not reachable", port: "port",
    only_ms: "Miniserver only", every_device: "every device in the network",
    no_lights: "No lights yet.", no_lights_hint: "Add your first light. Suggestions per room make it fast.",
    add_lights: "Add lights", btn_on: "On", btn_off: "Off", btn_send: "Send to Loxone",
    sent: "Sent to Loxone", switched: "Switched", failed: "That did not work.",
    last_from_lox: "Last from Loxone", never: "nothing yet",
    search: "Search lights", all_areas: "All rooms", no_area: "No room", add_light: "Add light",
    edit: "Edit", delete: "Delete", really_delete: "Delete this light?", yes: "Yes", no: "No", deleted: "Light deleted",
    kind: "Loxone value", transition: "Transition", feedback: "State to Loxone", s: "s",
    kind_auto: "Automatic", kind_switch: "Switch", kind_dimmer: "Dimmer", kind_color: "Colour",
    kind_auto_h: "Finds the format from the value. 1 means on.", kind_switch_h: "Every value above 0 means on.",
    kind_dimmer_h: "1 to 100 is the brightness in %.", kind_color_h: "RGB or tunable white circuit. 1 to 100 is red.",
    dlg_add: "Add light", dlg_edit: "Change light", f_light: "Light in Home Assistant", f_light_h: "Any light or light group.",
    f_name: "Loxone name", f_name_h: "Use the same name in Loxone Config. Letters, digits, - and _.",
    f_transition_h: "Fade time. Used only if the light can fade.", f_feedback_h: "Home Assistant sends every change of this light to Loxone.",
    choose: "Choose a light", cancel: "Cancel", save: "Save", saved: "Saved",
    e_bad_name: "Use 1 to 40 letters, digits, - or _. No spaces, no umlauts.", e_reserved_name: "This name switches all lights. Choose another name.",
    e_name_taken: "This name is already used.", e_bad_entity: "Choose a light.", e_not_found: "This light does not exist any more.",
    sug_title: "Suggestions per room", sug_hint: "Lights that are not connected yet. The name is a suggestion – you can change it later.",
    sug_none: "Every light is connected.", select_all: "Select all", add_selected: "Add selected", added: "added",
    imp_title: "Take over from loxHueBridge", imp_hint: "Choose the config.json of loxHueBridge (folder data) or paste its text. Nothing is saved before you confirm.",
    imp_file: "Choose file", imp_check: "Check", imp_paste: "…or paste the text here",
    imp_found_id: "found (Hue id)", imp_found_name: "found (name)", imp_not_found: "not found", imp_exists: "name already used",
    imp_take: "Take over selected", imp_err_not_json: "This is no JSON file.", imp_err_nothing_found: "No lights found in this file.",
    imp_err_too_big: "The file is too big.",
    log_all: "All", log_cmd: "Commands", log_fb: "States", log_rej: "Rejected", log_test: "Tests", log_empty: "No messages yet.",
    lx_intro: "Three steps in Loxone Config. The templates contain one command for every light.",
    lx_step1: "Commands from Loxone", lx_step2: "States to Loxone", lx_step3: "Import in Loxone Config",
    lx_udp_addr: "Address of the virtual output", lx_cmd: "Command for ON", lx_http_addr: "Address (HTTP)",
    lx_in_port: "Port of the virtual UDP input", lx_in_check: "Command recognition", lx_sender: "Sender",
    lx_download: "Download", lx_show: "Show", lx_hide: "Hide", copy: "Copy", copied: "Copied",
    lx_off: "Switched off in the options.", lx_import_steps: "Copy the files to the template folder of Loxone Config (Documents › Loxone › Loxone Config › Templates). Then use Virtual Outputs or Virtual Inputs › Predefined devices. Connect each command to its lighting controller output.",
    lx_secret: "The webhook id is a secret. Do not share it.", lx_per_light: "Commands per light",
    lx_check_import: "Check the first import: Loxone does not document the template format.",
    via_udp: "UDP", via_http: "HTTP", via_test: "Test", via_feedback: "→ Loxone",
    r_other_sender: "other sender", r_unknown_name: "unknown name", r_other_prefix: "other prefix", r_bad_value: "bad value",
    r_bad_format: "bad format", r_bad_name: "bad name", r_too_big: "too big", r_missing_light: "light missing",
    ago_s: "s ago", ago_m: "min ago", ago_h: "h ago", menu: "Menu", refresh: "Refresh", lights_n: "lights",
    effect: "Effect", tempo: "Speed", fx_title: "Effects", fx_names: "Effects", fx_hue: "Hue effects",
    fx_hint: "Loxone sends the effect as a number with <name>#fx and the speed (1 to 100) with <name>#tempo. 0 stops the effect.",
    fx_table: "Numbers and effects", fx_value: "Value", fx_light: "Light", fx_none: "No effect", fx_test: "Test effect",
    fx_started: "Effect sent", fx_stopped: "Effect stopped", fx_failed: "The effect was not sent. Check that the light is reachable.",
    fx_no_lights: "No light can show effects yet. Hue lights with effects show up here.", fx_go_lights: "Open lights", fx_change: "Change table",
  },
  de: {
    title: "Light Bridge", sub: "Loxone ↔ Lampen in Home Assistant",
    tab_overview: "Übersicht", tab_lights: "Lampen", tab_log: "Verlauf", details: "Details", tab_loxone: "Loxone",
    miniserver: "Miniserver", loading: "Lädt…", none_loaded: "Keine Loxone Light Bridge ist geladen.",
    none_loaded_hint: "Füge die Integration unter Einstellungen → Geräte & Dienste hinzu.",
    k_lights: "Lampen", k_received: "Empfangen", k_applied: "Ausgeführt", k_sent: "An Loxone", k_rejected: "Abgelehnt",
    connection: "Verbindung", change: "Ändern",
    t_udp_in: "Befehle über UDP", t_http_in: "Befehle über HTTP", t_udp_out: "Zustände an Loxone (UDP)",
    on: "Ein", off: "Aus", unavailable: "Nicht erreichbar", port: "Port",
    only_ms: "nur Miniserver", every_device: "jedes Gerät im Netz",
    no_lights: "Noch keine Lampen.", no_lights_hint: "Füge deine erste Lampe hinzu. Mit den Vorschlägen pro Raum geht es schnell.",
    add_lights: "Lampen hinzufügen", btn_on: "Ein", btn_off: "Aus", btn_send: "An Loxone senden",
    sent: "An Loxone gesendet", switched: "Geschaltet", failed: "Das hat nicht geklappt.",
    last_from_lox: "Zuletzt von Loxone", never: "noch nichts",
    search: "Lampen suchen", all_areas: "Alle Räume", no_area: "Ohne Raum", add_light: "Lampe hinzufügen",
    edit: "Ändern", delete: "Löschen", really_delete: "Diese Lampe löschen?", yes: "Ja", no: "Nein", deleted: "Lampe gelöscht",
    kind: "Loxone-Wert", transition: "Übergang", feedback: "Zustand an Loxone", s: "s",
    kind_auto: "Automatisch", kind_switch: "Schalter", kind_dimmer: "Dimmer", kind_color: "Farbe",
    kind_auto_h: "Erkennt das Format am Wert. 1 heisst ein.", kind_switch_h: "Jeder Wert über 0 heisst ein.",
    kind_dimmer_h: "1 bis 100 ist die Helligkeit in %.", kind_color_h: "RGB- oder Tunable-White-Kreis. 1 bis 100 ist Rot.",
    dlg_add: "Lampe hinzufügen", dlg_edit: "Lampe ändern", f_light: "Lampe in Home Assistant", f_light_h: "Jede Lampe oder Lichtgruppe.",
    f_name: "Loxone-Name", f_name_h: "Nimm denselben Namen in Loxone Config. Buchstaben, Ziffern, - und _.",
    f_transition_h: "Zeit für das Überblenden. Nur wenn die Lampe überblenden kann.", f_feedback_h: "Home Assistant sendet jede Änderung dieser Lampe an Loxone.",
    choose: "Lampe wählen", cancel: "Abbrechen", save: "Speichern", saved: "Gespeichert",
    e_bad_name: "Nimm 1 bis 40 Buchstaben, Ziffern, - oder _. Keine Leerzeichen, keine Umlaute.", e_reserved_name: "Dieser Name schaltet alle Lampen. Wähle einen anderen Namen.",
    e_name_taken: "Dieser Name ist schon vergeben.", e_bad_entity: "Wähle eine Lampe.", e_not_found: "Diese Lampe gibt es nicht mehr.",
    sug_title: "Vorschläge pro Raum", sug_hint: "Lampen, die noch nicht verbunden sind. Der Name ist ein Vorschlag – du kannst ihn später ändern.",
    sug_none: "Alle Lampen sind verbunden.", select_all: "Alle wählen", add_selected: "Ausgewählte hinzufügen", added: "hinzugefügt",
    imp_title: "Von loxHueBridge übernehmen", imp_hint: "Wähle die config.json von loxHueBridge (Ordner data) oder füge ihren Text ein. Erst nach deiner Bestätigung wird etwas gespeichert.",
    imp_file: "Datei wählen", imp_check: "Prüfen", imp_paste: "…oder Text hier einfügen",
    imp_found_id: "gefunden (Hue-ID)", imp_found_name: "gefunden (Name)", imp_not_found: "nicht gefunden", imp_exists: "Name schon vergeben",
    imp_take: "Ausgewählte übernehmen", imp_err_not_json: "Das ist keine JSON-Datei.", imp_err_nothing_found: "In dieser Datei sind keine Lampen.",
    imp_err_too_big: "Die Datei ist zu gross.",
    log_all: "Alle", log_cmd: "Befehle", log_fb: "Zustände", log_rej: "Abgelehnt", log_test: "Tests", log_empty: "Noch keine Meldungen.",
    lx_intro: "Drei Schritte in Loxone Config. Die Vorlagen enthalten einen Befehl pro Lampe.",
    lx_step1: "Befehle von Loxone", lx_step2: "Zustände an Loxone", lx_step3: "Import in Loxone Config",
    lx_udp_addr: "Adresse des virtuellen Ausgangs", lx_cmd: "Befehl bei EIN", lx_http_addr: "Adresse (HTTP)",
    lx_in_port: "Port des virtuellen UDP-Eingangs", lx_in_check: "Befehlserkennung", lx_sender: "Absender",
    lx_download: "Herunterladen", lx_show: "Anzeigen", lx_hide: "Verbergen", copy: "Kopieren", copied: "Kopiert",
    lx_off: "In den Optionen ausgeschaltet.", lx_import_steps: "Kopiere die Dateien in den Vorlagen-Ordner von Loxone Config (Dokumente › Loxone › Loxone Config › Templates). Nimm danach Virtuelle Ausgänge oder Virtuelle Eingänge › Vordefinierte Geräte. Verbinde jeden Befehl mit dem Ausgang seiner Lichtsteuerung.",
    lx_secret: "Die Webhook-ID ist geheim. Gib sie nicht weiter.", lx_per_light: "Befehle pro Lampe",
    lx_check_import: "Prüfe den ersten Import: Loxone dokumentiert das Vorlagen-Format nicht.",
    via_udp: "UDP", via_http: "HTTP", via_test: "Test", via_feedback: "→ Loxone",
    r_other_sender: "anderer Absender", r_unknown_name: "unbekannter Name", r_other_prefix: "anderes Präfix", r_bad_value: "falscher Wert",
    r_bad_format: "falsches Format", r_bad_name: "falscher Name", r_too_big: "zu gross", r_missing_light: "Lampe fehlt",
    ago_s: "s her", ago_m: "Min. her", ago_h: "Std. her", menu: "Menü", refresh: "Aktualisieren", lights_n: "Lampen",
    effect: "Effekt", tempo: "Tempo", fx_title: "Effekte", fx_names: "Effekte", fx_hue: "Hue-Effekte",
    fx_hint: "Loxone sendet den Effekt als Zahl mit <name>#fx und das Tempo (1 bis 100) mit <name>#tempo. 0 stoppt den Effekt.",
    fx_table: "Zahlen und Effekte", fx_value: "Wert", fx_light: "Lampe", fx_none: "Kein Effekt", fx_test: "Effekt testen",
    fx_started: "Effekt gesendet", fx_stopped: "Effekt gestoppt", fx_failed: "Der Effekt wurde nicht gesendet. Prüfe, ob die Lampe erreichbar ist.",
    fx_no_lights: "Noch keine Lampe kann Effekte. Hue-Lampen mit Effekten erscheinen hier.", fx_go_lights: "Zu den Lampen", fx_change: "Tabelle ändern",
  },
};

/* ---------- icons (stroke icons, same style as Bifrost) ---------- */
const IC = {
  bulb: '<path d="M9 18h6M10 21h4M12 3a6 6 0 0 0-4 10.5c.7.7 1 1.4 1 2.5h6c0-1.1.3-1.8 1-2.5A6 6 0 0 0 12 3z"/>',
  list: '<path d="M8 6h13M8 12h13M8 18h13M3 6h.01M3 12h.01M3 18h.01"/>',
  log: '<path d="M4 4h16v16H4zM8 9h8M8 13h8M8 17h5"/>',
  box: '<rect x="3" y="4" width="18" height="16" rx="3"/><path d="M7 9h2v2H7zM11 9h2v2h-2zM7 13h2v2H7zM15 13h2v2h-2z"/>',
  plus: '<path d="M12 5v14M5 12h14"/>',
  edit: '<path d="M4 20h4L19 9l-4-4L4 16v4z"/>',
  trash: '<path d="M4 7h16M10 11v6M14 11v6M6 7l1 13h10l1-13M9 7V4h6v3"/>',
  send: '<path d="M4 12l16-8-6 16-2-7-8-1z"/>',
  power: '<path d="M12 3v9M6.3 7a8 8 0 1 0 11.4 0"/>',
  down: '<path d="M12 4v12M6 10l6 6 6-6M4 20h16"/>',
  copy: '<rect x="8" y="8" width="12" height="12" rx="2"/><path d="M16 8V5a1 1 0 0 0-1-1H5a1 1 0 0 0-1 1v10a1 1 0 0 0 1 1h3"/>',
  menu: '<path d="M4 6h16M4 12h16M4 18h16"/>',
  close: '<path d="M6 6l12 12M18 6L6 18"/>',
  gear: '<circle cx="12" cy="12" r="3"/><path d="M19 12a7 7 0 0 0-.1-1.2l2-1.6-2-3.4-2.4 1a7 7 0 0 0-2-1.2L14 3h-4l-.5 2.6a7 7 0 0 0-2 1.2l-2.4-1-2 3.4 2 1.6A7 7 0 0 0 5 12c0 .4 0 .8.1 1.2l-2 1.6 2 3.4 2.4-1a7 7 0 0 0 2 1.2L10 21h4l.5-2.6a7 7 0 0 0 2-1.2l2.4 1 2-3.4-2-1.6c.1-.4.1-.8.1-1.2z"/>',
  wand: '<path d="M4 20L16 8M14 4v2M18 6h2M18 10v2M12 6h-2M15 7l2 2"/>',
  upload: '<path d="M12 20V8M6 14l6-6 6 6M4 4h16"/>',
  check: '<path d="M5 12l5 5 9-10"/>',
  spark: '<path d="M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8zM19 15l.8 2.2L22 18l-2.2.8L19 21l-.8-2.2L16 18l2.2-.8z"/>',
  refresh: '<path d="M20 12a8 8 0 1 1-2.3-5.7M20 4v5h-5"/>',
};
const ic = (n, cls = "") => `<svg class="ic ${cls}" viewBox="0 0 24 24" aria-hidden="true">${IC[n] || ""}</svg>`;
const LOGO =
  '<svg class="logo" viewBox="0 0 512 512" aria-hidden="true"><rect width="512" height="512" rx="112" fill="#121833"/>' +
  '<g fill="none" stroke-width="28" stroke-linecap="round"><path d="M128 368 C 170 190, 300 150, 372 176" stroke="#22d3ee"/>' +
  '<path d="M128 412 C 190 250, 300 214, 372 234" stroke="#ff3b8b"/><path d="M140 452 C 210 312, 300 282, 368 290" stroke="#a3e635"/></g>' +
  '<rect x="44" y="334" width="128" height="128" rx="30" fill="#2f7cff" stroke="#121833" stroke-width="14"/>' +
  '<circle cx="378" cy="196" r="100" fill="#ffd60a" stroke="#121833" stroke-width="14"/>' +
  '<path d="M378 128 a46 46 0 0 0 -27 83 v14 h54 v-14 a46 46 0 0 0 -27 -83 z" fill="#fff"/></svg>';

const esc = (s) =>
  String(s == null ? "" : s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);

/* Loxone name from free text – same rules as logic/naming.py */
function slug(...parts) {
  const map = { ä: "ae", ö: "oe", ü: "ue", Ä: "ae", Ö: "oe", Ü: "ue", ß: "ss" };
  let t = parts.filter(Boolean).join("_").replace(/[äöüÄÖÜß]/g, (c) => map[c]);
  t = t.normalize("NFKD").replace(/[̀-ͯ]/g, "").toLowerCase();
  t = t.replace(/[^a-z0-9]+/g, "_").replace(/^_+|_+$/g, "").replace(/_+/g, "_").slice(0, 40).replace(/_+$/g, "");
  return t || "light";
}

const CSS = `
:host{--primary:var(--primary-color,#03a9f4);--bg:var(--primary-background-color,#fafafa);--card:var(--card-background-color,var(--ha-card-background,#fff));
--text:var(--primary-text-color,#212121);--sec:var(--secondary-text-color,#727272);--div:var(--divider-color,rgba(0,0,0,.12));
--chip:color-mix(in srgb,var(--text) 6%,var(--card));--ok:#43a047;--warn:#ffa000;--err:var(--error-color,#db4437);
--n-cyan:#006d90;--n-mag:#c2007b;--n-lime:#16801f;--n-orange:#b85400;--n-violet:#7a22d4;--n-yellow:#8a6800;--n-red:#d1102f;--n-teal:#00705f;--n-blue:#2f5fe0;--nglow:none;
display:block;min-height:100vh;background:var(--bg);color:var(--text);font-family:var(--paper-font-body1_-_font-family,Roboto,-apple-system,"Segoe UI",sans-serif);font-size:14px;line-height:1.45}
:host([dark]){--n-cyan:#00e5ff;--n-mag:#ff2bd6;--n-lime:#39ff6a;--n-orange:#ff9a1f;--n-violet:#b86bff;--n-yellow:#ffe14d;--n-red:#ff4d6d;--n-teal:#1de9b6;--n-blue:#4d8dff;--nglow:0 0 12px}
*{box-sizing:border-box}
.appbar{position:sticky;top:0;z-index:5;background:var(--card);border-bottom:1px solid var(--div)}
.bar-top{display:flex;align-items:center;gap:10px;padding:10px 14px;max-width:1150px;margin:0 auto;min-height:56px}
.logo{width:30px;height:30px;flex:0 0 auto}.ttl{min-width:0}.ttl h1{font-size:19px;font-weight:500;margin:0;line-height:1.2}.ttl small{display:block;font-size:12px;color:var(--sec);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.spc{flex:1}
.tabs{display:flex;gap:2px;overflow-x:auto;max-width:1150px;margin:0 auto;padding:0 8px;scrollbar-width:none}
.tabs button{display:inline-flex;align-items:center;gap:6px;background:none;border:none;border-bottom:2px solid transparent;color:var(--sec);padding:10px 12px;font:inherit;font-size:14px;cursor:pointer;white-space:nowrap}
.tabs button.active{color:var(--primary);border-bottom-color:var(--primary);font-weight:500}
/* shared design (2026-12-14): 3 px accent line under the app header; tabs at the bottom up to 870 px */
.appbar::after{content:"";position:absolute;left:0;right:0;bottom:-3px;height:3px;background:linear-gradient(90deg,var(--n-violet),var(--n-mag),var(--n-orange),var(--n-teal));pointer-events:none}
.ldet{margin-top:4px}.ldet summary{cursor:pointer;color:var(--sec);font-size:12px;min-height:24px;display:inline-flex;align-items:center}
@media (max-width:870px){
  :host{padding-bottom:calc(64px + env(safe-area-inset-bottom,0px))}
  .tabs{position:fixed;left:0;right:0;bottom:0;z-index:6;max-width:none;margin:0;padding:4px 4px calc(6px + env(safe-area-inset-bottom,0px));gap:0;background:var(--card);border-top:1px solid var(--div);overflow:visible}
  .tabs button{flex:1 1 0;min-width:0;flex-direction:column;gap:2px;font-size:12px;padding:6px 2px!important;border-bottom:0;border-radius:10px;min-height:52px}
  .tabs button .ic{display:inline-flex!important}
  .tabs button.active{border-bottom:0}
}
main{max-width:1150px;margin:0 auto;padding:14px 14px 40px}
.card{background:var(--card);border-radius:12px;box-shadow:var(--ha-card-box-shadow,0 1px 2px rgba(0,0,0,.12));padding:16px;margin-bottom:12px;min-width:0}
:host([dark]) .card,:host([dark]) .kpi{box-shadow:none;border:1px solid var(--div)}
.card h2{font-size:16px;font-weight:500;margin:0 0 2px;display:flex;align-items:center;gap:8px;flex-wrap:wrap}
.hint{font-size:12px;color:var(--sec);margin:0 0 10px}
.sec{font-size:12px;font-weight:700;letter-spacing:.6px;color:var(--sec);margin:18px 2px 8px;text-transform:uppercase}
.kpis{display:grid;gap:10px;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));margin-bottom:12px}
.kpi{background:var(--card);border-radius:12px;padding:12px 14px;box-shadow:0 1px 2px rgba(0,0,0,.12);border-top:3px solid var(--c,var(--primary));min-width:0}
.kpi .l{font-size:12px;color:var(--sec);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.kpi .v{font-size:24px;font-weight:500}
.ic{width:18px;height:18px;fill:none;stroke:currentColor;stroke-width:1.9;stroke-linecap:round;stroke-linejoin:round;flex:0 0 auto;vertical-align:-3px}
.b{display:inline-flex;align-items:center;justify-content:center;gap:6px;min-height:36px;padding:6px 14px;border-radius:999px;border:1px solid var(--div);background:var(--card);color:var(--text);font:inherit;font-size:13px;font-weight:500;cursor:pointer;white-space:nowrap;max-width:100%}
.b:hover{border-color:var(--primary)}.b:focus-visible,.ch:focus-visible,.tabs button:focus-visible{outline:2px solid var(--primary);outline-offset:2px}
.b.p{background:var(--primary);border-color:var(--primary);color:#fff}.b.no{border-color:var(--err);color:var(--err)}
.b.ghost{border-color:transparent;background:transparent;color:var(--primary)}.b.sm{min-height:30px;padding:4px 10px;font-size:12px}
.b.icon{width:36px;padding:0}.b[disabled]{opacity:.5;cursor:default}
.bs{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
.ch{display:inline-flex;align-items:center;gap:5px;min-height:30px;padding:3px 11px;border-radius:999px;border:1px solid var(--div);background:var(--card);color:var(--text);font:inherit;font-size:12px;cursor:pointer;white-space:nowrap}
.ch.on{border-color:var(--c,var(--primary));background:color-mix(in srgb,var(--c,var(--primary)) 14%,var(--card));color:var(--c,var(--primary));font-weight:500}
.pill{display:inline-flex;align-items:center;gap:4px;font-size:11px;font-weight:500;padding:1px 8px;border-radius:999px;border:1px solid color-mix(in srgb,var(--c,var(--sec)) 55%,transparent);color:var(--c,var(--sec));white-space:nowrap;max-width:100%;overflow:hidden;text-overflow:ellipsis}
.pill.f{background:var(--c);border-color:var(--c);color:#fff}:host([dark]) .pill.f{color:#111}
.mono{font-family:ui-monospace,Menlo,Consolas,monospace;font-size:12px;overflow-wrap:anywhere}
.conn{display:grid;gap:10px;grid-template-columns:repeat(auto-fit,minmax(230px,1fr))}
.tr{display:flex;gap:10px;align-items:flex-start;border:1.5px solid color-mix(in srgb,var(--c) 55%,transparent);border-radius:12px;padding:10px 12px;background:color-mix(in srgb,var(--c) 6%,var(--card));box-shadow:var(--nglow) color-mix(in srgb,var(--c) 35%,transparent);min-width:0}
.tr.offx{--c:var(--sec);box-shadow:none;opacity:.75}
.tr .d{width:10px;height:10px;border-radius:50%;background:var(--c);margin-top:5px;flex:0 0 auto;box-shadow:var(--nglow) var(--c)}
.tr b{display:block;font-weight:500}.tr .m{font-size:12px;color:var(--sec);overflow-wrap:anywhere}
.tiles{display:grid;gap:12px;grid-template-columns:repeat(auto-fill,minmax(250px,1fr))}
.tile{background:var(--card);border-radius:14px;padding:14px;border:1.5px solid color-mix(in srgb,var(--lc) 45%,var(--div));box-shadow:var(--nglow) color-mix(in srgb,var(--lc) 35%,transparent);display:flex;flex-direction:column;gap:10px;min-width:0}
.tile.off{--lc:var(--div);box-shadow:none}
.th{display:flex;gap:12px;align-items:center;min-width:0}
.orb{width:44px;height:44px;border-radius:50%;flex:0 0 auto;background:var(--lc);display:flex;align-items:center;justify-content:center;color:#fff;box-shadow:var(--nglow) var(--lc)}
.tile.off .orb{background:var(--chip);color:var(--sec)}
.th .grow{min-width:0;flex:1}.nm{font-weight:500;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.st{font-size:12px;color:var(--sec)}.tfoot{display:flex;gap:6px;align-items:center;margin-top:auto;flex-wrap:wrap}
.sec2{color:var(--sec)}.ptwrap{overflow-x:auto}.ptab tr.hd td{font-size:12px;color:var(--sec);font-weight:500;font-family:inherit}
details summary h2{flex:1 1 auto;min-width:0;margin:0}details summary{min-width:0}.lv{font-size:12px;color:var(--sec);display:flex;gap:6px;flex-wrap:wrap;align-items:center}
.row{display:flex;align-items:center;gap:10px;padding:10px 0;border-top:1px solid var(--div);flex-wrap:wrap}.row:first-child{border-top:none}
.row .grow{flex:1 1 220px;min-width:0}.row .dot{width:14px;height:14px;border-radius:50%;background:var(--lc,var(--chip));flex:0 0 auto;box-shadow:var(--nglow) var(--lc,transparent)}
.row .acts{display:flex;gap:6px;margin-left:auto;flex-wrap:wrap}
.meta{display:flex;gap:6px;flex-wrap:wrap;margin-top:4px}
.tools{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin-bottom:10px}
.inp,select,textarea{border:1px solid var(--div);background:var(--card);color:var(--text);border-radius:10px;padding:8px 10px;font:inherit;font-size:14px;min-height:38px;width:100%;min-width:0}
textarea{min-height:90px;font-family:ui-monospace,Menlo,Consolas,monospace;font-size:12px;resize:vertical}
.tools .inp{flex:1 1 200px;width:auto}
.filters{display:flex;gap:6px;flex-wrap:wrap;margin-bottom:10px}
.field{display:flex;flex-direction:column;gap:4px;margin-bottom:12px}.field label{font-size:12px;color:var(--sec);font-weight:500}
.field .h{font-size:12px;color:var(--sec)}.field .e{font-size:12px;color:var(--err)}
.switch{position:relative;width:40px;height:22px;flex:0 0 auto;display:inline-block}.switch input{opacity:0;width:0;height:0}
.switch span{position:absolute;inset:0;background:var(--div);border-radius:11px;cursor:pointer}
.switch span::before{content:"";position:absolute;width:16px;height:16px;left:3px;top:3px;background:#fff;border-radius:50%;transition:.2s}
.switch input:checked+span{background:var(--primary)}.switch input:checked+span::before{transform:translateX(18px)}
.switchrow{display:flex;gap:10px;align-items:center}
.empty{padding:28px 16px;text-align:center;color:var(--sec)}.empty .big{font-size:16px;color:var(--text);font-weight:500;margin-bottom:4px}
.empty .orb{margin:0 auto 10px;--lc:var(--n-yellow)}
.grp{margin-top:6px}.grp h3{font-size:13px;font-weight:500;margin:10px 0 2px;color:var(--sec)}
.pick{display:flex;align-items:center;gap:10px;padding:7px 4px;border-radius:8px;min-width:0}.pick:hover{background:var(--chip)}
.pick input[type=checkbox]{width:18px;height:18px;flex:0 0 auto;accent-color:var(--primary)}
.pick .grow{min-width:0;flex:1}.pick .nm{white-space:normal;overflow-wrap:anywhere}
.pick .inp{max-width:240px;min-height:32px;padding:4px 8px;font-size:13px}
.lrow{display:grid;grid-template-columns:76px 84px minmax(0,1fr);gap:10px;align-items:center;padding:7px 0;border-top:1px solid var(--div)}.lrow:first-child{border-top:0}
.lrow .t{font-size:12px;color:var(--sec);white-space:nowrap}
.steps{display:grid;gap:12px}
.step{display:grid;grid-template-columns:36px minmax(0,1fr);gap:12px}
.num{width:34px;height:34px;border-radius:50%;background:var(--c);color:#fff;display:flex;align-items:center;justify-content:center;font-weight:700;box-shadow:var(--nglow) var(--c)}
:host([dark]) .num{color:#111}
.kv{display:grid;grid-template-columns:minmax(120px,max-content) minmax(0,1fr) auto;gap:6px 10px;align-items:center;margin:8px 0}
.kv .k{font-size:12px;color:var(--sec)}.kv .v{background:var(--chip);border-radius:8px;padding:6px 8px;min-width:0}
.ptab{width:100%;border-collapse:collapse}.ptab td{padding:6px 4px;border-top:1px solid var(--div);vertical-align:middle}.ptab tr:first-child td{border-top:0}
.ptab td:first-child{font-weight:500;white-space:nowrap}
.banner{border-radius:10px;padding:10px 12px;margin-bottom:12px;font-size:13px;background:color-mix(in srgb,var(--n-orange) 12%,var(--card));border:1px solid color-mix(in srgb,var(--n-orange) 40%,transparent)}
.dlgback{position:fixed;inset:0;background:rgba(0,0,0,.45);z-index:20;display:flex;align-items:center;justify-content:center;padding:16px}
.dlg{background:var(--card);color:var(--text);border-radius:16px;width:min(520px,100%);max-height:calc(100vh - 32px);overflow:auto;padding:18px;box-shadow:0 8px 30px rgba(0,0,0,.35)}
.dlg h2{margin:0 0 12px;font-size:18px;font-weight:500;display:flex;align-items:center;gap:8px}
.toast{position:fixed;left:50%;bottom:20px;transform:translateX(-50%);background:#323232;color:#fff;padding:10px 16px;border-radius:10px;z-index:30;font-size:13px;box-shadow:0 2px 8px rgba(0,0,0,.3);max-width:calc(100vw - 32px)}
details summary{cursor:pointer;list-style:none;display:flex;align-items:center;gap:8px}details summary::-webkit-details-marker{display:none}
details summary::after{content:"›";margin-left:auto;font-size:20px;line-height:1;color:var(--sec);transition:transform .15s;display:inline-flex;align-items:center;justify-content:center;width:24px;height:24px;flex:0 0 24px}details[open] summary::after{transform:rotate(90deg)}
.confirm{display:flex;gap:6px;align-items:center;flex-wrap:wrap;font-size:13px}
@media (max-width:640px){main{padding:10px 10px 40px}.kpis{grid-template-columns:repeat(3,minmax(0,1fr));gap:8px}.kpi{padding:10px}.kpi .v{font-size:20px}.tabs button .ic{display:none}.tabs button{padding:10px 9px}.kv{grid-template-columns:1fr auto}.kv .k{grid-column:1 / -1}.lrow{grid-template-columns:62px minmax(0,1fr)}.lrow .via{grid-column:2}.lrow .tx{grid-column:1 / -1}
.row .acts{width:100%;justify-content:flex-end}
.ptab,.ptab tbody{display:block}.ptab tr{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:2px 8px;padding:8px 0;border-top:1px solid var(--div);align-items:center}
.ptab tr:first-child,.ptab tr.hd+tr{border-top:0}.ptab tr.hd{display:none}.ptab td{border:0!important;padding:2px 0;min-width:0;overflow-wrap:anywhere;width:auto!important}.ptab td:first-child{grid-column:1 / -1;white-space:normal}.pick{flex-wrap:wrap}.pick .inp{max-width:none}.ttl small{display:none}}
`;

class LoxoneLightBridgePanel extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this.v = "overview";
    this.data = null;
    this.sel = null; // entry_id
    this.q = "";
    this.area = "";
    this.logf = "all";
    this.sugg = null;
    this.sugSel = {};
    this.imp = null;
    this.impSel = {};
    this.impEnt = {};
    this.impText = "";
    this.sugNames = {};
    this.sugOpen = false;
    this.impOpen = false;
    this.impErr = "";
    this.tpl = null;
    this.showSecret = false;
    this.confirmDel = "";
    this.dlg = null;
    this._timer = null;
    this.fxLight = "";
    this.fxVal = "0";
    this.fxBusy = false;
  }

  set hass(h) {
    const first = !this._hass;
    this._hass = h;
    const dark = !!(h.themes && h.themes.darkMode);
    this.toggleAttribute("dark", dark);
    if (first) {
      this.lang = String(h.language || (h.locale && h.locale.language) || "en").startsWith("de") ? "de" : "en";
      this.load();
    } else if (this.v === "overview" && !this.dlg) {
      this.renderMain();
    }
  }
  get hass() {
    return this._hass;
  }
  set narrow(n) {
    this._narrow = n;
    if (this.shadowRoot.querySelector(".appbar")) this.renderBar();
  }
  set panel(_p) {}

  connectedCallback() {
    this._timer = setInterval(() => {
      if (document.visibilityState === "visible" && (this.v === "overview" || this.v === "log") && !this.dlg) this.load(true);
    }, 3000);
  }
  disconnectedCallback() {
    clearInterval(this._timer);
  }

  t(k) {
    return (T[this.lang] || T.en)[k] || T.en[k] || k;
  }
  ws(type, extra = {}) {
    return this._hass.callWS({ type: `${DOMAIN}/${type}`, ...extra });
  }
  get bridge() {
    if (!this.data) return null;
    return this.data.bridges.find((b) => b.entry_id === this.sel) || this.data.bridges[0] || null;
  }

  async load(quiet) {
    try {
      this.data = await this.ws("state");
      if (!this.sel && this.data.bridges.length) this.sel = this.data.bridges[0].entry_id;
    } catch (e) {
      if (!quiet) this.toast(this.t("failed"));
      return;
    }
    if (!this.shadowRoot.querySelector(".appbar")) this.renderShell();
    else if (!quiet || this.v === "overview" || this.v === "log") this.renderMain();
    this.renderBar();
  }

  /* ---------- shell ---------- */
  renderShell() {
    this.shadowRoot.innerHTML = `<style>${CSS}</style><div class="appbar"></div><main id="main"></main><div id="dlg"></div><div id="toast"></div>`;
    this.shadowRoot.addEventListener("click", (e) => this.onClick(e));
    this.shadowRoot.addEventListener("input", (e) => this.onInput(e));
    this.shadowRoot.addEventListener("change", (e) => this.onChange(e));
    this.renderBar();
    this.renderMain();
  }

  renderBar() {
    const bar = this.shadowRoot.querySelector(".appbar");
    if (!bar) return;
    const tabs = [
      ["overview", "bulb"],
      ["lights", "list"],
      ["log", "log"],
      ["loxone", "box"],
    ];
    const bridges = (this.data && this.data.bridges) || [];
    const sel =
      bridges.length > 1
        ? `<select data-a="bridge" aria-label="${esc(this.t("miniserver"))}" style="width:auto;max-width:220px">${bridges
            .map((b) => `<option value="${esc(b.entry_id)}" ${b.entry_id === (this.bridge && this.bridge.entry_id) ? "selected" : ""}>${esc(b.title)}</option>`)
            .join("")}</select>`
        : "";
    const b = this.bridge;
    bar.innerHTML = `<div class="bar-top">${this._narrow ? `<button class="b ghost icon" data-a="menu" aria-label="${esc(this.t("menu"))}">${ic("menu")}</button>` : ""}
      ${LOGO}<div class="ttl"><h1>${esc(this.t("title"))}</h1><small>${esc(b ? `${this.t("miniserver")} ${b.miniserver} · ${b.lights.length} ${this.t("lights_n")}` : this.t("sub"))}</small></div>
      <div class="spc"></div>${sel}</div>
      <nav class="tabs" role="tablist">${tabs
        .map(([v, i]) => `<button role="tab" aria-selected="${this.v === v}" class="${this.v === v ? "active" : ""}" data-a="tab" data-v="${v}">${ic(i)}${esc(this.t("tab_" + v))}</button>`)
        .join("")}</nav>`;
  }

  renderMain() {
    const main = this.shadowRoot.getElementById("main");
    if (!main) return;
    const b = this.bridge;
    if (!this.data) {
      main.innerHTML = `<div class="empty">${esc(this.t("loading"))}</div>`;
      return;
    }
    if (!b) {
      main.innerHTML = `<div class="card empty"><div class="big">${esc(this.t("none_loaded"))}</div>${esc(this.t("none_loaded_hint"))}</div>`;
      return;
    }
    const s = main.querySelector('details[data-a="sug-open"]');
    if (s) this.sugOpen = s.open;
    const i = main.querySelector('details[data-a="imp-open"]');
    if (i) this.impOpen = i.open;
    main.innerHTML = this["view_" + this.v](b);
  }

  /* ---------- light state from Home Assistant ---------- */
  look(entityId) {
    const s = this._hass && this._hass.states[entityId];
    if (!s) return { name: entityId, on: false, txt: this.t("unavailable"), color: "", na: true };
    const a = s.attributes || {};
    const name = a.friendly_name || entityId;
    if (s.state === "unavailable" || s.state === "unknown") return { name, on: false, txt: this.t("unavailable"), color: "", na: true };
    if (s.state !== "on") return { name, on: false, txt: this.t("off"), color: "" };
    const pct = a.brightness != null ? Math.max(1, Math.round((a.brightness * 100) / 255)) : null;
    let color = "var(--n-yellow)";
    const parts = [this.t("on")];
    if (pct != null) parts.push(pct + " %");
    if (a.color_mode === "color_temp" && a.color_temp_kelvin) {
      parts.push(a.color_temp_kelvin + " K");
      const k = a.color_temp_kelvin;
      color = k < 3000 ? "#ffb347" : k < 4500 ? "#ffe0a3" : "#dbe9ff";
    } else if (Array.isArray(a.rgb_color) && ["hs", "xy", "rgb", "rgbw", "rgbww"].includes(a.color_mode)) {
      color = `rgb(${a.rgb_color.map((c) => Math.round(c)).join(",")})`;
      parts.push("RGB");
    }
    return { name, on: true, txt: parts.join(" · "), color };
  }
  areaOf(entityId) {
    const h = this._hass;
    const ent = h.entities && h.entities[entityId];
    let areaId = ent && ent.area_id;
    if (!areaId && ent && ent.device_id && h.devices && h.devices[ent.device_id]) areaId = h.devices[ent.device_id].area_id;
    const area = areaId && h.areas && h.areas[areaId];
    return area ? area.name : "";
  }

  /* ---------- views ---------- */
  view_overview(b) {
    const s = b.stats;
    const rej = Object.values(s.rejected || {}).reduce((x, y) => x + y, 0);
    const kpi = (l, v, c) => `<div class="kpi" style="--c:${c}"><div class="l">${esc(l)}</div><div class="v">${esc(v)}</div></div>`;
    const tr = b.transport;
    const conn = [
      [tr.receive_udp, "var(--n-cyan)", this.t("t_udp_in"), `${this.t("port")} ${tr.receive_port}${tr.listen_host ? " · " + tr.listen_host : ""}`],
      [tr.receive_http, "var(--n-violet)", this.t("t_http_in"), tr.http_only_miniserver ? this.t("only_ms") : this.t("every_device")],
      [tr.feedback_udp, "var(--n-lime)", this.t("t_udp_out"), `${b.miniserver} · ${this.t("port")} ${tr.feedback_port}`],
    ]
      .map(
        ([on, c, t, m]) =>
          `<div class="tr ${on ? "" : "offx"}" style="--c:${c}"><span class="d"></span><div style="min-width:0"><b>${esc(t)}</b><div class="m">${esc(on ? this.t("on") + " · " + m : this.t("off"))}</div></div></div>`
      )
      .join("");
    const tiles = b.lights.length
      ? `<div class="tiles">${b.lights.map((l) => this.tile(l)).join("")}</div>`
      : `<div class="card empty"><div class="orb">${ic("bulb")}</div><div class="big">${esc(this.t("no_lights"))}</div><p>${esc(this.t("no_lights_hint"))}</p>
         <button class="b p" data-a="tab" data-v="lights">${ic("plus")}${esc(this.t("add_lights"))}</button></div>`;
    return `<div class="kpis">${kpi(this.t("k_lights"), b.lights.length, "var(--n-yellow)")}${kpi(this.t("k_received"), s.received, "var(--n-cyan)")}
      ${kpi(this.t("k_applied"), s.applied, "var(--n-teal)")}${kpi(this.t("k_sent"), s.feedback, "var(--n-lime)")}${kpi(this.t("k_rejected"), rej, rej ? "var(--n-red)" : "var(--div)")}</div>
      <div class="card"><h2>${esc(this.t("connection"))}<span class="spc"></span><button class="b sm" data-a="options">${ic("gear")}${esc(this.t("change"))}</button></h2>
      <div class="conn" style="margin-top:10px">${conn}</div></div>
      <div class="sec">${esc(this.t("tab_lights"))}</div>${tiles}`;
  }

  tile(l) {
    const lk = this.look(l.entity_id);
    const onVal = l.kind === "switch" ? "1" : "100";
    return `<div class="tile ${lk.on ? "" : "off"}" style="--lc:${lk.color || "var(--div)"}">
      <div class="th"><div class="orb">${ic("bulb")}</div><div class="grow"><div class="nm" title="${esc(lk.name)}">${esc(lk.name)}</div>
      <div class="st">${esc(lk.txt)}</div></div></div>
      <div class="lv"><span class="pill mono" style="--c:var(--n-cyan)">${esc(l.name)}</span></div>
      <div class="lv">${esc(this.t("last_from_lox"))}: <span class="mono">${esc(l.last_value != null ? l.last_value : this.t("never"))}</span></div>
      ${l.effect ? `<div class="lv">${esc(this.t("effect"))}: <span class="mono">${esc(l.effect)}</span>${l.tempo ? ` · ${esc(this.t("tempo"))} ${esc(l.tempo)}` : ""}</div>` : ""}
      <div class="tfoot"><button class="b sm" data-a="test" data-n="${esc(l.name)}" data-val="${onVal}" ${lk.na ? "disabled" : ""}>${esc(this.t("btn_on"))}</button>
      <button class="b sm" data-a="test" data-n="${esc(l.name)}" data-val="0" ${lk.na ? "disabled" : ""}>${esc(this.t("btn_off"))}</button><span class="spc"></span>
      <button class="b sm ghost" data-a="send" data-n="${esc(l.name)}" ${!this.bridge.transport.feedback_udp || lk.na ? "disabled" : ""}>${ic("send")}${esc(this.t("btn_send"))}</button></div></div>`;
  }

  kindLabel(k) {
    return this.t("kind_" + k);
  }

  view_lights(b) {
    const q = this.q.toLowerCase();
    const rows = b.lights
      .map((l) => ({ l, lk: this.look(l.entity_id), area: this.areaOf(l.entity_id) }))
      .filter((x) => !this.area || (this.area === "-" ? !x.area : x.area === this.area))
      .filter((x) => !q || (x.l.name + " " + x.l.entity_id + " " + x.lk.name + " " + x.area).toLowerCase().includes(q));
    const areas = [...new Set(b.lights.map((l) => this.areaOf(l.entity_id)))].sort();
    const chips =
      areas.length > 1 || (areas.length === 1 && areas[0])
        ? `<div class="filters"><button class="ch ${!this.area ? "on" : ""}" data-a="area" data-v="">${esc(this.t("all_areas"))}</button>${areas
            .map((a) => `<button class="ch ${this.area === (a || "-") ? "on" : ""}" data-a="area" data-v="${esc(a || "-")}">${esc(a || this.t("no_area"))}</button>`)
            .join("")}</div>`
        : "";
    const list = rows.length
      ? rows
          .map(({ l, lk, area }) => {
            const del =
              this.confirmDel === l.subentry_id
                ? `<span class="confirm">${esc(this.t("really_delete"))}<button class="b sm no" data-a="del-yes" data-id="${esc(l.subentry_id)}">${esc(this.t("yes"))}</button><button class="b sm" data-a="del-no">${esc(this.t("no"))}</button></span>`
                : `<button class="b sm" data-a="edit" data-id="${esc(l.subentry_id)}">${ic("edit")}${esc(this.t("edit"))}</button><button class="b sm icon no" data-a="del" data-id="${esc(l.subentry_id)}" aria-label="${esc(this.t("delete"))}" title="${esc(this.t("delete"))}">${ic("trash")}</button>`;
            return `<div class="row" style="--lc:${lk.on ? lk.color : "var(--chip)"}"><span class="dot"></span><div class="grow"><div class="nm" style="white-space:normal;overflow-wrap:anywhere">${esc(lk.name)}</div>
              <div class="meta"><span class="pill mono" style="--c:var(--n-cyan)">${esc(l.name)}</span><span class="pill" style="--c:var(--n-violet)">${esc(this.kindLabel(l.kind))}</span></div>
              <details class="ldet"><summary>${esc(this.t("details"))}</summary>
              <div class="lv">${area ? `${esc(area)} · ` : ""}${esc(this.t("transition"))} ${esc(l.transition)} ${esc(this.t("s"))}${l.feedback ? ` · ${esc(this.t("feedback"))}` : ""}</div>
              ${l.has_effects ? `<div class="lv" style="margin-top:4px">${esc(this.t(l.effects && l.effects.length ? "fx_names" : "fx_hue"))}${l.effects && l.effects.length ? `: <span class="mono">${esc(l.effects.join(", "))}</span>` : ""}</div>` : ""}
              <div class="mono" style="color:var(--sec);margin-top:2px">${esc(l.entity_id)}</div></details></div><div class="acts">${del}</div></div>`;
          })
          .join("")
      : `<div class="empty">${esc(b.lights.length ? "–" : this.t("no_lights"))}</div>`;
    return `<div class="card"><div class="tools"><input class="inp" type="search" data-a="q" placeholder="${esc(this.t("search"))}" value="${esc(this.q)}" aria-label="${esc(this.t("search"))}">
      <button class="b p" data-a="add">${ic("plus")}${esc(this.t("add_light"))}</button></div>${chips}<div>${list}</div></div>
      ${this.view_suggestions()}${this.view_import()}`;
  }

  view_suggestions() {
    const items = this.sugg;
    let body;
    if (items == null) body = `<div class="empty">${esc(this.t("loading"))}</div>`;
    else if (!items.length) body = `<div class="empty">${ic("check")} ${esc(this.t("sug_none"))}</div>`;
    else {
      const groups = {};
      items.forEach((s) => (groups[s.area || ""] = groups[s.area || ""] || []).push(s));
      const n = Object.values(this.sugSel).filter(Boolean).length;
      body =
        `<div class="bs" style="margin-bottom:6px"><button class="b sm" data-a="sug-all">${esc(this.t("select_all"))}</button>
         <button class="b sm p" data-a="sug-add" ${n ? "" : "disabled"}>${ic("plus")}${esc(this.t("add_selected"))} (${n})</button></div>` +
        Object.keys(groups)
          .sort((a, b) => (a || "~").localeCompare(b || "~"))
          .map(
            (a) =>
              `<div class="grp"><h3>${esc(a || this.t("no_area"))}</h3>${groups[a]
                .map(
                  (s) => `<label class="pick"><input type="checkbox" data-a="sug-sel" data-e="${esc(s.entity_id)}" ${this.sugSel[s.entity_id] ? "checked" : ""}>
                <div class="grow"><div class="nm">${esc(s.label)}</div><div class="mono" style="color:var(--sec)">${esc(s.entity_id)}</div></div>
                <input class="inp mono" data-a="sug-name" data-e="${esc(s.entity_id)}" value="${esc(s.name)}" aria-label="${esc(this.t("f_name"))}"></label>`
                )
                .join("")}</div>`
          )
          .join("");
    }
    return `<details class="card" ${this.sugOpen ? "open" : ""} data-a="sug-open"><summary><h2>${ic("wand")}${esc(this.t("sug_title"))}</h2></summary>
      <p class="hint" style="margin-top:6px">${esc(this.t("sug_hint"))}</p>${body}</details>`;
  }

  view_import() {
    let res = "";
    if (this.impErr) res = `<div class="banner" role="alert">${esc(this.t("imp_err_" + this.impErr))}</div>`;
    if (this.imp && this.imp.length) {
      const lights = Object.keys(this._hass.states).filter((e) => e.startsWith("light.")).sort();
      const n = this.imp.filter((c) => this.impSel[c.name] && (this.impEnt[c.name] || c.entity_id)).length;
      res += `<table class="ptab">${this.imp
        .map((c) => {
          const m = c.exists ? ["imp_exists", "var(--n-orange)"] : c.match === "id" ? ["imp_found_id", "var(--n-lime)"] : c.match === "name" ? ["imp_found_name", "var(--n-teal)"] : ["imp_not_found", "var(--n-red)"];
          const cur = this.impEnt[c.name] || c.entity_id;
          return `<tr><td><label class="pick" style="padding:0"><input type="checkbox" data-a="imp-sel" data-n="${esc(c.name)}" ${this.impSel[c.name] ? "checked" : ""} ${c.exists ? "disabled" : ""}><span class="mono">${esc(c.name)}</span></label></td>
            <td><span class="pill" style="--c:${m[1]}">${esc(this.t(m[0]))}</span></td>
            <td style="width:45%"><select data-a="imp-ent" data-n="${esc(c.name)}" aria-label="${esc(this.t("f_light"))}" ${c.exists ? "disabled" : ""}><option value="">${esc(this.t("choose"))}</option>${lights
              .map((e) => `<option value="${esc(e)}" ${e === cur ? "selected" : ""}>${esc(this.look(e).name)}</option>`)
              .join("")}</select></td></tr>`;
        })
        .join("")}</table><div class="bs" style="margin-top:10px"><button class="b p" data-a="imp-take" ${n ? "" : "disabled"}>${ic("check")}${esc(this.t("imp_take"))} (${n})</button></div>`;
    }
    return `<details class="card" ${this.impOpen ? "open" : ""} data-a="imp-open"><summary><h2>${ic("upload")}${esc(this.t("imp_title"))}</h2></summary>
      <p class="hint" style="margin-top:6px">${esc(this.t("imp_hint"))}</p>
      <div class="bs" style="margin-bottom:8px"><label class="b">${ic("upload")}${esc(this.t("imp_file"))}<input type="file" accept=".json,application/json" data-a="imp-file" hidden></label></div>
      <textarea data-a="imp-text" placeholder="${esc(this.t("imp_paste"))}" aria-label="${esc(this.t("imp_paste"))}">${esc(this.impText || "")}</textarea>
      <div class="bs" style="margin:8px 0 10px"><button class="b" data-a="imp-check" ${this.impText ? "" : "disabled"}>${esc(this.t("imp_check"))}</button></div>${res}</details>`;
  }

  view_log(b) {
    const f = this.logf;
    const cls = (m) => (m.via === "feedback" ? "fb" : m.via === "test" ? "test" : m.status === "ok" ? "cmd" : "rej");
    const rows = (b.log || []).filter((m) => f === "all" || cls(m) === f);
    const now = Date.now() / 1000;
    const ago = (t) => {
      const d = Math.max(0, Math.round(now - t));
      return d < 60 ? `${d} ${this.t("ago_s")}` : d < 3600 ? `${Math.round(d / 60)} ${this.t("ago_m")}` : `${Math.round(d / 3600)} ${this.t("ago_h")}`;
    };
    const viaC = { udp: "var(--n-cyan)", http: "var(--n-violet)", test: "var(--n-orange)", feedback: "var(--n-lime)" };
    const chips = [
      ["all", "log_all"],
      ["cmd", "log_cmd"],
      ["fb", "log_fb"],
      ["rej", "log_rej"],
      ["test", "log_test"],
    ]
      .map(([v, k]) => `<button class="ch ${f === v ? "on" : ""}" data-a="logf" data-v="${v}">${esc(this.t(k))}</button>`)
      .join("");
    const list = rows.length
      ? rows
          .map((m) => {
            const bad = m.status !== "ok" && m.status !== "sent";
            return `<div class="lrow"><span class="t" title="${esc(new Date(m.time * 1000).toLocaleString())}">${esc(ago(m.time))}</span>
            <span class="via"><span class="pill ${bad ? "" : "f"}" style="--c:${bad ? "var(--n-red)" : viaC[m.via] || "var(--sec)"}">${esc(this.t("via_" + m.via))}</span></span>
            <span class="tx"><span class="mono">${esc(m.text)}</span>${bad ? ` <span class="pill" style="--c:var(--n-red)">${esc(this.t("r_" + m.status))}</span>` : ""}</span></div>`;
          })
          .join("")
      : `<div class="empty">${esc(this.t("log_empty"))}</div>`;
    return `<div class="card"><div class="filters">${chips}<span class="spc"></span><button class="b sm ghost" data-a="refresh">${ic("refresh")}${esc(this.t("refresh"))}</button></div>${list}</div>`;
  }

  view_loxone(b) {
    const tr = b.transport;
    const tpl = this.tpl && this.tpl.entry === b.entry_id ? this.tpl.data : null;
    if (!tpl) {
      this.loadTemplates(b.entry_id);
      return `<div class="empty">${esc(this.t("loading"))}</div>`;
    }
    const host = tr.listen_host || "<HA>";
    const secret = tpl.webhook_path || "";
    const shown = this.showSecret ? secret : secret.replace(/[0-9a-f]{32}/, "••••••••");
    const kv = (k, v, copy) =>
      `<span class="k">${esc(k)}</span><span class="v mono">${esc(v)}</span>${copy != null ? `<button class="b sm ghost" data-a="copy" data-c="${esc(copy)}" aria-label="${esc(this.t("copy"))}">${ic("copy")}${esc(this.t("copy"))}</button>` : "<span></span>"}`;
    const dl = (key, file) => `<button class="b sm" data-a="dl" data-k="${key}" data-f="${file}">${ic("down")}${esc(this.t("lx_download"))} ${esc(file)}</button>`;
    const step1 = [
      tr.receive_udp
        ? `<div class="sec" style="margin-top:6px">UDP</div><div class="kv">${kv(this.t("lx_udp_addr"), `/dev/udp/${host}/${tr.receive_port}`, `/dev/udp/${host}/${tr.receive_port}`)}${kv(this.t("lx_cmd"), `${b.prefix};<name>;<v>`, null)}</div><div class="bs">${dl("virtual_out_udp_xml", "virtual_out_udp.xml")}</div>`
        : "",
      tr.receive_http
        ? `<div class="sec">HTTP</div><div class="kv">${kv(this.t("lx_http_addr"), tpl.base_url, tpl.base_url)}${kv(this.t("lx_cmd"), `${shown}?n=<name>&v=<v>`, `${secret}?n=<name>&v=<v>`)}</div>
           <div class="bs"><button class="b sm ghost" data-a="secret">${esc(this.showSecret ? this.t("lx_hide") : this.t("lx_show"))}</button>${dl("virtual_out_http_xml", "virtual_out_http.xml")}</div><p class="hint" style="margin-top:6px">${esc(this.t("lx_secret"))}</p>`
        : "",
    ].join("");
    const step2 = tr.feedback_udp
      ? `<div class="kv">${kv(this.t("lx_in_port"), tr.feedback_port, String(tr.feedback_port))}${kv(this.t("lx_sender"), tr.listen_host || "–", tr.listen_host || "")}${kv(this.t("lx_in_check"), `${b.prefix};<name>;\\v`, null)}</div><div class="bs">${dl("virtual_in_udp_xml", "virtual_in_udp.xml")}</div>`
      : `<p class="hint">${esc(this.t("lx_off"))}</p>`;
    const cp = (v) => `<button class="b sm ghost icon" data-a="copy" data-c="${esc(v)}" aria-label="${esc(this.t("copy"))}" title="${esc(this.t("copy"))}">${ic("copy")}</button>`;
    const per = b.lights.length
      ? `<div class="card"><h2>${esc(this.t("lx_per_light"))}</h2><div class="ptwrap"><table class="ptab"><tr class="hd"><td>${esc(this.t("f_name"))}</td>${tr.receive_udp ? `<td>${esc(this.t("lx_cmd"))} (UDP)</td><td></td>` : ""}${tr.feedback_udp ? `<td>${esc(this.t("lx_in_check"))}</td><td></td>` : ""}</tr>${b.lights
          .map((l) => {
            const out = `${b.prefix};${l.name};<v>`;
            const inn = `${b.prefix};${l.name};\\v`;
            const row = `<tr><td class="mono">${esc(l.name)}</td>${tr.receive_udp ? `<td class="mono sec2">${esc(out)}</td><td>${cp(out)}</td>` : ""}${tr.feedback_udp ? `<td class="mono sec2">${esc(inn)}</td><td>${cp(inn)}</td>` : ""}</tr>`;
            const fx = (ch) => {
              const cmd = `${b.prefix};${l.name}#${ch};<v>`;
              return `<tr><td class="mono">${esc(l.name)}#${ch}</td>${tr.receive_udp ? `<td class="mono sec2">${esc(cmd)}</td><td>${cp(cmd)}</td>` : ""}${tr.feedback_udp ? "<td></td><td></td>" : ""}</tr>`;
            };
            return row + (l.has_effects ? fx("fx") + fx("tempo") : "");
          })
          .join("")}</table></div></div>`
      : "";
    const step = (n, c, title, body) => `<div class="step"><div class="num" style="--c:${c}">${n}</div><div style="min-width:0"><h2 style="font-size:15px;font-weight:500;margin:6px 0">${esc(title)}</h2>${body}</div></div>`;
    return `<div class="card"><p class="hint">${esc(this.t("lx_intro"))}</p><div class="steps">
      ${step(1, "var(--n-cyan)", this.t("lx_step1"), step1 || `<p class="hint">${esc(this.t("lx_off"))}</p>`)}
      ${step(2, "var(--n-lime)", this.t("lx_step2"), step2)}
      ${step(3, "var(--n-mag)", this.t("lx_step3"), `<p style="margin:0 0 6px">${esc(this.t("lx_import_steps"))}</p><p class="hint">${esc(this.t("lx_check_import"))}</p>`)}</div></div>${this.view_effects(b)}${per}`;
  }

  /* ---------- effects: table value → effect and one test ---------- */
  fxLights(b) {
    return b.lights.filter((l) => l.has_effects);
  }
  fxChoices(b, l) {
    const rows = b.effect_table || [];
    const known = (l && l.effects) || [];
    const fit = rows.filter((r) => known.includes(r.effect));
    return fit.length ? fit : rows;
  }
  view_effects(b) {
    const rows = b.effect_table || [];
    const lights = this.fxLights(b);
    const table = `<details style="margin-top:8px"><summary><span>${esc(this.t("fx_table"))} (${rows.length})</span></summary><div class="ptwrap"><table class="ptab">
      <tr class="hd"><td>${esc(this.t("fx_value"))}</td><td>${esc(this.t("effect"))}</td></tr>${rows
        .map((r) => `<tr><td class="mono">${esc(r.value)}</td><td class="mono">${esc(r.effect)}</td></tr>`)
        .join("")}</table></div></details>`;
    let form;
    if (!lights.length) {
      form = `<p class="hint" style="margin-top:12px">${esc(this.t("fx_no_lights"))}</p><div class="bs"><button class="b ghost" data-a="tab" data-v="lights">${ic("list")}${esc(this.t("fx_go_lights"))}</button></div>`;
    } else {
      const cur = lights.find((l) => l.name === this.fxLight) || lights[0];
      const choices = this.fxChoices(b, cur);
      const val = choices.some((r) => String(r.value) === String(this.fxVal)) ? String(this.fxVal) : "0";
      const lightField =
        lights.length > 1
          ? `<div class="field"><label for="fx-light">${esc(this.t("fx_light"))}</label><select id="fx-light" data-a="fx-light">${lights
              .map((l) => `<option value="${esc(l.name)}" ${l === cur ? "selected" : ""}>${esc(this.look(l.entity_id).name)}</option>`)
              .join("")}</select></div>`
          : `<div class="field"><label>${esc(this.t("fx_light"))}</label><div>${esc(this.look(cur.entity_id).name)}</div></div>`;
      form = `<div style="margin-top:12px">${lightField}
        <div class="field"><label for="fx-val">${esc(this.t("effect"))}</label><select id="fx-val" data-a="fx-val"><option value="0">${esc(this.t("fx_none"))}</option>${choices
          .map((r) => `<option value="${esc(r.value)}" ${String(r.value) === val ? "selected" : ""}>${esc(r.effect)} (${esc(r.value)})</option>`)
          .join("")}</select></div>
        <div class="bs"><button class="b p" data-a="fx-test" data-n="${esc(cur.name)}" ${this.fxBusy ? "disabled" : ""}>${ic("spark")}${esc(this.t("fx_test"))}</button></div></div>`;
    }
    return `<div class="card"><h2>${ic("spark")}${esc(this.t("fx_title"))}<span class="spc"></span><button class="b sm ghost" data-a="options">${ic("gear")}${esc(this.t("fx_change"))}</button></h2>
      <p class="hint">${esc(this.t("fx_hint"))}</p>${table}${form}</div>`;
  }

  async loadTemplates(entry) {
    if (this._tplLoading) return;
    this._tplLoading = true;
    try {
      this.tpl = { entry, data: await this.ws("templates", { entry_id: entry }) };
    } catch (e) {
      this.toast(this.t("failed"));
    }
    this._tplLoading = false;
    if (this.v === "loxone") this.renderMain();
  }

  async loadSuggestions() {
    const b = this.bridge;
    if (!b) return;
    try {
      const r = await this.ws("suggestions", { entry_id: b.entry_id });
      this.sugg = r.items;
      this.sugNames = {};
      this.sugg.forEach((s) => (this.sugNames[s.entity_id] = s.name));
    } catch (e) {
      this.sugg = [];
    }
    if (this.v === "lights") this.renderMain();
  }

  /* ---------- dialog: add / change one light ---------- */
  openDialog(sub) {
    const b = this.bridge;
    const l = sub ? b.lights.find((x) => x.subentry_id === sub) : null;
    this.dlg = {
      sub: sub || null,
      name: l ? l.name : "",
      entity_id: l ? l.entity_id : "",
      kind: l ? l.kind : "auto",
      transition: l ? l.transition : 0.4,
      feedback: l ? l.feedback : true,
      errors: {},
      touched: !!l,
    };
    this.renderDialog();
  }
  renderDialog() {
    const host = this.shadowRoot.getElementById("dlg");
    const d = this.dlg;
    if (!d) {
      host.innerHTML = "";
      return;
    }
    const lights = Object.keys(this._hass.states)
      .filter((e) => e.startsWith("light."))
      .map((e) => ({ e, n: this.look(e).name, a: this.areaOf(e) }))
      .sort((x, y) => (x.a || "~").localeCompare(y.a || "~") || x.n.localeCompare(y.n));
    const groups = {};
    lights.forEach((x) => (groups[x.a] = groups[x.a] || []).push(x));
    const opts = Object.keys(groups)
      .map(
        (a) =>
          `<optgroup label="${esc(a || this.t("no_area"))}">${groups[a].map((x) => `<option value="${esc(x.e)}" ${x.e === d.entity_id ? "selected" : ""}>${esc(x.n)}</option>`).join("")}</optgroup>`
      )
      .join("");
    const err = (k) => (d.errors[k] ? `<div class="e" role="alert">${esc(this.t("e_" + d.errors[k]))}</div>` : "");
    host.innerHTML = `<div class="dlgback" data-a="dlg-back"><div class="dlg" role="dialog" aria-modal="true" aria-label="${esc(this.t(d.sub ? "dlg_edit" : "dlg_add"))}">
      <h2>${ic(d.sub ? "edit" : "plus")}${esc(this.t(d.sub ? "dlg_edit" : "dlg_add"))}<span class="spc"></span><button class="b ghost icon" data-a="dlg-close" aria-label="${esc(this.t("cancel"))}">${ic("close")}</button></h2>
      ${err("base")}
      <div class="field"><label for="f-ent">${esc(this.t("f_light"))}</label><select id="f-ent" data-a="f-ent"><option value="">${esc(this.t("choose"))}</option>${opts}</select><div class="h">${esc(this.t("f_light_h"))}</div>${err("entity_id")}</div>
      <div class="field"><label for="f-name">${esc(this.t("f_name"))}</label><input id="f-name" class="inp mono" data-a="f-name" value="${esc(d.name)}" maxlength="40" autocomplete="off"><div class="h">${esc(this.t("f_name_h"))}</div>${err("name")}</div>
      <div class="field"><label for="f-kind">${esc(this.t("kind"))}</label><select id="f-kind" data-a="f-kind">${["auto", "switch", "dimmer", "color"]
        .map((k) => `<option value="${k}" ${k === d.kind ? "selected" : ""}>${esc(this.t("kind_" + k))}</option>`)
        .join("")}</select><div class="h">${esc(this.t("kind_" + d.kind + "_h"))}</div></div>
      <div class="field"><label for="f-tr">${esc(this.t("transition"))} (${esc(this.t("s"))})</label><input id="f-tr" class="inp" type="number" min="0" max="10" step="0.1" data-a="f-tr" value="${esc(d.transition)}"><div class="h">${esc(this.t("f_transition_h"))}</div></div>
      <div class="field"><div class="switchrow"><label class="switch"><input type="checkbox" data-a="f-fb" ${d.feedback ? "checked" : ""} aria-label="${esc(this.t("feedback"))}"><span></span></label><span>${esc(this.t("feedback"))}</span></div><div class="h">${esc(this.t("f_feedback_h"))}</div></div>
      <div class="bs" style="justify-content:flex-end"><button class="b" data-a="dlg-close">${esc(this.t("cancel"))}</button><button class="b p" data-a="dlg-save">${ic("check")}${esc(this.t("save"))}</button></div>
      </div></div>`;
  }

  async saveDialog() {
    const d = this.dlg;
    const b = this.bridge;
    const payload = { entry_id: b.entry_id, name: d.name.trim(), entity_id: d.entity_id, kind: d.kind, transition: Number(d.transition) || 0, feedback: !!d.feedback };
    if (d.sub) payload.subentry_id = d.sub;
    if (!payload.entity_id) {
      d.errors = { entity_id: "bad_entity" };
      return this.renderDialog();
    }
    try {
      const r = await this.ws("light/save", payload);
      if (!r.ok) {
        d.errors = r.errors || {};
        return this.renderDialog();
      }
    } catch (e) {
      d.errors = { name: "bad_name" };
      return this.renderDialog();
    }
    this.dlg = null;
    this.renderDialog();
    this.toast(this.t("saved"));
    this.afterChange();
  }

  afterChange() {
    // the bridge restarts after a change (about 1 s); load again after that
    this.sugg = null;
    setTimeout(() => this.load().then(() => this.v === "lights" && this.loadSuggestions()), 1800);
  }

  /* ---------- events ---------- */
  async onClick(e) {
    const el = e.target.closest("[data-a]");
    if (!el) return;
    const a = el.dataset.a;
    const b = this.bridge;
    if (a === "tab") {
      this.v = el.dataset.v;
      this.confirmDel = "";
      this.renderBar();
      this.renderMain();
      if (this.v === "lights" && this.sugg == null) this.loadSuggestions();
      if (this.v === "overview" || this.v === "log") this.load(true);
    } else if (a === "menu") {
      this.dispatchEvent(new Event("hass-toggle-menu", { bubbles: true, composed: true }));
    } else if (a === "options") {
      history.pushState(null, "", `/config/integrations/integration/${DOMAIN}`);
      window.dispatchEvent(new CustomEvent("location-changed"));
    } else if (a === "test") {
      const r = await this.ws("test", { entry_id: b.entry_id, name: el.dataset.n, value: el.dataset.val }).catch(() => ({ ok: false }));
      this.toast(r.ok ? this.t("switched") : this.t("failed"));
      setTimeout(() => this.load(true), 600);
    } else if (a === "fx-test") {
      const sel = this.shadowRoot.getElementById("fx-val");
      const value = sel ? sel.value : "0";
      this.fxBusy = true;
      el.disabled = true;
      const r = await this.ws("test", { entry_id: b.entry_id, name: `${el.dataset.n}#fx`, value }).catch(() => ({ ok: false }));
      this.fxBusy = false;
      el.disabled = false;
      this.toast(r.ok ? this.t(value === "0" ? "fx_stopped" : "fx_started") : this.t("fx_failed"));
    } else if (a === "send") {
      const r = await this.ws("send_state", { entry_id: b.entry_id, name: el.dataset.n }).catch(() => ({ ok: false }));
      this.toast(r.ok ? `${this.t("sent")}: ${r.value}` : this.t("failed"));
      setTimeout(() => this.load(true), 400);
    } else if (a === "area") {
      this.area = el.dataset.v;
      this.renderMain();
    } else if (a === "add") {
      this.openDialog(null);
    } else if (a === "edit") {
      this.openDialog(el.dataset.id);
    } else if (a === "del") {
      this.confirmDel = el.dataset.id;
      this.renderMain();
    } else if (a === "del-no") {
      this.confirmDel = "";
      this.renderMain();
    } else if (a === "del-yes") {
      this.confirmDel = "";
      const r = await this.ws("light/delete", { entry_id: b.entry_id, subentry_id: el.dataset.id }).catch(() => null);
      this.toast(r ? this.t("deleted") : this.t("failed"));
      this.afterChange();
    } else if (a === "dlg-close" || (a === "dlg-back" && e.target === el)) {
      this.dlg = null;
      this.renderDialog();
    } else if (a === "dlg-save") {
      this.saveDialog();
    } else if (a === "sug-all") {
      const all = (this.sugg || []).every((s) => this.sugSel[s.entity_id]);
      (this.sugg || []).forEach((s) => (this.sugSel[s.entity_id] = !all));
      this.renderMain();
    } else if (a === "sug-add") {
      const items = (this.sugg || []).filter((s) => this.sugSel[s.entity_id]).map((s) => ({ name: (this.sugNames[s.entity_id] || s.name).trim(), entity_id: s.entity_id }));
      const r = await this.ws("light/add_many", { entry_id: b.entry_id, items }).catch(() => null);
      this.toast(r ? `${r.added.length} ${this.t("added")}` + (r.failed.length ? ` · ${r.failed.length} ✕` : "") : this.t("failed"));
      this.sugSel = {};
      this.afterChange();
    } else if (a === "imp-check") {
      const r = await this.ws("import", { entry_id: b.entry_id, text: this.impText || "" }).catch(() => ({ ok: false, error: "not_json", items: [] }));
      this.impErr = r.ok ? "" : r.error;
      this.imp = r.items;
      this.impSel = {};
      this.impEnt = {};
      this.imp.forEach((c) => (this.impSel[c.name] = !c.exists && !!c.entity_id));
      this.renderMain();
    } else if (a === "imp-take") {
      const items = this.imp.filter((c) => this.impSel[c.name] && (this.impEnt[c.name] || c.entity_id)).map((c) => ({ name: c.name, entity_id: this.impEnt[c.name] || c.entity_id }));
      const r = await this.ws("light/add_many", { entry_id: b.entry_id, items }).catch(() => null);
      this.toast(r ? `${r.added.length} ${this.t("added")}` + (r.failed.length ? ` · ${r.failed.length} ✕` : "") : this.t("failed"));
      this.imp = null;
      this.impText = "";
      this.afterChange();
    } else if (a === "logf") {
      this.logf = el.dataset.v;
      this.renderMain();
    } else if (a === "refresh") {
      this.load();
    } else if (a === "secret") {
      this.showSecret = !this.showSecret;
      this.renderMain();
    } else if (a === "copy") {
      this.copy(el.dataset.c);
    } else if (a === "dl") {
      const tpl = this.tpl && this.tpl.data;
      if (!tpl) return;
      const blob = new Blob([tpl[el.dataset.k]], { type: "application/xml" });
      const link = document.createElement("a");
      link.href = URL.createObjectURL(blob);
      link.download = el.dataset.f;
      link.click();
      setTimeout(() => URL.revokeObjectURL(link.href), 2000);
    }
  }

  onInput(e) {
    const el = e.target;
    const a = el.dataset && el.dataset.a;
    if (a === "q") {
      this.q = el.value;
      const pos = el.selectionStart;
      this.renderMain();
      const n = this.shadowRoot.querySelector('[data-a="q"]');
      if (n) {
        n.focus();
        n.setSelectionRange(pos, pos);
      }
    } else if (a === "f-name") {
      this.dlg.name = el.value;
      this.dlg.touched = true;
    } else if (a === "f-tr") {
      this.dlg.transition = el.value;
    } else if (a === "sug-name") {
      this.sugNames[el.dataset.e] = el.value;
    } else if (a === "imp-text") {
      this.impText = el.value;
      const btn = this.shadowRoot.querySelector('[data-a="imp-check"]');
      if (btn) btn.disabled = !el.value;
    }
  }

  onChange(e) {
    const el = e.target;
    const a = el.dataset && el.dataset.a;
    if (a === "bridge") {
      this.sel = el.value;
      this.sugg = null;
      this.tpl = null;
      this.renderBar();
      this.renderMain();
      if (this.v === "lights") this.loadSuggestions();
    } else if (a === "f-ent") {
      this.dlg.entity_id = el.value;
      if (!this.dlg.touched || !this.dlg.name) {
        const area = this.areaOf(el.value);
        let n = this.look(el.value).name;
        if (area && n.toLowerCase().startsWith(area.toLowerCase())) n = n.slice(area.length).trim() || n;
        this.dlg.name = el.value ? slug(area, n) : "";
      }
      this.renderDialog();
    } else if (a === "fx-light") {
      this.fxLight = el.value;
      this.fxVal = "0";
      this.renderMain();
    } else if (a === "fx-val") {
      this.fxVal = el.value;
    } else if (a === "f-kind") {
      this.dlg.kind = el.value;
      this.renderDialog();
    } else if (a === "f-fb") {
      this.dlg.feedback = el.checked;
    } else if (a === "sug-sel") {
      this.sugSel[el.dataset.e] = el.checked;
      const n = Object.values(this.sugSel).filter(Boolean).length;
      const btn = this.shadowRoot.querySelector('[data-a="sug-add"]');
      if (btn) {
        btn.disabled = !n;
        btn.lastChild.textContent = `${this.t("add_selected")} (${n})`;
      }
    } else if (a === "imp-sel" || a === "imp-ent") {
      if (a === "imp-sel") this.impSel[el.dataset.n] = el.checked;
      else {
        this.impEnt[el.dataset.n] = el.value;
        if (el.value) this.impSel[el.dataset.n] = true;
      }
      this.renderMain();
    } else if (a === "imp-file") {
      const file = el.files && el.files[0];
      if (!file) return;
      if (file.size > 512 * 1024) {
        this.impErr = "too_big";
        return this.renderMain();
      }
      file.text().then((t) => {
        this.impText = t;
        this.impErr = "";
        this.renderMain();
      });
    }
  }

  copy(text) {
    const done = () => this.toast(this.t("copied"));
    if (navigator.clipboard && window.isSecureContext) {
      navigator.clipboard.writeText(text).then(done, () => this.copyFallback(text, done));
    } else this.copyFallback(text, done);
  }
  copyFallback(text, done) {
    const ta = document.createElement("textarea");
    ta.value = text;
    ta.style.position = "fixed";
    ta.style.opacity = "0";
    this.shadowRoot.appendChild(ta);
    ta.select();
    try {
      document.execCommand("copy");
      done();
    } catch (e) {
      this.toast(this.t("failed"));
    }
    ta.remove();
  }

  toast(msg) {
    const el = this.shadowRoot.getElementById("toast");
    if (!el) return;
    el.innerHTML = `<div class="toast" role="status">${esc(msg)}</div>`;
    clearTimeout(this._tt);
    this._tt = setTimeout(() => (el.innerHTML = ""), 2600);
  }
}

if (!customElements.get("loxone-light-bridge-panel")) customElements.define("loxone-light-bridge-panel", LoxoneLightBridgePanel);
