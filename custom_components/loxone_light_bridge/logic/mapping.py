"""Check one light mapping (setup dialog and panel use the same rules). No Home Assistant imports."""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from typing import Any

from . import codec, protocol

NAME = "name"
ENTITY = "entity_id"
KIND = "kind"
TRANSITION = "transition"
FEEDBACK = "feedback"
DEFAULT_TRANSITION = 0.4
MAX_TRANSITION = 10.0


def check(data: Mapping[str, Any], taken: Iterable[str]) -> tuple[dict[str, Any], dict[str, str]]:
    """Return (clean data, errors). `taken` are the Loxone names of the other lights of the same bridge."""
    errors: dict[str, str] = {}
    name = protocol.check_name(data.get(NAME))
    entity_id = str(data.get(ENTITY) or "").strip()
    if name is None:
        errors[NAME] = "bad_name"
    elif name in protocol.ALL_NAMES:
        errors[NAME] = "reserved_name"
    elif name in {str(t).lower() for t in taken}:
        errors[NAME] = "name_taken"
    if not entity_id.startswith("light.") or len(entity_id) > 255 or any(ch.isspace() for ch in entity_id):
        errors[ENTITY] = "bad_entity"
    kind = str(data.get(KIND) or codec.KIND_AUTO)
    try:
        transition = round(max(0.0, min(float(data.get(TRANSITION, DEFAULT_TRANSITION)), MAX_TRANSITION)), 1)
    except (TypeError, ValueError):
        transition = DEFAULT_TRANSITION
    clean = {
        NAME: name or "",
        ENTITY: entity_id,
        KIND: kind if kind in codec.KINDS else codec.KIND_AUTO,
        TRANSITION: transition,
        FEEDBACK: bool(data.get(FEEDBACK, True)),
    }
    return clean, errors
