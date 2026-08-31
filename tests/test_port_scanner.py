from unittest.mock import patch, MagicMock
from modules.network_recon.port_scanner import PortScanner


@patch("socket.socket")
def test_port_scanner_scan_open_port(mock_socket_cls):
    mock_sock = MagicMock()
    mock_sock.connect_ex.return_value = 0
    mock_socket_cls.return_value = mock_sock

    scanner = PortScanner(timeout=0.1)
    port, service, is_open = scanner.scan_port("127.0.0.1", 80)

    assert port == 80
    assert is_open is True
    mock_sock.close.assert_called()


@patch("socket.socket")
def test_port_scanner_scan_closed_port(mock_socket_cls):
    mock_sock = MagicMock()
    mock_sock.connect_ex.return_value = 111  # Connection refused / non-zero
    mock_socket_cls.return_value = mock_sock

    scanner = PortScanner(timeout=0.1)
    port, service, is_open = scanner.scan_port("127.0.0.1", 9999)

    assert port == 9999
    assert is_open is False


def test_port_scanner_scan_range():
    scanner = PortScanner(timeout=0.1)

    def fake_scan_port(ip, port):
        if port in (80, 443):
            return port, "HTTP" if port == 80 else "HTTPS", True
        return port, "Unknown", False

    with patch.object(scanner, "scan_port", side_effect=fake_scan_port):
        results = scanner.scan("127.0.0.1", 75, 450)
        assert len(results) == 2
        assert results[0][0] == 80
        assert results[1][0] == 443
