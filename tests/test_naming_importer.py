"""Name suggestions per area and the loxHueBridge import (example data only)."""

import json

import pytest

from logic import importer, naming
from logic.importer import Candidate, HueLight
from logic.naming import Light, Suggestion

HUE = [
    HueLight("light.lounge_lamp", "Lounge Lamp", "1f2e3d4c-0000-4000-8000-000000000001"),
    HueLight("light.desk_strip", "Desk Strip", "1f2e3d4c-0000-4000-8000-000000000002"),
]


def test_slug():
    assert naming.slug("Küche", "Insel Lampe") == "kueche_insel_lampe"
    assert naming.slug("  Straße / Süd ") == "strasse_sued"
    assert naming.slug("Café") == "cafe"
    assert naming.slug("!!!") == "light"
    assert len(naming.slug("x" * 80)) == 40


def test_unique():
    assert naming.unique("desk", []) == "desk"
    assert naming.unique("desk", ["Desk"]) == "desk_2"
    assert naming.unique("desk", ["desk", "desk_2"]) == "desk_3"
    assert naming.unique("alle", []) == "alle_2"


def test_suggest_per_area():
    lights = [
        Light("light.kitchen_island", "Kitchen Island", "Kitchen"),
        Light("light.kitchen_spots", "Spots", "Kitchen"),
        Light("light.studio", "Studio", ""),
        Light("light.mapped", "Mapped", "Kitchen"),
    ]
    out = naming.suggest(lights, mapped=["light.mapped"], taken=["kitchen_spots"])
    assert out == [
        Suggestion("light.kitchen_island", "kitchen_island", "Kitchen Island", "Kitchen"),
        Suggestion("light.kitchen_spots", "kitchen_spots_2", "Spots", "Kitchen"),
        Suggestion("light.studio", "studio", "Studio", ""),
    ]


def test_import_list_with_ids_and_names():
    text = json.dumps(
        {
            "bridgeIp": "192.0.2.30",
            "appKey": "example-key",
            "loxoneIp": "192.0.2.10",
            "loxonePort": 7000,
            "mappings": [
                {"loxoneName": "Lounge Lamp", "hueId": "1F2E3D4C-0000-4000-8000-000000000001"},
                {"loxoneName": "desk", "hueName": "Desk Strip"},
                {"loxoneName": "garden", "hueId": "unknown-id"},
                {"loxoneName": "desk", "hueId": "dup"},
            ],
        }
    )
    out = importer.parse(text, HUE, taken=["garden"])
    assert out == [
        Candidate("lounge_lamp", "1F2E3D4C-0000-4000-8000-000000000001", "light.lounge_lamp", "id"),
        Candidate("desk", "Desk Strip", "light.desk_strip", "name"),
        Candidate("garden", "unknown-id", "", "none", exists=True),
    ]


def test_import_simple_map():
    out = importer.parse(json.dumps({"lights": {"lounge": "1f2e3d4c-0000-4000-8000-000000000001"}}), HUE)
    assert out == [Candidate("lounge", "1f2e3d4c-0000-4000-8000-000000000001", "light.lounge_lamp", "id")]


@pytest.mark.parametrize(
    ("text", "reason"), [("no json", "not_json"), ("{}", "nothing_found"), ('{"bridgeIp": "192.0.2.30"}', "nothing_found")]
)
def test_import_errors(text, reason):
    with pytest.raises(importer.ImportFileError, match=reason):
        importer.parse(text, HUE)


def test_import_limits():
    with pytest.raises(importer.ImportFileError, match="too_big"):
        importer.parse(" " * (importer.MAX_TEXT + 1), HUE)
    deep: dict = {}
    node = deep
    for _ in range(50):
        node["x"] = {}
        node = node["x"]
    node.update({"loxoneName": "deep", "hueId": "1"})
    with pytest.raises(importer.ImportFileError):
        importer.parse(json.dumps(deep), HUE)
    many = json.dumps([{"loxoneName": f"l{i}", "hueId": str(i)} for i in range(600)])
    assert len(importer.parse(many, HUE)) == importer.MAX_ITEMS
