"""The running bridge: receive Loxone commands (UDP / webhook), switch Home Assistant lights, send states back (UDP)."""

from __future__ import annotations

import asyncio
import logging
import time
from collections import Counter, deque
from dataclasses import dataclass
from typing import Any

from aiohttp import web
from homeassistant.components import webhook
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import Context, Event, EventStateChangedData, HomeAssistant, callback
from homeassistant.exceptions import ConfigEntryNotReady
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.event import async_call_later, async_track_state_change_event

from . import hue_client
from .const import (
    CONF_MINISERVER,
    CONF_PREFIX,
    CONF_WEBHOOK_ID,
    DEFAULT_PREFIX,
    DEFAULT_TRANSITION,
    DEFAULTS,
    DOMAIN,
    HUE_HOST,
    HUE_KEY,
    LAST_MESSAGES,
    MAP_ENTITY,
    MAP_FEEDBACK,
    MAP_KIND,
    MAP_NAME,
    MAP_TRANSITION,
    OPT_EFFECT_TABLE,
    OPT_EFFECT_WINDOW,
    OPT_FEEDBACK_INTERVAL,
    OPT_FEEDBACK_OWN,
    OPT_FEEDBACK_PORT,
    OPT_FEEDBACK_UDP,
    OPT_HTTP_ONLY_MINISERVER,
    OPT_LISTEN,
    OPT_RECEIVE_HTTP,
    OPT_RECEIVE_PORT,
    OPT_RECEIVE_UDP,
    OWN_CONTEXTS,
    SIGNAL_STATS,
    SUBENTRY_HUE,
    SUBENTRY_LIGHT,
)
from .logic import codec, effects, protocol
from .logic.protocol import Message, Rejected
from .netinfo import async_resolve

REDACTED = "**REDACTED**"
LOG = logging.getLogger(__package__)

VIA_UDP = "udp"
VIA_HTTP = "http"
VIA_TEST = "test"
R_SENDER = "other_sender"
R_UNKNOWN = "unknown_name"
R_MISSING = "missing_light"


@dataclass(frozen=True)
class Mapping:
    name: str
    entity_id: str
    kind: str
    transition: float
    feedback: bool

    @classmethod
    def from_data(cls, data: Any) -> Mapping | None:
        name = protocol.check_name(data.get(MAP_NAME))
        entity_id = str(data.get(MAP_ENTITY) or "")
        if name is None or not entity_id.startswith("light."):
            return None
        kind = str(data.get(MAP_KIND) or codec.KIND_AUTO)
        try:
            transition = max(0.0, min(float(data.get(MAP_TRANSITION, DEFAULT_TRANSITION)), 60.0))
        except (TypeError, ValueError):
            transition = DEFAULT_TRANSITION
        return cls(name, entity_id, kind if kind in codec.KINDS else codec.KIND_AUTO, transition, bool(data.get(MAP_FEEDBACK, True)))


class Stats:
    def __init__(self) -> None:
        self.received = 0
        self.applied = 0
        self.feedback = 0
        self.rejected: Counter[str] = Counter()
        self.last: deque[dict[str, Any]] = deque(maxlen=LAST_MESSAGES)
        self.last_command: str | None = None

    def note(self, via: str, status: str, text: str) -> None:
        self.last.append({"time": time.time(), "via": via, "status": status, "text": text[:80]})

    def as_dict(self) -> dict[str, Any]:
        return {
            "received": self.received,
            "applied": self.applied,
            "feedback_sent": self.feedback,
            "rejected": dict(self.rejected),
            "last_command": REDACTED if self.last_command else None,
            "last_messages": [{**m, "text": REDACTED} for m in self.last],
        }


class _Receiver(asyncio.DatagramProtocol):
    def __init__(self, bridge: Bridge) -> None:
        self.bridge = bridge

    def datagram_received(self, data: bytes, addr: tuple[str | Any, int]) -> None:
        self.bridge.handle_datagram(data, str(addr[0]))

    def error_received(self, exc: Exception) -> None:
        LOG.debug("UDP receive error: %s", exc)


class Bridge:
    """One bridge per Miniserver (config entry)."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.hass = hass
        self.entry = entry
        self.opts: dict[str, Any] = {**DEFAULTS, **entry.options}
        self.miniserver = str(entry.data[CONF_MINISERVER])
        self.prefix = str(entry.data.get(CONF_PREFIX) or DEFAULT_PREFIX)
        self.webhook_id = str(entry.data[CONF_WEBHOOK_ID])
        self.stats = Stats()
        self.mappings: dict[str, Mapping] = {}
        self.last_value: dict[str, str] = {}  # last value from Loxone per name (for the panel)
        self.by_entity: dict[str, list[Mapping]] = {}
        self.listen_host: str | None = None
        self._receiver: asyncio.DatagramTransport | None = None
        self._sender: asyncio.DatagramTransport | None = None
        self._webhook = False
        self._own: deque[str] = deque(maxlen=OWN_CONTEXTS)
        self.throttle = protocol.Throttle(float(self.opts[OPT_FEEDBACK_INTERVAL]))
        self._timers: dict[str, Any] = {}
        try:
            self.effect_table = effects.parse_table(self.opts[OPT_EFFECT_TABLE])
        except effects.BadTableError:
            LOG.warning("The effect table is not valid. The bridge uses the default table.")
            self.effect_table = effects.parse_table(effects.DEFAULT_TABLE)
        self.effect_window = max(0.0, min(float(self.opts[OPT_EFFECT_WINDOW]), 2.0))
        self.channels: dict[str, effects.Channels] = {}
        # own Hue key per paired Hue bridge (sub-entry "Hue bridge"); never the Hue integration's connection
        self.hue_clients = [
            hue_client.HueClient(hass, str(sub.data[HUE_HOST]), str(sub.data[HUE_KEY]))
            for sub in entry.subentries.values()
            if sub.subentry_type == SUBENTRY_HUE
        ]
        self._fx_timers: dict[str, Any] = {}
        self.load_mappings()

    # ---------- mappings

    def load_mappings(self) -> None:
        self.mappings = {}
        for sub in self.entry.subentries.values():
            if sub.subentry_type != SUBENTRY_LIGHT:
                continue
            mapping = Mapping.from_data(sub.data)
            if mapping is None:
                LOG.warning("Skipping an invalid light mapping: %s", sub.title)
                continue
            self.mappings[mapping.name] = mapping
        self.by_entity = {}
        for mapping in self.mappings.values():
            self.by_entity.setdefault(mapping.entity_id, []).append(mapping)

    # ---------- life cycle

    async def async_start(self) -> None:
        loop = asyncio.get_running_loop()
        if self.opts[OPT_RECEIVE_UDP]:
            host = await async_resolve(self.hass, str(self.opts[OPT_LISTEN]))
            if host is None:
                raise ConfigEntryNotReady(translation_domain=DOMAIN, translation_key="no_address")
            port = int(self.opts[OPT_RECEIVE_PORT])
            try:
                self._receiver, _ = await loop.create_datagram_endpoint(lambda: _Receiver(self), local_addr=(host, port))
            except OSError as err:
                raise ConfigEntryNotReady(
                    translation_domain=DOMAIN,
                    translation_key="port_busy",
                    translation_placeholders={"port": str(port), "host": host, "error": str(err)},
                ) from err
            self.listen_host = host
        if self.opts[OPT_FEEDBACK_UDP]:
            try:
                self._sender, _ = await loop.create_datagram_endpoint(
                    asyncio.DatagramProtocol, remote_addr=(self.miniserver, int(self.opts[OPT_FEEDBACK_PORT]))
                )
            except OSError as err:
                await self.async_stop()
                raise ConfigEntryNotReady(
                    translation_domain=DOMAIN,
                    translation_key="feedback_failed",
                    translation_placeholders={"host": self.miniserver, "error": str(err)},
                ) from err
            entities = [eid for eid, maps in self.by_entity.items() if any(m.feedback for m in maps)]
            if entities:
                self.entry.async_on_unload(async_track_state_change_event(self.hass, entities, self._state_changed))
        if self.opts[OPT_RECEIVE_HTTP]:
            webhook.async_register(
                self.hass,
                DOMAIN,
                "Loxone Light Bridge",
                self.webhook_id,
                self._handle_webhook,
                local_only=True,
                allowed_methods=["GET", "POST"],
            )
            self._webhook = True

    async def async_stop(self) -> None:
        if self._webhook:
            webhook.async_unregister(self.hass, self.webhook_id)
            self._webhook = False
        for cancel in [*self._timers.values(), *self._fx_timers.values()]:
            cancel()
        self._timers.clear()
        self._fx_timers.clear()
        for transport in (self._receiver, self._sender):
            if transport is not None:
                transport.close()
        self._receiver = self._sender = None

    @callback
    def publish_stats(self, _now: Any = None) -> None:
        async_dispatcher_send(self.hass, SIGNAL_STATS.format(self.entry.entry_id))

    # ---------- Loxone → Home Assistant

    @callback
    def handle_datagram(self, data: bytes, sender: str) -> None:
        if sender != self.miniserver:
            self._reject(VIA_UDP, R_SENDER, sender)
            return
        for item in protocol.parse_datagram(data, self.prefix):
            self._handle_item(item, VIA_UDP)

    async def _handle_webhook(self, hass: HomeAssistant, webhook_id: str, request: web.Request) -> web.Response:
        remote = str(request.remote or "")
        if self.opts[OPT_HTTP_ONLY_MINISERVER] and remote != self.miniserver:
            self._reject(VIA_HTTP, R_SENDER, remote)
            return web.Response(status=403, text="forbidden")
        body = b""
        if request.method == "POST":
            if (request.content_length or 0) > protocol.MAX_BODY:
                self._reject(VIA_HTTP, protocol.R_TOO_BIG, f"{request.content_length} bytes")
                return web.Response(status=413, text="too big")
            body = await request.content.read(protocol.MAX_BODY + 1)
        items = protocol.parse_webhook(request.query, body)
        ok = True
        for item in items:
            ok = self._handle_item(item, VIA_HTTP) and ok
        return web.Response(status=200 if ok else 400, text="ok" if ok else "rejected")

    def _reject(self, via: str, reason: str, text: str) -> None:
        self.stats.rejected[reason] += 1
        self.stats.note(via, reason, text)
        LOG.debug("Rejected (%s, %s): %s", via, reason, text)

    @callback
    def _handle_item(self, item: Message | Rejected, via: str) -> bool:
        if isinstance(item, Rejected):
            self._reject(via, item.reason, item.text)
            return False
        self.stats.received += 1
        try:
            number = codec.to_number(item.raw)
        except codec.BadValueError:
            self._reject(via, protocol.R_VALUE, f"{item.name};{item.raw}")
            return False
        base, channel = effects.split_channel(item.name)
        if channel == "?":
            self._reject(via, protocol.R_NAME, item.name)
            return False
        if base in protocol.ALL_NAMES:
            targets = list(self.mappings.values())
        elif base in self.mappings:
            targets = [self.mappings[base]]
        else:
            self._reject(via, R_UNKNOWN, base)
            return False
        done = False
        for mapping in targets:
            if channel == effects.CHANNEL_COLOR and not self._uses_effects(mapping.name):
                done = self._apply(mapping, number, via) or done
            else:
                done = self._collect(mapping, channel, number, via) or done
        return done

    # ---------- effects (colour + effect + speed of one light, sent together)

    def _uses_effects(self, name: str) -> bool:
        chan = self.channels.get(name)
        return chan is not None and chan.used

    def _collect(self, mapping: Mapping, channel: str, number: float, via: str) -> bool:
        """Keep the value and send colour, effect and speed together after the collect window."""
        chan = self.channels.setdefault(mapping.name, effects.Channels())
        if channel == effects.CHANNEL_EFFECT:
            chan.effect_value = number
            chan.used = True
        elif channel == effects.CHANNEL_SPEED:
            chan.speed_value = number
            chan.used = True
        else:
            chan.color_value = number
        label = mapping.name if channel == effects.CHANNEL_COLOR else f"{mapping.name}#{channel}"
        self.stats.note(via, "ok", f"{label};{number:g}")
        self.last_value[label] = f"{number:g}"
        old = self._fx_timers.pop(mapping.name, None)
        if old is not None:
            old()
        if self.effect_window <= 0:
            self.hass.async_create_task(self._apply_effect(mapping, via))
        else:
            self._fx_timers[mapping.name] = async_call_later(
                self.hass, self.effect_window, callback(lambda _now, m=mapping, v=via: self._fx_due(m, v))
            )
        return True

    @callback
    def _fx_due(self, mapping: Mapping, via: str) -> None:
        self._fx_timers.pop(mapping.name, None)
        self.hass.async_create_task(self._apply_effect(mapping, via))

    def _look_from_state(self, attrs: dict[str, Any]) -> effects.Look:
        raw = attrs.get("brightness")
        try:
            brightness = max(1.0, min(round(int(raw) * 100 / 255, 1), 100.0)) if raw is not None else None
        except (TypeError, ValueError):
            brightness = None
        xy = attrs.get("xy_color")
        if attrs.get("color_mode") == codec.CT_MODE and attrs.get("color_temp_kelvin"):
            return effects.Look(brightness, None, effects.kelvin_to_mirek(int(attrs["color_temp_kelvin"])))
        if isinstance(xy, list | tuple) and len(xy) == 2:
            return effects.Look(brightness, (float(xy[0]), float(xy[1])), None)
        return effects.Look(brightness)

    async def _apply_effect(self, mapping: Mapping, via: str) -> None:
        chan = self.channels.get(mapping.name)
        state = self.hass.states.get(mapping.entity_id)
        if chan is None:
            return
        if state is None:
            self._reject(via, R_MISSING, mapping.entity_id)
            return
        effect = effects.effect_for(chan.effect_value, self.effect_table)
        speed = effects.speed_for(chan.speed_value)
        if chan.color_value is not None:
            try:
                value = codec.decode(chan.color_value, mapping.kind)
            except codec.BadValueError:
                self._reject(via, protocol.R_VALUE, f"{mapping.name};{chan.color_value:g}")
                return
            if not value.on:  # off wins: no effect on a dark light
                chan.active = False
                self._apply(mapping, chan.color_value, via, note=False)
                return
            command = codec.plan(value, codec.Caps.from_attributes(dict(state.attributes)), mapping.transition)
            look = effects.Look.from_command_data(command.data)
        else:
            if effect is None and not chan.active:
                return  # nothing to change
            look = self._look_from_state(dict(state.attributes))
        if effect is None and not chan.active and chan.color_value is not None:
            self._apply(mapping, chan.color_value, via, note=False)  # plain light, as without effects
            return
        targets = await hue_client.async_targets(self.hass, self.hue_clients, mapping.entity_id)
        if targets is not None:
            client, light_ids = targets
            count = await client.send(light_ids, look, effect, speed)
            chan.active = effect is not None and count > 0
            self.stats.applied += 1
            self.stats.last_command = f"{mapping.name} → hue {effect or 'no effect'}"
            return
        await self._fallback_effect(mapping, state, chan, effect)

    async def _fallback_effect(self, mapping: Mapping, state: Any, chan: effects.Channels, effect: str | None) -> None:
        """No Hue light: colour and brightness first, then the effect name (no colour, no speed)."""
        if chan.color_value is not None:
            self._apply(mapping, chan.color_value, "effect", note=False)
        known = list(state.attributes.get("effect_list") or [])
        name = effect if effect in known else ("off" if chan.active and "off" in known else None)
        if name is None:
            chan.active = False
            return
        context = Context()
        self._own.append(context.id)
        await self.hass.services.async_call(
            "light", "turn_on", {"entity_id": mapping.entity_id, "effect": name}, blocking=False, context=context
        )
        chan.active = name != "off"
        self.stats.applied += 1
        self.stats.last_command = f"{mapping.name} → effect {name}"

    def _apply(self, mapping: Mapping, number: float, via: str, note: bool = True) -> bool:
        state = self.hass.states.get(mapping.entity_id)
        if state is None:
            self._reject(via, R_MISSING, mapping.entity_id)
            return False
        try:
            value = codec.decode(number, mapping.kind)
        except codec.BadValueError:
            self._reject(via, protocol.R_VALUE, f"{mapping.name};{number:g}")
            return False
        command = codec.plan(value, codec.Caps.from_attributes(dict(state.attributes)), mapping.transition)
        context = Context()
        self._own.append(context.id)
        self.hass.async_create_task(
            self.hass.services.async_call(
                "light",
                command.service,
                {"entity_id": mapping.entity_id, **{k: list(v) if isinstance(v, tuple) else v for k, v in command.data.items()}},
                blocking=False,
                context=context,
            )
        )
        self.stats.applied += 1
        self.stats.last_command = f"{mapping.name} → {command.service}"
        if note:
            self.stats.note(via, "ok", f"{mapping.name};{number:g}")
            self.last_value[mapping.name] = f"{number:g}"
        return True

    @callback
    def test_command(self, name: str, raw: str) -> bool:
        """Apply a value as if Loxone had sent it (test button in the panel)."""
        return self._handle_item(Message(name, raw), VIA_TEST)

    @callback
    def send_state_now(self, name: str) -> int | None:
        """Send the current state of one light to Loxone at once (test button). Returns the value or None."""
        mapping = self.mappings.get(name)
        if mapping is None or self._sender is None:
            return None
        state = self.hass.states.get(mapping.entity_id)
        if state is None:
            return None
        value = codec.encode_state(state.state, dict(state.attributes), mapping.kind)
        if value is None:
            return None
        self.throttle.forget(name)
        self.throttle.offer(name, value, time.monotonic())
        self._send(name)
        return value

    # ---------- Home Assistant → Loxone

    @callback
    def _state_changed(self, event: Event[EventStateChangedData]) -> None:
        new = event.data["new_state"]
        if new is None:
            return
        ctx = new.context
        own = ctx.id in self._own or (ctx.parent_id is not None and ctx.parent_id in self._own)
        if own and not self.opts[OPT_FEEDBACK_OWN]:
            return
        for mapping in self.by_entity.get(new.entity_id, []):
            if not mapping.feedback:
                continue
            value = codec.encode_state(new.state, dict(new.attributes), mapping.kind)
            if value is None:
                continue
            delay = self.throttle.offer(mapping.name, value, time.monotonic())
            if delay is None:
                continue
            if delay <= 0:
                self._send(mapping.name)
            else:
                self._timers[mapping.name] = async_call_later(self.hass, delay, callback(lambda _now, n=mapping.name: self._timer_send(n)))

    @callback
    def _timer_send(self, name: str) -> None:
        self._timers.pop(name, None)
        self._send(name)

    def _send(self, name: str) -> None:
        value = self.throttle.take(name, time.monotonic())
        if value is None or self._sender is None:
            return
        self._sender.sendto(protocol.feedback_line(self.prefix, name, value))
        self.stats.feedback += 1
        self.stats.note("feedback", "sent", f"{name};{value}")

    # ---------- panel

    def effect_info(self, mapping: Mapping) -> dict[str, Any]:
        """Effects of one light for the panel: names it knows, if it can do effects, the running effect and speed."""
        state = self.hass.states.get(mapping.entity_id)
        names = effects.light_effects(state.attributes.get("effect_list")) if state is not None else []
        reg = er.async_get(self.hass).async_get(mapping.entity_id)
        chan = self.channels.get(mapping.name)
        running = effects.effect_for(chan.effect_value, self.effect_table) if chan is not None else None
        return {
            "effects": names,
            "has_effects": bool(names) or (reg is not None and reg.platform == hue_client.HUE_PLATFORM),
            "effect": running,
            "tempo": round(chan.speed_value) if chan is not None and chan.speed_value and running else None,
        }

    # ---------- diagnostics

    def diagnostics(self) -> dict[str, Any]:
        return {
            "receive_udp": bool(self.opts[OPT_RECEIVE_UDP]),
            "receive_http": bool(self.opts[OPT_RECEIVE_HTTP]),
            "feedback_udp": bool(self.opts[OPT_FEEDBACK_UDP]),
            "listening": self._receiver is not None,
            # no light names, entity IDs or Loxone lines: they show the rooms of the house
            "mappings": [{"kind": m.kind, "transition": m.transition, "feedback": m.feedback} for m in self.mappings.values()],
            "hue_bridges": len(self.hue_clients),  # no address, no key
            "stats": self.stats.as_dict(),
        }
