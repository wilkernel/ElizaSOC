"""
Garante que a resposta automatizada nunca bloqueia alvos perigosos.

Os IPs chegam de alertas (dados controlados por quem gera o tráfego), então
precisam ser validados antes de virar argumento do iptables.
"""
from unittest.mock import patch

import pytest

from src.infrastructure.services.response_automation import (
    SimpleResponseAutomation,
    parse_blockable_ip,
)


@pytest.mark.parametrize(
    "value, expected",
    [
        ("203.0.113.7", "203.0.113.7"),
        (" 198.51.100.20 ", "198.51.100.20"),
        ("2001:db8::1", "2001:db8::1"),
        ("10.0.0.5", "10.0.0.5"),
    ],
)
def test_accepts_single_routable_ip(value, expected):
    assert parse_blockable_ip(value) == expected


@pytest.mark.parametrize(
    "value",
    [
        "0.0.0.0/0",  # bloquearia toda a internet
        "10.0.0.0/8",  # redes inteiras não são aceitas
        "0.0.0.0",
        "127.0.0.1",
        "::1",
        "224.0.0.1",
        "169.254.1.1",
        "-F",  # seria lido como opção do iptables
        "1.2.3.4; rm -rf /",
        "",
        "evil.example.com",
    ],
)
def test_rejects_dangerous_or_invalid_targets(value):
    assert parse_blockable_ip(value) is None


class TestBlockIp:
    @pytest.fixture
    def automation(self, tmp_path):
        return SimpleResponseAutomation(quarantine_dir=str(tmp_path))

    def test_invalid_target_is_refused_and_not_recorded(self, automation):
        assert automation.block_ip("0.0.0.0/0", "teste") is False
        assert automation.blocked_ips == set()

    @patch("src.infrastructure.services.response_automation.os.geteuid", return_value=0)
    @patch("src.infrastructure.services.response_automation.shutil.which", return_value="/usr/sbin/iptables")
    @patch("src.infrastructure.services.response_automation.subprocess.run")
    def test_valid_ip_calls_iptables_without_shell(self, run, _which, _euid, automation):
        assert automation.block_ip("203.0.113.7", "teste") is True

        args = run.call_args[0][0]
        assert args == ["/usr/sbin/iptables", "-A", "INPUT", "-s", "203.0.113.7", "-j", "DROP"]
        assert run.call_args.kwargs.get("shell", False) is False
        assert "203.0.113.7" in automation.blocked_ips

    @patch("src.infrastructure.services.response_automation.os.geteuid", return_value=0)
    @patch("src.infrastructure.services.response_automation.subprocess.run")
    def test_hostname_endpoint_is_recorded_without_iptables(self, run, _euid, automation):
        assert automation.isolate_endpoint("workstation-12", "teste") is True

        run.assert_not_called()
        assert "workstation-12" in automation.isolated_endpoints
