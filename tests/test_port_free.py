"""The port check of the setup dialog: bind, then close at once (runs where Home Assistant is installed)."""

from unittest.mock import MagicMock, patch

import pytest

pytest.importorskip("homeassistant")

from custom_components.loxone_light_bridge import config_flow  # noqa: E402


def test_port_free_binds_and_closes() -> None:
    sock = MagicMock()
    with patch.object(config_flow.socket, "socket", return_value=sock):
        assert config_flow._port_free("192.0.2.5", 7010) is True
        sock.bind.side_effect = OSError("in use")
        assert config_flow._port_free("192.0.2.5", 7010) is False
    assert sock.close.call_count == 2
