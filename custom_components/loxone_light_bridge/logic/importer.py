"""Import the light mappings of a loxHueBridge `config.json`. No Home Assistant imports.

The file format of loxHueBridge is not documented. The importer therefore looks for every JSON object that has
a Loxone name (a key that contains "lox" or "name") and a Hue reference (a key that contains "hue", "light",
"id" or "rid"). It matches the Hue reference to a Home Assistant light by the Hue resource id (the unique id of
the official Hue integration) and, if that fails, by the Hue name.
"""

from __future__ import annotations

import json
import re
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from typing import Any

from .naming import slug

MAX_TEXT = 512 * 1024  # bytes of the pasted file
MAX_ITEMS = 500
MAX_DEPTH = 12
_NOT_A_NAME = re.compile(r"^[\d.:]+$")  # IP addresses, ports, numbers


class ImportFileError(ValueError):
    """The text is no usable loxHueBridge configuration."""


@dataclass(frozen=True)
class HueLight:
    """A light of the Home Assistant Hue integration."""

    entity_id: str
    name: str
    unique_id: str  # Hue resource id


@dataclass(frozen=True)
class Candidate:
    name: str  # Loxone name (cleaned)
    hue_ref: str  # id or name from the file
    entity_id: str  # "" when no light was found
    match: str  # "id", "name" or "none"
    exists: bool = False  # the Loxone name is already used in the bridge


_NAME_KEYS = ("loxonename", "loxname", "loxone", "lox", "name", "title")
_REF_KEYS = ("hueid", "huelightid", "lightid", "rid", "id", "hue", "light", "target", "huename", "lightname")


def _norm_key(key: str) -> str:
    return "".join(ch for ch in key.lower() if ch.isalnum())


def _walk(node: Any, depth: int = 0) -> Iterator[dict[str, Any]]:
    if depth > MAX_DEPTH:
        return
    if isinstance(node, dict):
        yield node
        for value in node.values():
            yield from _walk(value, depth + 1)
    elif isinstance(node, list):
        for value in node:
            yield from _walk(value, depth + 1)


def _pick(obj: dict[str, Any], keys: tuple[str, ...], skip: str = "") -> tuple[str, str]:
    norm = {_norm_key(k): k for k in obj if isinstance(obj.get(k), str | int) and not isinstance(obj.get(k), bool)}
    for want in keys:
        for nk, original in norm.items():
            if original == skip:
                continue
            if nk == want or (len(want) > 3 and want in nk):
                value = str(obj[original]).strip()
                if value:
                    return original, value
    return "", ""


def _pairs(data: Any) -> Iterator[tuple[str, str]]:
    """(Loxone name, Hue reference) for every object that has both."""
    for obj in _walk(data):
        key, lox = _pick(obj, _NAME_KEYS)
        if not key or _NOT_A_NAME.match(lox):
            continue
        _ref_key, ref = _pick(obj, _REF_KEYS, skip=key)
        if ref:
            yield lox, ref
    # maps like {"loxone_name": "hue-id"}
    for obj in _walk(data):
        if obj and all(isinstance(v, str) for v in obj.values()):
            if _pick(obj, _NAME_KEYS)[0] or _pick(obj, _REF_KEYS)[0]:
                continue  # an object with named fields, handled above
            keys = {_norm_key(k) for k in obj}
            if not keys & {"bridgeip", "appkey", "loxoneip"}:
                for lox, ref in obj.items():
                    if not _NOT_A_NAME.match(lox):
                        yield lox, ref


def parse(text: str, lights: Iterable[HueLight], taken: Iterable[str] = ()) -> list[Candidate]:
    """All mappings found in the text, matched to Home Assistant lights. Raises ImportFileError."""
    if len(text.encode("utf-8")) > MAX_TEXT:
        raise ImportFileError("too_big")
    try:
        data = json.loads(text)
    except ValueError as err:
        raise ImportFileError("not_json") from err
    by_id = {light.unique_id.lower(): light for light in lights if light.unique_id}
    by_name = {light.name.strip().lower(): light for light in lights}
    used = {t.lower() for t in taken}
    out: list[Candidate] = []
    seen: set[str] = set()
    for lox, ref in _pairs(data):
        name = slug(lox)
        if name in seen:
            continue
        seen.add(name)
        light = by_id.get(ref.lower())
        match = "id" if light else ""
        if light is None:
            light = by_name.get(ref.lower()) or by_name.get(lox.strip().lower())
            match = "name" if light else "none"
        out.append(Candidate(name, ref[:80], light.entity_id if light else "", match, name in used))
        if len(out) >= MAX_ITEMS:
            break
    if not out:
        raise ImportFileError("nothing_found")
    return out
