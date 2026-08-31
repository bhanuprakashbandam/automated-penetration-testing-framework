import socket
from unittest.mock import patch, MagicMock
from modules.network_recon.banner_grabber import BannerGrabber


@patch("socket.socket")
def test_banner_grabber_http(mock_socket_cls):
    mock_sock = MagicMock()
    mock_sock.recv.return_value = b"HTTP/1.1 200 OK\r\nServer: Apache/2.4.52 (Ubuntu)\r\n\r\n<html>"
    mock_socket_cls.return_value = mock_sock

    bg = BannerGrabber(timeout=0.5)
    banner = bg.grab("127.0.0.1", 80)

    assert "Apache/2.4.52" in banner
    mock_sock.sendall.assert_called()
    mock_sock.close.assert_called()


@patch("socket.socket")
def test_banner_grabber_ssh(mock_socket_cls):
    mock_sock = MagicMock()
    mock_sock.recv.return_value = b"SSH-2.0-OpenSSH_8.9p1 Ubuntu-3ubuntu0.1\r\n"
    mock_socket_cls.return_value = mock_sock

    bg = BannerGrabber(timeout=0.5)
    banner = bg.grab("127.0.0.1", 22)

    assert "OpenSSH_8.9p1" in banner
    mock_sock.close.assert_called()


@patch("socket.socket")
def test_banner_grabber_timeout(mock_socket_cls):
    mock_sock = MagicMock()
    mock_sock.connect.side_effect = socket.timeout
    mock_socket_cls.return_value = mock_sock

    bg = BannerGrabber(timeout=0.1)
    banner = bg.grab("127.0.0.1", 80)

    assert banner == "Connection Timed Out"
    mock_sock.close.assert_called()


@patch("socket.socket")
def test_banner_grabber_refused(mock_socket_cls):
    mock_sock = MagicMock()
    mock_sock.connect.side_effect = ConnectionRefusedError
    mock_socket_cls.return_value = mock_sock

    bg = BannerGrabber(timeout=0.1)
    banner = bg.grab("127.0.0.1", 80)

    assert banner == "Connection Refused"
    mock_sock.close.assert_called()
