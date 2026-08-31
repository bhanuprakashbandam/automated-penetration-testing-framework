from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, Any, List, Optional


@dataclass
class WiFiSecurityInfo:
    """
    Encapsulates parsed security, authentication, and cipher characteristics of a Wi-Fi network.
    """
    security_type: str = "Unknown"  # Open, WEP, WPA-Personal, WPA2-Personal, WPA3-Personal, WPA-Enterprise, WPA2-Enterprise, WPA3-Enterprise, Unknown
    authentication: str = "Unknown"  # e.g., Open, WEP, WPA-Personal, WPA2-Personal, WPA3-Personal, 802.1X
    encryption: str = "Unknown"  # e.g., None, WEP, TKIP, CCMP, GCMP, AES
    is_open: bool = False
    is_wep: bool = False
    is_wpa_legacy: bool = False
    is_wpa2: bool = False
    is_wpa3: bool = False
    is_enterprise: bool = False

    def to_dict(self) -> Dict[str, Any]:
        """Convert security info to dictionary representation."""
        return {
            "security_type": self.security_type,
            "authentication": self.authentication,
            "encryption": self.encryption,
            "is_open": self.is_open,
            "is_wep": self.is_wep,
            "is_wpa_legacy": self.is_wpa_legacy,
            "is_wpa2": self.is_wpa2,
            "is_wpa3": self.is_wpa3,
            "is_enterprise": self.is_enterprise
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "WiFiSecurityInfo":
        """Construct WiFiSecurityInfo from dictionary."""
        return cls(
            security_type=data.get("security_type", "Unknown"),
            authentication=data.get("authentication", "Unknown"),
            encryption=data.get("encryption", "Unknown"),
            is_open=bool(data.get("is_open", False)),
            is_wep=bool(data.get("is_wep", False)),
            is_wpa_legacy=bool(data.get("is_wpa_legacy", False)),
            is_wpa2=bool(data.get("is_wpa2", False)),
            is_wpa3=bool(data.get("is_wpa3", False)),
            is_enterprise=bool(data.get("is_enterprise", False))
        )


@dataclass
class WiFiInterface:
    """
    Structured representation of a local wireless interface and its current connection state.
    """
    name: str = "Unknown"
    description: str = "Unknown"
    guid: str = ""
    physical_address: str = "Unknown"
    state: str = "disconnected"  # connected, disconnected, disabled, unavailable
    ssid: Optional[str] = None
    bssid: Optional[str] = None
    network_type: str = "Infrastructure"
    radio_type: str = "Unknown"  # 802.11n, 802.11ac, 802.11ax, etc.
    authentication: str = "Unknown"
    cipher: str = "Unknown"
    channel: Optional[int] = None
    receive_rate_mbps: Optional[float] = None
    transmit_rate_mbps: Optional[float] = None
    signal_percent: Optional[int] = None
    profile: Optional[str] = None
    driver_info: str = ""
    timestamp: str = field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

    def to_dict(self) -> Dict[str, Any]:
        """Convert wireless interface model to dictionary."""
        return {
            "name": self.name,
            "description": self.description,
            "guid": self.guid,
            "physical_address": self.physical_address,
            "state": self.state,
            "ssid": self.ssid,
            "bssid": self.bssid,
            "network_type": self.network_type,
            "radio_type": self.radio_type,
            "authentication": self.authentication,
            "cipher": self.cipher,
            "channel": self.channel,
            "receive_rate_mbps": self.receive_rate_mbps,
            "transmit_rate_mbps": self.transmit_rate_mbps,
            "signal_percent": self.signal_percent,
            "profile": self.profile,
            "driver_info": self.driver_info,
            "timestamp": self.timestamp
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "WiFiInterface":
        """Construct WiFiInterface instance from dictionary."""
        return cls(
            name=data.get("name", "Unknown"),
            description=data.get("description", "Unknown"),
            guid=data.get("guid", ""),
            physical_address=data.get("physical_address", "Unknown"),
            state=data.get("state", "disconnected"),
            ssid=data.get("ssid"),
            bssid=data.get("bssid"),
            network_type=data.get("network_type", "Infrastructure"),
            radio_type=data.get("radio_type", "Unknown"),
            authentication=data.get("authentication", "Unknown"),
            cipher=data.get("cipher", "Unknown"),
            channel=int(data["channel"]) if data.get("channel") is not None else None,
            receive_rate_mbps=float(data["receive_rate_mbps"]) if data.get("receive_rate_mbps") is not None else None,
            transmit_rate_mbps=float(data["transmit_rate_mbps"]) if data.get("transmit_rate_mbps") is not None else None,
            signal_percent=int(data["signal_percent"]) if data.get("signal_percent") is not None else None,
            profile=data.get("profile"),
            driver_info=data.get("driver_info", ""),
            timestamp=data.get("timestamp", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        )


@dataclass
class WiFiNetwork:
    """
    Structured representation of a nearby broadcasted wireless network (BSSID/Access Point).
    """
    ssid: str = "<Hidden SSID>"
    bssid: str = "00:00:00:00:00:00"
    signal_percent: int = 0
    channel: Optional[int] = None
    frequency_ghz: Optional[float] = None
    band: str = "2.4 GHz"  # 2.4 GHz, 5 GHz, 6 GHz, Unknown
    radio_type: str = "Unknown"  # 802.11n, 802.11ac, 802.11ax, etc.
    network_type: str = "Infrastructure"
    security: WiFiSecurityInfo = field(default_factory=WiFiSecurityInfo)
    is_hidden: bool = False
    interface: str = "Wireless"
    rates_mbps: List[float] = field(default_factory=list)
    discovered_at: str = field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

    def to_dict(self) -> Dict[str, Any]:
        """Convert WiFiNetwork to dictionary representation."""
        return {
            "ssid": self.ssid,
            "bssid": self.bssid,
            "signal_percent": self.signal_percent,
            "channel": self.channel,
            "frequency_ghz": self.frequency_ghz,
            "band": self.band,
            "radio_type": self.radio_type,
            "network_type": self.network_type,
            "security": self.security.to_dict() if hasattr(self.security, "to_dict") else self.security,
            "is_hidden": self.is_hidden,
            "interface": self.interface,
            "rates_mbps": self.rates_mbps,
            "discovered_at": self.discovered_at
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "WiFiNetwork":
        """Construct WiFiNetwork instance from dictionary."""
        sec_raw = data.get("security", {})
        sec_obj = WiFiSecurityInfo.from_dict(sec_raw) if isinstance(sec_raw, dict) else sec_raw

        return cls(
            ssid=data.get("ssid", "<Hidden SSID>"),
            bssid=data.get("bssid", "00:00:00:00:00:00"),
            signal_percent=int(data.get("signal_percent", 0)),
            channel=int(data["channel"]) if data.get("channel") is not None else None,
            frequency_ghz=float(data["frequency_ghz"]) if data.get("frequency_ghz") is not None else None,
            band=data.get("band", "2.4 GHz"),
            radio_type=data.get("radio_type", "Unknown"),
            network_type=data.get("network_type", "Infrastructure"),
            security=sec_obj,
            is_hidden=bool(data.get("is_hidden", False)),
            interface=data.get("interface", "Wireless"),
            rates_mbps=data.get("rates_mbps", []),
            discovered_at=data.get("discovered_at", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        )
