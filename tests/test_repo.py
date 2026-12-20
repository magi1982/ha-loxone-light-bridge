"""Consistency and security checks: versions, translations, pure logic, safe defaults."""

import ast
import json
import re
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COMP = ROOT / "custom_components" / "loxone_light_bridge"


def _keys(data, prefix=""):
    out = set()
    for key, value in data.items():
        path = f"{prefix}.{key}" if prefix else key
        out |= _keys(value, path) if isinstance(value, dict) else {path}
    return out


def _en():
    return json.loads((COMP / "translations" / "en.json").read_text(encoding="utf-8"))


def test_versions_match_and_changelog():
    manifest = json.loads((COMP / "manifest.json").read_text())["version"]
    const = re.search(r'VERSION = "([^"]+)"', (COMP / "const.py").read_text()).group(1)
    project = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]["version"]
    assert manifest == const == project
    assert f"## [{manifest}]" in (ROOT / "CHANGELOG.md").read_text()


def test_translations_have_the_same_keys():
    de = json.loads((COMP / "translations" / "de.json").read_text(encoding="utf-8"))
    assert _keys(_en()) == _keys(de)


def test_every_field_has_a_description():
    en = _en()
    steps = [
        en["config"]["step"]["user"],
        en["config"]["step"]["reconfigure"],
        en["options"]["step"]["init"],
        en["config_subentries"]["light"]["step"]["user"],
        en["config_subentries"]["light"]["step"]["reconfigure"],
    ]
    consts = (COMP / "const.py").read_text()
    for step in steps:
        assert set(step["data"]) == set(step["data_description"])
        for key in step["data"]:
            assert f'"{key}"' in consts, key


def test_every_option_is_in_the_options_dialog():
    from const import DEFAULTS

    assert set(DEFAULTS) <= set(_en()["options"]["step"]["init"]["data"])


def test_kinds_and_sensors_are_translated():
    from logic import codec

    en = _en()
    assert set(en["selector"]["kind"]["options"]) == set(codec.KINDS)
    found = set(re.findall(r'DiagDesc\(\s*"([a-z_]+)"', (COMP / "sensor.py").read_text()))
    assert found and found == set(en["entity"]["sensor"]) == set(json.loads((COMP / "icons.json").read_text())["entity"]["sensor"])


def test_error_keys_are_translated():
    en = _en()
    src = (COMP / "config_flow.py").read_text() + (COMP / "logic" / "mapping.py").read_text()
    for key in set(re.findall(r'errors\[[^\]]+\] = "([a-z_]+)"', src)):
        assert key in en["config"]["error"] or any(key in sub["error"] for sub in en["config_subentries"].values()), key
    for key in set(re.findall(r'translation_key="([a-z_]+)"', (COMP / "bridge.py").read_text() + (COMP / "__init__.py").read_text())):
        assert key in en["exceptions"], key


def test_logic_has_no_home_assistant_imports():
    for path in (COMP / "logic").glob("*.py"):
        tree = ast.parse(path.read_text())
        for node in ast.walk(tree):
            if isinstance(node, ast.Import | ast.ImportFrom):
                module = getattr(node, "module", None) or ""
                names = [a.name for a in getattr(node, "names", [])]
                assert not module.startswith("homeassistant") and not any(n.startswith("homeassistant") for n in names), path


def test_all_python_files_compile():
    for path in [*COMP.rglob("*.py"), *(ROOT / "tools").glob("*.py")]:
        compile(path.read_text(), str(path), "exec")


def test_translations_contain_no_html():
    # hassfest rejects strings that look like HTML
    for path in (COMP / "translations").glob("*.json"):
        text = path.read_text(encoding="utf-8")
        assert "<" not in text and ">" not in text.replace("→", ""), path


def test_safe_defaults():
    """Security: HTTP is off by default, the webhook is local only and accepts the Miniserver only, no secret in code."""
    from const import DEFAULTS, OPT_FEEDBACK_OWN, OPT_HTTP_ONLY_MINISERVER, OPT_RECEIVE_HTTP

    assert DEFAULTS[OPT_RECEIVE_HTTP] is False
    assert DEFAULTS[OPT_HTTP_ONLY_MINISERVER] is True
    assert DEFAULTS[OPT_FEEDBACK_OWN] is False
    bridge = (COMP / "bridge.py").read_text()
    assert "local_only=True" in bridge
    assert "if sender != self.miniserver" in bridge
    flow = (COMP / "config_flow.py").read_text()
    assert "secrets.token_hex(16)" in flow
    diag = (COMP / "diagnostics.py").read_text()
    assert "CONF_WEBHOOK_ID" in diag.split("TO_REDACT", 1)[1].split("\n", 1)[0]


def test_no_http_to_loxone():
    """Decision 2026-12: the bridge never calls the Miniserver over HTTP (password in HA, slow, IP lock)."""
    for path in COMP.rglob("*.py"):
        src = path.read_text()
        if path.name == "hue_client.py":
            # the only HTTP client: to the paired Hue bridge, never to the Miniserver
            assert "CONF_MINISERVER" not in src and "miniserver" not in src.lower(), path
            continue
        assert "aiohttp_client" not in src and "ClientSession" not in src, path


def test_export_action_is_admin_only():
    src = (COMP / "__init__.py").read_text()
    assert "async_register_admin_service(" in src and "SERVICE_EXPORT" in src


def test_number_selectors_get_no_empty_unit():
    tree = ast.parse((COMP / "config_flow.py").read_text())
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and getattr(node.func, "attr", "") == "NumberSelectorConfig":
            for kw in node.keywords:
                assert kw.arg != "unit_of_measurement", "set the unit only when it is not None"


def test_release_notes():
    import release_notes

    text = (ROOT / "CHANGELOG.md").read_text()
    manifest = json.loads((COMP / "manifest.json").read_text())["version"]
    assert release_notes.notes(text, manifest).startswith(f"## [{manifest}]")


def test_hacs_and_brand_files():
    hacs = json.loads((ROOT / "hacs.json").read_text())
    assert hacs["name"] == "Loxone Light Bridge"
    # HACS installs the release zip; GitHub counts its downloads.
    assert hacs["zip_release"] is True and hacs["filename"] == "loxone_light_bridge.zip"
    release = (ROOT / ".github" / "workflows" / "release.yaml").read_text()
    assert 'zip -r -X "$GITHUB_WORKSPACE/loxone_light_bridge.zip"' in release
    assert '"loxone_light_bridge.zip"' in release.split("gh release create", 1)[1]
    for name in ("icon.png", "icon@2x.png", "logo.png", "logo@2x.png", "dark_logo.png", "dark_logo@2x.png"):
        assert (COMP / "brand" / name).is_file(), name


def _panel():
    return (COMP / "frontend" / "panel.js").read_text(encoding="utf-8")


def _panel_keys(lang):
    src = _panel()
    block = src.split(f"  {lang}: {{", 1)[1].split("\n  },", 1)[0]
    return set(re.findall(r"(?:^|[\s,{])([a-z0-9_]+):\s*\"", block))


def test_panel_texts_german_and_english():
    en, de = _panel_keys("en"), _panel_keys("de")
    assert len(en) > 100
    assert en == de, sorted(en ^ de)


def test_panel_knows_every_error_and_reason():
    keys = _panel_keys("en")
    for err in set(re.findall(r'errors\[[A-Z_]+\] = "([a-z_]+)"', (COMP / "logic" / "mapping.py").read_text())) | {"not_found"}:
        assert f"e_{err}" in keys, err
    reasons = set(re.findall(r'^R_[A-Z_]+ = "([a-z_]+)"', (COMP / "logic" / "protocol.py").read_text(), re.M))
    reasons |= set(re.findall(r'^R_[A-Z_]+ = "([a-z_]+)"', (COMP / "bridge.py").read_text(), re.M))
    for reason in reasons:
        assert f"r_{reason}" in keys, reason
    for err in ("not_json", "nothing_found", "too_big"):
        assert f"imp_err_{err}" in keys


def test_panel_version_and_safety():
    src = _panel()
    manifest = json.loads((COMP / "manifest.json").read_text())["version"]
    assert f'const VERSION = "{manifest}"' in src
    assert "http://" not in src.replace("http://192.0.2", "") and "https://" not in src  # no external files
    assert "eval(" not in src and "new Function" not in src
    assert "window.confirm" not in src and "alert(" not in src  # no blocking browser dialogs


def test_every_websocket_command_is_admin_only():
    src = (COMP / "websocket.py").read_text()
    commands = src.count("@websocket_api.websocket_command(")
    assert commands >= 9
    assert src.count("@websocket_api.require_admin") == commands
