from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import Optional, Dict, Any, List


@dataclass
class NetworkAsset:
    """
    Structured internal representation of a discovered network asset / open service.
    Maintains compatibility with legacy dictionary formats used by reports and database.
    """
    target: str
    host: str
    port: int
    protocol: str = "tcp"
    state: str = "open"
    service: str = "unknown"
    product: str = "unknown"
    version: str = "unknown"
    operating_system: str = "unknown"
    banner: str = "Not Available"
    discovery_method: str = "tcp_connect"
    timestamp: str = field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

    def to_dict(self) -> Dict[str, Any]:
        """Convert NetworkAsset to standard dictionary format for legacy reports and database."""
        return {
            "port": self.port,
            "service": self.service,
            "product": self.product,
            "version": self.version,
            "operating_system": self.operating_system,
            "banner": self.banner,
            "target": self.target,
            "host": self.host,
            "protocol": self.protocol,
            "state": self.state,
            "discovery_method": self.discovery_method,
            "timestamp": self.timestamp
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any], default_target: str = "127.0.0.1") -> "NetworkAsset":
        """Create NetworkAsset instance from a dictionary."""
        return cls(
            target=data.get("target", default_target),
            host=data.get("host", default_target),
            port=int(data["port"]),
            protocol=data.get("protocol", "tcp"),
            state=data.get("state", "open"),
            service=data.get("service", "unknown"),
            product=data.get("product", "unknown"),
            version=data.get("version", "unknown"),
            operating_system=data.get("operating_system", "unknown"),
            banner=data.get("banner", "Not Available"),
            discovery_method=data.get("discovery_method", "tcp_connect"),
            timestamp=data.get("timestamp", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        )


class NetworkInventory:
    """
    In-memory registry of discovered network assets during a reconnaissance engagement.
    """

    def __init__(self):
        self.assets: List[NetworkAsset] = []

    def add_asset(self, asset: NetworkAsset) -> None:
        """Add a discovered network asset."""
        self.assets.append(asset)

    def get_assets(self) -> List[NetworkAsset]:
        """Return all discovered assets."""
        return list(self.assets)

    def to_dict_list(self) -> List[Dict[str, Any]]:
        """Return all assets as a list of dictionaries for database/report compatibility."""
        return [asset.to_dict() for asset in self.assets]

    def clear(self) -> None:
        """Clear the inventory."""
        self.assets.clear()
