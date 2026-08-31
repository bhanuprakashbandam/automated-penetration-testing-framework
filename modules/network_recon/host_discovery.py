import subprocess
import platform
import socket
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List
from config import Config
from .target_validator import TargetValidator


class HostDiscovery:
    """
    Performs ICMP and TCP ping discovery for authorized hosts and subnets.
    """

    def __init__(self, timeout: float = 0.5):
        self.timeout = timeout
        self.live_hosts: List[str] = []

    def ping(self, ip: str) -> bool:
        """
        Pings a single IP using system ping utility or socket probe.
        Returns True if host is reachable, False otherwise.
        """
        ip = ip.strip()
        system = platform.system()

        try:
            # Special case: localhost is always reachable on the local machine
            if ip in ("127.0.0.1", "localhost", "::1"):
                if self.is_port_responsive(ip, [80, 443, 8000, 22, 135, 445]):
                    # Found responding port
                    pass
                # Localhost is inherently live
                if ip not in self.live_hosts:
                    self.live_hosts.append(ip)
                return True

            if system == "Windows":
                # -n 1 (1 packet), -w 500 (500ms timeout)
                command = ["ping", "-n", "1", "-w", str(int(self.timeout * 1000)), ip]
            else:
                # -c 1 (1 packet), -W 1 (1s timeout)
                command = ["ping", "-c", "1", "-W", str(max(1, int(self.timeout))), ip]

            result = subprocess.run(
                command,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=self.timeout + 1.0
            )

            if result.returncode == 0:
                if ip not in self.live_hosts:
                    self.live_hosts.append(ip)
                return True

            # If ICMP ping failed, attempt quick TCP probe on common ports
            if self.is_port_responsive(ip, [80, 443, 22, 445]):
                if ip not in self.live_hosts:
                    self.live_hosts.append(ip)
                return True

        except (subprocess.TimeoutExpired, subprocess.SubprocessError, Exception):
            pass

        return False

    def is_port_responsive(self, ip: str, ports: List[int]) -> bool:
        """Check if any of the given ports respond to a quick TCP connection."""
        for port in ports:
            try:
                with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
                    sock.settimeout(0.3)
                    if sock.connect_ex((ip, port)) == 0:
                        return True
            except Exception:
                continue
        return False

    def discover(self, target: str) -> List[str]:
        """
        Discovers live hosts from an IP, localhost, or subnet/CIDR.
        """
        self.live_hosts = []
        target = target.strip()

        # Validate target
        try:
            info = TargetValidator.validate_target(target)
        except ValueError as err:
            print(f"[-] Validation Error: {err}")
            return []

        targets_to_scan = []

        if info["type"] == "localhost":
            targets_to_scan = ["127.0.0.1"]
        elif info["type"] == "ipv4" or info["type"] == "hostname":
            targets_to_scan = [info["target"]]
        elif info["type"] == "cidr":
            try:
                targets_to_scan = TargetValidator.expand_network(info["target"])
            except ValueError as err:
                print(f"[-] Subnet Error: {err}")
                return []
        else:
            # Fallback legacy prefix
            if "." in target and len(target.split(".")) == 4:
                prefix = ".".join(target.split(".")[:3])
                targets_to_scan = [f"{prefix}.{i}" for i in range(1, 255)]
            else:
                targets_to_scan = [target]

        max_workers = min(len(targets_to_scan), Config.MAX_THREADS if hasattr(Config, "MAX_THREADS") else 50)
        max_workers = max(1, max_workers)

        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            future_to_ip = {executor.submit(self.ping, ip): ip for ip in targets_to_scan}
            for future in as_completed(future_to_ip):
                ip = future_to_ip[future]
                try:
                    is_alive = future.result()
                    if is_alive:
                        print(f"[+] Host Alive : {ip}")
                except Exception as ex:
                    # Never crash the entire discovery
                    pass

        return self.live_hosts