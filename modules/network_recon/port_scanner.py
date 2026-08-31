import socket
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Tuple
from config import Config
from .target_validator import TargetValidator


class PortScanner:
    """
    Multi-threaded TCP port scanner for authorized network assessments.
    """

    def __init__(self, timeout: float = None):
        self.timeout = timeout if timeout is not None else getattr(Config, "DEFAULT_TIMEOUT", 1.0)
        self.open_ports: List[Tuple[int, str]] = []

    def scan_port(self, ip: str, port: int) -> Tuple[int, str, bool]:
        """
        Scans a single TCP port on the target IP.
        Returns (port, service_name, is_open).
        """
        sock = None
        is_open = False
        service = "Unknown"

        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(self.timeout)

            result = sock.connect_ex((ip, port))

            if result == 0:
                is_open = True
                try:
                    service = socket.getservbyport(port, "tcp")
                except (OSError, socket.error):
                    service = "Unknown"

        except (socket.timeout, socket.error, OSError):
            is_open = False
        except Exception:
            is_open = False
        finally:
            if sock:
                try:
                    sock.close()
                except Exception:
                    pass

        return port, service, is_open

    def scan(self, ip: str, start_port: int, end_port: int) -> List[Tuple[int, str]]:
        """
        Scans a range of ports on the target IP.
        Returns a sorted list of tuples: [(port, service), ...].
        """
        self.open_ports = []

        start_p, end_p = TargetValidator.validate_port_range(start_port, end_port)
        total_ports = end_p - start_p + 1

        max_threads = getattr(Config, "MAX_THREADS", 100)
        workers = min(total_ports, max_threads)
        workers = max(1, workers)

        discovered = []

        with ThreadPoolExecutor(max_workers=workers) as executor:
            future_to_port = {
                executor.submit(self.scan_port, ip, port): port
                for port in range(start_p, end_p + 1)
            }

            for future in as_completed(future_to_port):
                try:
                    port, service, is_open = future.result()
                    if is_open:
                        print(f"[+] Port {port} OPEN ({service})")
                        discovered.append((port, service))
                except Exception:
                    pass

        # Sort by port number ascending
        self.open_ports = sorted(discovered, key=lambda x: x[0])
        return self.open_ports