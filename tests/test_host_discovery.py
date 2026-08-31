from unittest.mock import patch, MagicMock
from modules.network_recon.host_discovery import HostDiscovery


def test_host_discovery_localhost():
    hd = HostDiscovery()
    assert hd.ping("127.0.0.1") is True
    assert "127.0.0.1" in hd.live_hosts


@patch("subprocess.run")
def test_host_discovery_ping_success(mock_run):
    mock_res = MagicMock()
    mock_res.returncode = 0
    mock_run.return_value = mock_res

    hd = HostDiscovery()
    assert hd.ping("192.168.1.100") is True
    assert "192.168.1.100" in hd.live_hosts


@patch("subprocess.run")
@patch.object(HostDiscovery, "is_port_responsive", return_value=False)
def test_host_discovery_ping_failure(mock_responsive, mock_run):
    mock_res = MagicMock()
    mock_res.returncode = 1
    mock_run.return_value = mock_res

    hd = HostDiscovery()
    assert hd.ping("192.168.1.105") is False
    assert "192.168.1.105" not in hd.live_hosts


def test_host_discovery_discover_single_host():
    hd = HostDiscovery()
    with patch.object(hd, "ping", return_value=True) as mock_ping:
        hosts = hd.discover("192.168.1.50")
        assert mock_ping.called
        assert isinstance(hosts, list)


def test_host_discovery_discover_invalid_target():
    hd = HostDiscovery()
    hosts = hd.discover("invalid_target_!#")
    assert hosts == []
