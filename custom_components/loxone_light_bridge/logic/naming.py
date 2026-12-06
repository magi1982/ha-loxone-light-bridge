"""Loxone names for Home Assistant lights: suggestions per area. No Home Assistant imports."""

from __future__ import annotations

import re
import unicodedata
from collections.abc import Iterable
from dataclasses import dataclass

from .protocol import ALL_NAMES, NAME_RE

_UMLAUTS = {"ä": "ae", "ö": "oe", "ü": "ue", "Ä": "ae", "Ö": "oe", "Ü": "ue", "ß": "ss"}
MAX_LEN = 40


def slug(*parts: str) -> str:
    """A Loxone name from free text: lower case, ä → ae, only a-z 0-9 _ (max. 40 characters)."""
    text = "_".join(p for p in parts if p)
    text = "".join(_UMLAUTS.get(ch, ch) for ch in text)
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii").lower()
    text = re.sub(r"[^a-z0-9]+", "_", text).strip("_")
    text = re.sub(r"_+", "_", text)[:MAX_LEN].strip("_")
    return text or "light"


def unique(name: str, taken: Iterable[str]) -> str:
    """`name`, or `name_2`, `name_3` … when it is taken or reserved."""
    used = {t.lower() for t in taken} | set(ALL_NAMES)
    if name not in used:
        return name
    for i in range(2, 1000):
        candidate = f"{name[: MAX_LEN - len(str(i)) - 1]}_{i}"
        if candidate not in used:
            return candidate
    raise ValueError(name)  # pragma: no cover – 1000 lights with the same name


@dataclass(frozen=True)
class Light:
    entity_id: str
    name: str  # friendly name
    area: str  # "" when the light has no area


@dataclass(frozen=True)
class Suggestion:
    entity_id: str
    name: str  # suggested Loxone name
    label: str  # friendly name
    area: str


def _short(light: Light) -> str:
    """The friendly name without the area at the start ("Kitchen Island" in area "Kitchen" → "Island")."""
    name = light.name.strip()
    if light.area and name.lower().startswith(light.area.lower()):
        rest = name[len(light.area) :].strip(" -_:")
        if rest:
            return rest
    return name


def suggest(lights: Iterable[Light], mapped: Iterable[str], taken: Iterable[str]) -> list[Suggestion]:
    """A name for every light that has no mapping yet, sorted by area and name."""
    mapped_ids = set(mapped)
    used = [t.lower() for t in taken]
    out: list[Suggestion] = []
    for light in sorted(lights, key=lambda x: (x.area.lower() or "~", x.name.lower())):
        if light.entity_id in mapped_ids:
            continue
        name = unique(slug(light.area, _short(light)), used)
        if not NAME_RE.match(name):
            continue  # pragma: no cover – slug() only returns valid names
        used.append(name)
        out.append(Suggestion(light.entity_id, name, light.name, light.area))
    return out
