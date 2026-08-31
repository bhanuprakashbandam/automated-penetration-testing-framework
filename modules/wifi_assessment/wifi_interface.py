import re
import platform
import subprocess
from typing import List, Optional
from modules.network_recon.logger import Logger
from .models import WiFiInterface


class WiFiInterfaceDetector:
    """
    Detects and inspects local wireless network interfaces across supported operating systems.
    Executes safe, passive OS commands without monitor mode or raw packet crafting.
    """

    def __init__(self, timeout: int = 10):
        self.timeout = timeout
        self.logger = Logger()

    def get_interfaces(self) -> List[WiFiInterface]:
        """
        Detects all wireless interfaces and queries their current operational status.
        """
        os_name = platform.system()
        if os_name == "Windows":
            return self._get_windows_interfaces()
        elif os_name == "Linux":
            return self._get_linux_interfaces()
        else:
            self.logger.warning(f"Wi-Fi interface detection is not natively supported on OS: {os_name}")
            return []

    def _get_windows_interfaces(self) -> List[WiFiInterface]:
        """
        Queries Windows Wi-Fi interfaces using native 'netsh wlan show interfaces'.
        """
        try:
            cmd = ["netsh", "wlan", "show", "interfaces"]
            res = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=self.timeout,
                check=False
            )

            if res.returncode != 0:
                self.logger.warning(
                    f"netsh wlan show interfaces returned exit code {res.returncode}: {res.stderr.strip()}"
                )
                return []

            return self.parse_windows_interfaces_output(res.stdout)

        except FileNotFoundError:
            self.logger.error("Command 'netsh' not found on system path.")
            return []
        except subprocess.TimeoutExpired:
            self.logger.error(f"Timeout ({self.timeout}s) querying Windows wireless interfaces.")
            return []
        except Exception as err:
            self.logger.error(f"Unexpected error querying Windows wireless interfaces: {err}")
            return []

    @classmethod
    def parse_windows_interfaces_output(cls, output: str) -> List[WiFiInterface]:
        """
        Parses stdout from 'netsh wlan show interfaces' into structured WiFiInterface instances.
        Supports both legacy 'BSSID' and modern Windows 10/11 'AP BSSID' output formats.
        """
        interfaces: List[WiFiInterface] = []
        if not output or "There is no wireless interface on the system" in output:
            return interfaces

        # Each interface block starts with "Name" or follows empty lines between interface headers
        raw_blocks = re.split(r"\n(?=\s*Name\s*:)", output.strip())

        for block in raw_blocks:
            if not block.strip() or "Name" not in block:
                continue

            data = {}
            for line in block.splitlines():
                if ":" in line:
                    key, val = line.split(":", 1)
                    data[key.strip().lower()] = val.strip()

            name = data.get("name", "Unknown")
            if name == "Unknown":
                continue

            state = data.get("state", "disconnected").lower()
            desc = data.get("description", "Unknown Wireless Adapter")
            guid = data.get("guid", "")
            mac = data.get("physical address", "Unknown")
            ssid = data.get("ssid") if state == "connected" or data.get("ssid") else None
            raw_bssid = data.get("ap bssid") or data.get("bssid")
            bssid = raw_bssid if (state == "connected" or raw_bssid) else None

            net_type = data.get("network type", "Infrastructure")
            radio = data.get("radio type", "Unknown")
            auth = data.get("authentication", "Unknown")
            cipher = data.get("cipher", "Unknown")
            profile = data.get("profile")

            channel = None
            if "channel" in data and data["channel"].isdigit():
                channel = int(data["channel"])

            rx_rate = None
            if "receive rate (mbps)" in data:
                try:
                    rx_rate = float(data["receive rate (mbps)"].split()[0])
                except ValueError:
                    pass

            tx_rate = None
            if "transmit rate (mbps)" in data:
                try:
                    tx_rate = float(data["transmit rate (mbps)"].split()[0])
                except ValueError:
                    pass

            signal = None
            if "signal" in data:
                sig_match = re.search(r"(\d+)%", data["signal"])
                if sig_match:
                    signal = int(sig_match.group(1))

            iface = WiFiInterface(
                name=name,
                description=desc,
                guid=guid,
                physical_address=mac,
                state=state,
                ssid=ssid,
                bssid=bssid,
                network_type=net_type,
                radio_type=radio,
                authentication=auth,
                cipher=cipher,
                channel=channel,
                receive_rate_mbps=rx_rate,
                transmit_rate_mbps=tx_rate,
                signal_percent=signal,
                profile=profile,
                driver_info=desc
            )
            interfaces.append(iface)

        return interfaces

    def _get_linux_interfaces(self) -> List[WiFiInterface]:
        """
        Gracefully queries Linux wireless interfaces using nmcli / ip link where available.
        """
        interfaces: List[WiFiInterface] = []
        try:
            # Check nmcli first
            cmd = ["nmcli", "-t", "-f", "DEVICE,TYPE,STATE,CONNECTION", "dev"]
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=self.timeout, check=False)
            if res.returncode == 0 and res.stdout:
                for line in res.stdout.splitlines():
                    parts = line.strip().split(":")
                    if len(parts) >= 3 and parts[1].lower() in ("wifi", "wireless"):
                        dev_name = parts[0]
                        dev_state = "connected" if parts[2].lower() == "connected" else "disconnected"
                        conn_name = parts[3] if len(parts) > 3 and parts[3] else None
                        interfaces.append(WiFiInterface(
                            name=dev_name,
                            description=f"Linux Wireless Interface ({dev_name})",
                            state=dev_state,
                            ssid=conn_name,
                            driver_info="Linux NetworkManager"
                        ))
                return interfaces
        except Exception:
            pass

        # Fallback to sysfs inspection
        try:
            import os
            net_path = "/sys/class/net"
            if os.path.exists(net_path):
                for iface_name in os.listdir(net_path):
                    wireless_dir = os.path.join(net_path, iface_name, "wireless")
                    phy80211_dir = os.path.join(net_path, iface_name, "phy80211")
                    if os.path.exists(wireless_dir) or os.path.exists(phy80211_dir):
                        interfaces.append(WiFiInterface(
                            name=iface_name,
                            description=f"Linux Wireless Device ({iface_name})",
                            state="unknown",
                            driver_info="Linux Kernel sysfs"
                        ))
        except Exception as err:
            self.logger.warning(f"Error inspecting Linux sysfs for wireless devices: {err}")

        return interfaces
