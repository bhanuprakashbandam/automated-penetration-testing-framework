import socket


class BannerGrabber:
    """
    Retrieves service banners from open TCP ports safely.
    """

    HTTP_PORTS = {80, 443, 8000, 8080, 8180, 8443, 8888, 5000, 3000}

    def __init__(self, timeout: float = 2.0):
        self.timeout = timeout

    def grab(self, ip: str, port: int) -> str:
        """
        Connects to target port and retrieves service banner.
        Returns banner string or safe status indicator ('Not Available', 'Connection Timed Out', etc.).
        """
        sock = None
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(self.timeout)
            sock.connect((ip, int(port)))

            # HTTP services typically require an explicit HTTP request
            if port in self.HTTP_PORTS:
                request = (
                    f"GET / HTTP/1.1\r\n"
                    f"Host: {ip}\r\n"
                    "User-Agent: PentestFramework/1.0\r\n"
                    "Accept: */*\r\n"
                    "Connection: close\r\n\r\n"
                )
                sock.sendall(request.encode("utf-8", errors="ignore"))
            else:
                # Some services send a banner immediately on connect (SSH, FTP, SMTP);
                # For others, a CRLF triggers a prompt
                try:
                    sock.sendall(b"\r\n")
                except Exception:
                    pass

            raw_data = sock.recv(4096)
            if not raw_data:
                return "Not Available"

            banner = raw_data.decode("utf-8", errors="replace").strip()

            # For HTTP responses, extract headers or Server header if available
            if port in self.HTTP_PORTS:
                if "\r\n\r\n" in banner:
                    banner = banner.split("\r\n\r\n")[0]
                elif "\n\n" in banner:
                    banner = banner.split("\n\n")[0]

            return banner if banner else "Not Available"

        except socket.timeout:
            return "Connection Timed Out"
        except (ConnectionRefusedError, ConnectionResetError):
            return "Connection Refused"
        except (OSError, socket.error):
            return "Not Available"
        except Exception:
            return "Not Available"
        finally:
            if sock:
                try:
                    sock.close()
                except Exception:
                    pass