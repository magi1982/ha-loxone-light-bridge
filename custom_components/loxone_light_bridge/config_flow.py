"""Setup (Miniserver and ways of transport), options, and the light mappings (config subentries)."""

from __future__ import annotations

import ipaddress
import secrets
import socket
from typing import Any

import voluptuous as vol
from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    ConfigSubentryFlow,
    OptionsFlow,
    SubentryFlowResult,
)
from homeassistant.core import callback
from homeassistant.helpers import selector

from .const import (
    CONF_MINISERVER,
    CONF_PREFIX,
    CONF_WEBHOOK_ID,
    DEFAULT_PREFIX,
    DEFAULT_TRANSITION,
    DEFAULTS,
    DOMAIN,
    HUE_BRIDGE_ID,
    HUE_HOST,
    HUE_KEY,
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
    RESERVED_PORTS,
    SUBENTRY_HUE,
    SUBENTRY_LIGHT,
)
from .hue_client import HueError, async_pair
from .logic import codec, effects, hue, mapping, net, protocol
from .netinfo import async_listen_field, async_resolve


def _port_free(host: str, port: int) -> bool:
    """Test if the receiver can use this address and port. Same address as the receiver; closed at once."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.bind((host, port))
    except OSError:
        return False
    finally:
        sock.close()
    return True


def check_miniserver(value: Any) -> str | None:
    """The cleaned IPv4 address of the Miniserver, or None when it is not usable."""
    try:
        ip = ipaddress.IPv4Address(str(value or "").strip())
    except ValueError:
        return None
    if ip.is_loopback or ip.is_unspecified or ip.is_multicast or ip.is_link_local:
        return None
    return str(ip)


def _number(lo: float, hi: float, step: float, unit: str | None = None) -> selector.NumberSelector:
    # Never pass unit_of_measurement=None: Home Assistant then answers the dialog with "400: Bad Request".
    config = selector.NumberSelectorConfig(min=lo, max=hi, step=step, mode=selector.NumberSelectorMode.BOX)
    if unit:
        config["unit_of_measurement"] = unit
    return selector.NumberSelector(config)


def _port() -> selector.NumberSelector:
    return _number(1024, 65535, 1)


class LoxoneLightBridgeConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    @classmethod
    @callback
    def async_get_supported_subentry_types(cls, config_entry: ConfigEntry) -> dict[str, type[ConfigSubentryFlow]]:
        return {SUBENTRY_LIGHT: LightMappingFlow, SUBENTRY_HUE: HueBridgeFlow}

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> LoxoneLightBridgeOptionsFlow:
        return LoxoneLightBridgeOptionsFlow()

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        choices, listen_field = await async_listen_field(self.hass)
        values: dict[str, Any] = {**DEFAULTS, CONF_PREFIX: DEFAULT_PREFIX, CONF_MINISERVER: ""}
        if user_input is not None:
            values = {**values, **user_input}
            miniserver = check_miniserver(user_input.get(CONF_MINISERVER))
            if miniserver is None:
                errors[CONF_MINISERVER] = "bad_miniserver"
            else:
                await self.async_set_unique_id(miniserver)
                self._abort_if_unique_id_configured()
            prefix = str(user_input.get(CONF_PREFIX, "")).strip()
            if not protocol.PREFIX_RE.match(prefix):
                errors[CONF_PREFIX] = "bad_prefix"
            options, option_errors = await _async_check_options(self.hass, user_input, choices, check_port=True)
            errors.update(option_errors)
            if not errors and miniserver is not None:
                return self.async_create_entry(
                    title=f"Miniserver {miniserver}",
                    data={CONF_MINISERVER: miniserver, CONF_PREFIX: prefix, CONF_WEBHOOK_ID: secrets.token_hex(16)},
                    options={**DEFAULTS, **options},
                )
        schema = vol.Schema(
            {
                vol.Required(CONF_MINISERVER, default=values[CONF_MINISERVER]): str,
                vol.Required(CONF_PREFIX, default=values[CONF_PREFIX]): str,
                **_transport_fields(values, listen_field),
            }
        )
        return self.async_show_form(step_id="user", data_schema=schema, errors=errors)

    async def async_step_reconfigure(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Change the Miniserver address and the prefix without removing the mappings."""
        entry = self._get_reconfigure_entry()
        errors: dict[str, str] = {}
        values = {**entry.data, **(user_input or {})}
        if user_input is not None:
            miniserver = check_miniserver(user_input.get(CONF_MINISERVER))
            prefix = str(user_input.get(CONF_PREFIX, "")).strip()
            if miniserver is None:
                errors[CONF_MINISERVER] = "bad_miniserver"
            if not protocol.PREFIX_RE.match(prefix):
                errors[CONF_PREFIX] = "bad_prefix"
            if not errors and miniserver is not None:
                await self.async_set_unique_id(miniserver)
                if miniserver != entry.unique_id:
                    self._abort_if_unique_id_configured()
                return self.async_update_reload_and_abort(
                    entry,
                    unique_id=miniserver,
                    title=f"Miniserver {miniserver}",
                    data_updates={CONF_MINISERVER: miniserver, CONF_PREFIX: prefix},
                )
        schema = vol.Schema(
            {
                vol.Required(CONF_MINISERVER, default=str(values.get(CONF_MINISERVER, ""))): str,
                vol.Required(CONF_PREFIX, default=str(values.get(CONF_PREFIX, DEFAULT_PREFIX))): str,
            }
        )
        return self.async_show_form(step_id="reconfigure", data_schema=schema, errors=errors)


def _transport_fields(values: dict[str, Any], listen_field: selector.SelectSelector) -> dict[Any, Any]:
    return {
        vol.Required(OPT_RECEIVE_UDP, default=bool(values[OPT_RECEIVE_UDP])): bool,
        vol.Required(OPT_RECEIVE_PORT, default=int(values[OPT_RECEIVE_PORT])): _port(),
        vol.Required(OPT_LISTEN, default=str(values[OPT_LISTEN])): listen_field,
        vol.Required(OPT_RECEIVE_HTTP, default=bool(values[OPT_RECEIVE_HTTP])): bool,
        vol.Required(OPT_FEEDBACK_UDP, default=bool(values[OPT_FEEDBACK_UDP])): bool,
        vol.Required(OPT_FEEDBACK_PORT, default=int(values[OPT_FEEDBACK_PORT])): _port(),
    }


async def _async_check_options(
    hass: Any, user_input: dict[str, Any], choices: list[str], *, check_port: bool, current_port: int | None = None
) -> tuple[dict[str, Any], dict[str, str]]:
    """Validate the transport fields. Returns (clean values, errors)."""
    errors: dict[str, str] = {}
    receive_udp = bool(user_input.get(OPT_RECEIVE_UDP))
    receive_http = bool(user_input.get(OPT_RECEIVE_HTTP))
    receive_port = int(user_input.get(OPT_RECEIVE_PORT, DEFAULTS[OPT_RECEIVE_PORT]))
    feedback_port = int(user_input.get(OPT_FEEDBACK_PORT, DEFAULTS[OPT_FEEDBACK_PORT]))
    listen = net.check_listen(user_input.get(OPT_LISTEN, net.LISTEN_AUTO), choices)
    if not receive_udp and not receive_http:
        errors["base"] = "no_receiver"
    if listen is None:
        errors[OPT_LISTEN] = "bad_listen"
    if receive_port in RESERVED_PORTS:
        errors[OPT_RECEIVE_PORT] = "reserved_port"
    if feedback_port in RESERVED_PORTS:
        errors[OPT_FEEDBACK_PORT] = "reserved_port"
    if receive_udp and listen is not None and OPT_RECEIVE_PORT not in errors and check_port and receive_port != current_port:
        host = await async_resolve(hass, listen)
        if host is None:
            errors[OPT_LISTEN] = "no_address"
        elif not await hass.async_add_executor_job(_port_free, host, receive_port):
            errors[OPT_RECEIVE_PORT] = "port_in_use"
    clean = {
        OPT_RECEIVE_UDP: receive_udp,
        OPT_RECEIVE_PORT: receive_port,
        OPT_LISTEN: listen or net.LISTEN_AUTO,
        OPT_RECEIVE_HTTP: receive_http,
        OPT_FEEDBACK_UDP: bool(user_input.get(OPT_FEEDBACK_UDP)),
        OPT_FEEDBACK_PORT: feedback_port,
    }
    return clean, errors


class LoxoneLightBridgeOptionsFlow(OptionsFlow):
    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        current = {**DEFAULTS, **self.config_entry.options}
        choices, listen_field = await async_listen_field(self.hass, str(current[OPT_LISTEN]))
        if user_input is not None:
            running = int(current[OPT_RECEIVE_PORT]) if current[OPT_RECEIVE_UDP] else None
            clean, errors = await _async_check_options(self.hass, user_input, choices, check_port=True, current_port=running)
            table_text = str(user_input.get(OPT_EFFECT_TABLE, effects.DEFAULT_TABLE))
            try:
                table_text = effects.format_table(effects.parse_table(table_text))
            except effects.BadTableError:
                errors[OPT_EFFECT_TABLE] = "bad_effect_table"
            if not errors:
                return self.async_create_entry(
                    data={
                        **clean,
                        OPT_HTTP_ONLY_MINISERVER: bool(user_input[OPT_HTTP_ONLY_MINISERVER]),
                        OPT_FEEDBACK_INTERVAL: round(float(user_input[OPT_FEEDBACK_INTERVAL]), 1),
                        OPT_FEEDBACK_OWN: bool(user_input[OPT_FEEDBACK_OWN]),
                        OPT_EFFECT_TABLE: table_text,
                        OPT_EFFECT_WINDOW: round(float(user_input[OPT_EFFECT_WINDOW]), 1),
                    }
                )
            current = {**current, **user_input}
        schema = vol.Schema(
            {
                **_transport_fields(current, listen_field),
                vol.Required(OPT_HTTP_ONLY_MINISERVER, default=bool(current[OPT_HTTP_ONLY_MINISERVER])): bool,
                vol.Required(OPT_FEEDBACK_INTERVAL, default=float(current[OPT_FEEDBACK_INTERVAL])): _number(0, 5, 0.1, "s"),
                vol.Required(OPT_FEEDBACK_OWN, default=bool(current[OPT_FEEDBACK_OWN])): bool,
                vol.Required(OPT_EFFECT_TABLE, default=str(current[OPT_EFFECT_TABLE])): selector.TextSelector(
                    selector.TextSelectorConfig(multiline=True)
                ),
                vol.Required(OPT_EFFECT_WINDOW, default=float(current[OPT_EFFECT_WINDOW])): _number(0, 2, 0.1, "s"),
            }
        )
        return self.async_show_form(step_id="init", data_schema=schema, errors=errors)


class LightMappingFlow(ConfigSubentryFlow):
    """Add or change one light: Loxone name ↔ Home Assistant light."""

    def _taken(self, keep: str | None = None) -> list[str]:
        """Loxone names of the other lights of this bridge."""
        entry = self._get_entry()
        return [
            str(sub.data.get(MAP_NAME, ""))
            for sub_id, sub in entry.subentries.items()
            if sub.subentry_type == SUBENTRY_LIGHT and sub_id != keep
        ]

    def _check(self, user_input: dict[str, Any], keep: str | None = None) -> tuple[dict[str, Any], dict[str, str]]:
        return mapping.check(user_input, self._taken(keep))

    @staticmethod
    def _schema(values: dict[str, Any]) -> vol.Schema:
        return vol.Schema(
            {
                vol.Required(MAP_NAME, default=str(values.get(MAP_NAME, ""))): str,
                vol.Required(MAP_ENTITY, default=values.get(MAP_ENTITY) or vol.UNDEFINED): selector.EntitySelector(
                    selector.EntitySelectorConfig(domain="light")
                ),
                vol.Required(MAP_KIND, default=str(values.get(MAP_KIND, codec.KIND_AUTO))): selector.SelectSelector(
                    selector.SelectSelectorConfig(
                        options=list(codec.KINDS), translation_key="kind", mode=selector.SelectSelectorMode.DROPDOWN
                    )
                ),
                vol.Required(MAP_TRANSITION, default=float(values.get(MAP_TRANSITION, DEFAULT_TRANSITION))): _number(0, 10, 0.1, "s"),
                vol.Required(MAP_FEEDBACK, default=bool(values.get(MAP_FEEDBACK, True))): bool,
            }
        )

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> SubentryFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            data, errors = self._check(user_input)
            if not errors:
                return self.async_create_entry(title=data[MAP_NAME], data=data, unique_id=data[MAP_NAME])
        return self.async_show_form(step_id="user", data_schema=self._schema(user_input or {}), errors=errors)

    async def async_step_reconfigure(self, user_input: dict[str, Any] | None = None) -> SubentryFlowResult:
        subentry = self._get_reconfigure_subentry()
        errors: dict[str, str] = {}
        if user_input is not None:
            data, errors = self._check(user_input, keep=subentry.subentry_id)
            if not errors:
                return self.async_update_and_abort(self._get_entry(), subentry, title=data[MAP_NAME], unique_id=data[MAP_NAME], data=data)
        return self.async_show_form(step_id="reconfigure", data_schema=self._schema(user_input or dict(subentry.data)), errors=errors)


class HueBridgeFlow(ConfigSubentryFlow):
    """Pair with a Hue bridge (link button). Gives effects their colour and speed. The key stays in this sub-entry."""

    async def _pair(self, user_input: dict[str, Any], errors: dict[str, str]) -> tuple[str, str, str] | None:
        host = hue.check_host(user_input.get(HUE_HOST))
        if host is None:
            errors[HUE_HOST] = "bad_host"
            return None
        try:
            bridge_id, key = await async_pair(self.hass, host)
        except hue.PairError as err:
            errors["base"] = err.reason  # link_not_pressed, bad_answer
            return None
        except HueError:
            errors["base"] = "cannot_connect"
            return None
        return host, bridge_id, key

    def _schema(self, host: str) -> vol.Schema:
        return vol.Schema({vol.Required(HUE_HOST, default=host): str})

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> SubentryFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None and (paired := await self._pair(user_input, errors)):
            host, bridge_id, key = paired
            entry = self._get_entry()
            if any(s.unique_id == bridge_id for s in entry.subentries.values() if s.subentry_type == SUBENTRY_HUE):
                return self.async_abort(reason="already_configured")
            return self.async_create_entry(
                title=f"Hue bridge {host}", data={HUE_HOST: host, HUE_BRIDGE_ID: bridge_id, HUE_KEY: key}, unique_id=bridge_id
            )
        return self.async_show_form(step_id="user", data_schema=self._schema(str((user_input or {}).get(HUE_HOST, ""))), errors=errors)

    async def async_step_reconfigure(self, user_input: dict[str, Any] | None = None) -> SubentryFlowResult:
        """New address of the same Hue bridge, or a new key (press the link button again)."""
        subentry = self._get_reconfigure_subentry()
        errors: dict[str, str] = {}
        if user_input is not None and (paired := await self._pair(user_input, errors)):
            host, bridge_id, key = paired
            if bridge_id != subentry.unique_id:
                errors["base"] = "other_bridge"
            else:
                return self.async_update_and_abort(
                    self._get_entry(), subentry, title=f"Hue bridge {host}", data={HUE_HOST: host, HUE_BRIDGE_ID: bridge_id, HUE_KEY: key}
                )
        host = str((user_input or {}).get(HUE_HOST, subentry.data.get(HUE_HOST, "")))
        return self.async_show_form(step_id="reconfigure", data_schema=self._schema(host), errors=errors)
