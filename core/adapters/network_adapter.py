from typing import Dict, Any, List
from core.interfaces import BaseAdapter
from modules.network_recon.recon_manager import ReconManager
from modules.network_recon.host_discovery import HostDiscovery


class NetworkAdapter(BaseAdapter):
    """
    Adapter integrating Network Reconnaissance into the Core Assessment architecture.
    """

    def __init__(self, db_file: str = None):
        self.recon_manager = ReconManager(db_file=db_file)
        self.host_discovery = HostDiscovery()

    def name(self) -> str:
        return "network_recon"

    def is_available(self) -> bool:
        return True

    def discover_hosts(self, target: str) -> List[str]:
        """Discover alive hosts on target/subnet."""
        return self.host_discovery.discover(target)

    def execute(self, target: str = "127.0.0.1", start_port: int = 1, end_port: int = 1000, **kwargs) -> Dict[str, Any]:
        """
        Executes full network reconnaissance scan.
        """
        return self.recon_manager.run(target=target, start_port=start_port, end_port=end_port)
