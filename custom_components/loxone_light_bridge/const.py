"""Constants of the Loxone Light Bridge integration."""

from __future__ import annotations

DOMAIN = "loxone_light_bridge"
VERSION = "0.6.1"
PLATFORMS = ["sensor"]

# setup (entry.data)
CONF_MINISERVER = "miniserver"  # IPv4 address of the Miniserver: the only accepted sender, the target of the feedback
CONF_PREFIX = "prefix"
CONF_WEBHOOK_ID = "webhook_id"  # random, created at setup; never shown in logs
DEFAULT_PREFIX = "LB"

# options (entry.options) – every option has a description in translations/*.json
OPT_RECEIVE_UDP = "receive_udp"  # Loxone → HA over UDP (virtual UDP output)
OPT_RECEIVE_PORT = "receive_port"
OPT_LISTEN = "listen_address"  # "auto" (main address of HA), one own IPv4 address, or all interfaces
OPT_RECEIVE_HTTP = "receive_http"  # Loxone → HA over HTTP (virtual output → local webhook)
OPT_HTTP_ONLY_MINISERVER = "http_only_miniserver"  # webhook accepts calls from the Miniserver address only
OPT_FEEDBACK_UDP = "feedback_udp"  # HA → Loxone over UDP (virtual UDP input)
OPT_FEEDBACK_PORT = "feedback_port"
OPT_FEEDBACK_INTERVAL = "feedback_interval"  # seconds: at most one datagram per light in this time
OPT_FEEDBACK_OWN = "feedback_own"  # also send changes that Loxone itself caused
OPT_EFFECT_TABLE = "effect_table"  # Loxone effect number → effect name, e.g. "10:sparkle, 30:candle" (logic/effects.py)
OPT_EFFECT_WINDOW = "effect_window"  # seconds: collect colour, effect and speed of one light, then send one command

DEFAULT_RECEIVE_PORT = 7010
DEFAULT_FEEDBACK_PORT = 7011
# same as logic.effects.DEFAULT_TABLE (a test checks this)
DEFAULT_EFFECT_TABLE = "10:sparkle, 20:glisten, 30:candle, 40:fire, 50:opal, 60:prism, 70:underwater, 80:cosmos, 90:sunbeam, 100:enchant"

DEFAULTS: dict[str, object] = {
    OPT_RECEIVE_UDP: True,
    OPT_RECEIVE_PORT: DEFAULT_RECEIVE_PORT,
    OPT_LISTEN: "auto",
    OPT_RECEIVE_HTTP: False,
    OPT_HTTP_ONLY_MINISERVER: True,
    OPT_FEEDBACK_UDP: True,
    OPT_FEEDBACK_PORT: DEFAULT_FEEDBACK_PORT,
    OPT_FEEDBACK_INTERVAL: 0.3,
    OPT_FEEDBACK_OWN: False,
    OPT_EFFECT_TABLE: DEFAULT_EFFECT_TABLE,
    OPT_EFFECT_WINDOW: 0.2,
}

# mapping (config subentry "light")
SUBENTRY_LIGHT = "light"
SUBENTRY_HUE = "hue_bridge"  # own pairing with a Hue bridge: colour and speed for effects
HUE_HOST = "host"
HUE_KEY = "app_key"  # secret: never in logs or diagnostics
HUE_BRIDGE_ID = "bridge_id"
MAP_NAME = "name"  # Loxone name, e.g. kitchen_island
MAP_ENTITY = "entity_id"  # light entity or light group
MAP_KIND = "kind"  # how the Loxone value is read (logic.codec.KINDS)
MAP_TRANSITION = "transition"  # seconds
MAP_FEEDBACK = "feedback"  # send the state of this light back to Loxone
DEFAULT_TRANSITION = 0.4

# Ports that Loxone itself uses on the local network – never offer them.
RESERVED_PORTS = {7070, 7071, 7091, 7095, 7700, 7707, 7777, 7788, 11883, 61263}

SERVICE_EXPORT = "export_loxone_templates"
EXPORT_DIR = "loxone_light_bridge"  # folder in the Home Assistant config folder

OWN_CONTEXTS = 64  # remembered contexts of our own commands (to skip the feedback of Loxone's own changes)
LAST_MESSAGES = 100  # messages kept for the panel log and the diagnostics
STATS_INTERVAL = 10  # seconds between updates of the diagnostic entities
SIGNAL_STATS = "loxone_light_bridge_stats_{}"  # format with entry_id

# panel (sidebar page for administrators)
PANEL_URL = "loxone-light-bridge"
PANEL_ELEMENT = "loxone-light-bridge-panel"
PANEL_STATIC = "/loxone_light_bridge_static"
PANEL_ICON = "mdi:lightbulb-group-outline"
