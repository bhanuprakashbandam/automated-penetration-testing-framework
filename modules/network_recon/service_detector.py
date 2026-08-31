import socket
from typing import List, Dict, Any, Optional
from .service_fingerprint import ServiceFingerprint


class ServiceDetector:
    """
    Detects running network services on specified ports using native socket probes
    and fingerprint matching, with optional Nmap integration if present.
    """

    def __init__(self):
        self.fingerprint = ServiceFingerprint()
        self._nmap_available = None
        self._nmap_scanner = None

    def _init_nmap(self):
        """Lazy initialization of Nmap scanner."""
        if self._nmap_available is None:
            try:
                import nmap
                self._nmap_scanner = nmap.PortScanner()
                self._nmap_available = True
            except Exception:
                self._nmap_available = False
                self._nmap_scanner = None
        return self._nmap_available

    def detect(self, ip: str, port: int, banner: Optional[str] = None) -> Dict[str, Any]:
        """
        Detects service name and protocol on a single port.
        """
        service_name = "unknown"

        # 1. Check banner heuristics if banner is available
        if banner and banner not in ("Not Available", "Connection Timed Out", "Connection Refused"):
            inferred = self.fingerprint.identify_from_banner(banner, port)
            if inferred != "Unknown":
                service_name = inferred

        # 2. Check standard port fingerprint if still unknown
        if service_name == "unknown":
            fp_service = self.fingerprint.identify(port)
            if fp_service != "Unknown":
                service_name = fp_service
            else:
                try:
                    service_name = socket.getservbyport(port, "tcp")
                except (OSError, socket.error):
                    service_name = "unknown"

        return {
            "port": port,
            "protocol": "tcp",
            "service": service_name
        }

    def detect_services(self, ip: str, open_ports: Optional[List[int]] = None) -> List[Dict[str, Any]]:
        """
        Detects services for a list of open ports on the target IP.
        """
        if open_ports is None:
            open_ports = []

        services = []
        for port_item in open_ports:
            port = port_item[0] if isinstance(port_item, (tuple, list)) else int(port_item)
            service_info = self.detect(ip, port)
            services.append(service_info)

        return services


# Compatibility function for legacy imports
def detect_services(ip: str, open_ports: Optional[List[int]] = None) -> List[Dict[str, Any]]:
    detector = ServiceDetector()
    return detector.detect_services(ip, open_ports)