import re
import platform
import subprocess
from typing import List, Dict, Any, Optional
from modules.network_recon.logger import Logger
from .models import WiFiNetwork, WiFiSecurityInfo


class WiFiScanner:
    """
    Performs passive, non-destructive discovery and enumeration of nearby wireless networks (SSID/BSSID).
    Never transmits deauthentication frames, never injects raw packets, and requires no monitor mode.
    """

    def __init__(self, timeout: int = 15):
        self.timeout = timeout
        self.logger = Logger()


    @classmethod
    def channel_to_frequency(cls, channel: Optional[int]) -> tuple[Optional[float], str]:
        """
        Converts an 802.11 channel number to its approximate center frequency in GHz and band name.
        """
        if channel is None or channel <= 0:
            return None, "Unknown"

        if 1 <= channel <= 13:
            freq = round(2.407 + (channel * 0.005), 3)
            return freq, "2.4 GHz"
        elif channel == 14:
            return 2.484, "2.4 GHz"
        elif 32 <= channel <= 177:
            freq = round(5.000 + (channel * 0.005), 3)
            return freq, "5 GHz"
        elif channel > 177:
            freq = round(5.950 + (channel * 0.005), 3)
            return freq, "6 GHz"

        return None, "Unknown"

    @classmethod
    def classify_security(cls, auth_str: str, enc_str: str) -> WiFiSecurityInfo:
        """
        Deterministically classifies the security protocol, authentication mode, and encryption cipher.
        """
        auth_norm = auth_str.strip()
        enc_norm = enc_str.strip()

        is_open = False
        is_wep = False
        is_wpa_legacy = False
        is_wpa2 = False
        is_wpa3 = False
        is_enterprise = False

        auth_upper = auth_norm.upper()
        enc_upper = enc_norm.upper()

        if "802.1X" in auth_upper or "ENTERPRISE" in auth_upper or "EAP" in auth_upper:
            is_enterprise = True

        if "WEP" in enc_upper or "WEP" in auth_upper:
            sec_type = "WEP"
            is_wep = True
        elif ("OPEN" in auth_upper and ("NONE" in enc_upper or not enc_upper)) or (auth_upper == "OPEN" and enc_upper == "NONE"):
            sec_type = "Open"
            is_open = True
        elif "WPA3" in auth_upper or "SAE" in auth_upper or "OWE" in auth_upper:
            sec_type = "WPA3-Enterprise" if is_enterprise else "WPA3-Personal"
            is_wpa3 = True
        elif "WPA2" in auth_upper or "RSN" in auth_upper:
            sec_type = "WPA2-Enterprise" if is_enterprise else "WPA2-Personal"
            is_wpa2 = True
        elif "WPA" in auth_upper or "TKIP" in enc_upper:
            sec_type = "WPA-Enterprise" if is_enterprise else "WPA-Personal"
            is_wpa_legacy = True
        elif enc_upper in ("CCMP", "AES", "GCMP"):
            sec_type = "WPA2-Personal"
            is_wpa2 = True
        elif not auth_norm or auth_norm.lower() == "unknown":
            sec_type = "Unknown"
        else:
            sec_type = auth_norm

        return WiFiSecurityInfo(
            security_type=sec_type,
            authentication=auth_norm if auth_norm else "Unknown",
            encryption=enc_norm if enc_norm else "Unknown",
            is_open=is_open,
            is_wep=is_wep,
            is_wpa_legacy=is_wpa_legacy,
            is_wpa2=is_wpa2,
            is_wpa3=is_wpa3,
            is_enterprise=is_enterprise
        )

    def scan(self, interface: Optional[str] = None) -> List[WiFiNetwork]:
        """
        Scans for visible Wi-Fi networks using OS-native wireless subsystem APIs.
        """
        os_name = platform.system()
        if os_name == "Windows":
            return self._scan_windows(interface=interface)
        elif os_name == "Linux":
            return self._scan_linux(interface=interface)
        else:
            self.logger.warning(f"Wi-Fi scanning is not natively supported on OS: {os_name}")
            return []

    def _scan_windows(self, interface: Optional[str] = None) -> List[WiFiNetwork]:
        """
        Executes 'netsh wlan show networks mode=bssid' on Windows.
        """
        try:
            cmd = ["netsh", "wlan", "show", "networks", "mode=bssid"]
            if interface:
                cmd.append(f"interface={interface}")

            res = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=self.timeout,
                check=False
            )

            if res.returncode != 0:
                self.logger.warning(
                    f"netsh wlan show networks returned code {res.returncode}: {res.stderr.strip()}"
                )
                return []

            return self.parse_windows_scan_output(res.stdout, default_interface=interface or "Wi-Fi")

        except FileNotFoundError:
            self.logger.error("Command 'netsh' not found on system path.")
            return []
        except subprocess.TimeoutExpired:
            self.logger.error(f"Timeout ({self.timeout}s) scanning Windows wireless networks.")
            return []
        except Exception as err:
            self.logger.error(f"Unexpected error during Windows Wi-Fi scan: {err}")
            return []

    @classmethod
    def parse_windows_scan_output(cls, output: str, default_interface: str = "Wi-Fi") -> List[WiFiNetwork]:
        """
        Parses output from 'netsh wlan show networks mode=bssid'.
        Supports multi-BSSID networks, hidden SSIDs, authentication/encryption extraction, and radio parsing.
        """
        networks: List[WiFiNetwork] = []
        if not output or "There are 0 networks currently visible" in output or "The Wireless AutoConfig Service" in output:
            return networks

        # Extract interface name if present at top
        iface_match = re.search(r"Interface name\s*:\s*(.+)", output)
        active_iface = iface_match.group(1).strip() if iface_match else default_interface

        # Split output into SSID blocks: "SSID <N> : <name>"
        ssid_blocks = re.split(r"\n(?=\s*SSID\s+\d+\s*:)", output)

        for block in ssid_blocks:
            if not block.strip() or "SSID " not in block:
                continue

            lines = block.splitlines()
            ssid_header = lines[0] if lines else ""
            ssid_match = re.search(r"SSID\s+\d+\s*:\s*(.*)", ssid_header)
            raw_ssid = ssid_match.group(1).strip() if ssid_match else ""
            is_hidden = not bool(raw_ssid)
            ssid_name = raw_ssid if raw_ssid else "<Hidden SSID>"

            # Parse SSID-level properties (Network type, Authentication, Encryption)
            net_type = "Infrastructure"
            auth_str = "Unknown"
            enc_str = "Unknown"

            # Split BSSID sections inside the SSID block
            bssid_blocks = re.split(r"\n(?=\s*BSSID\s+\d+\s*:)", block)

            # Process top lines before first BSSID block for SSID-level metadata
            for line in bssid_blocks[0].splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    k_clean = k.strip().lower()
                    v_clean = v.strip()
                    if k_clean == "network type":
                        net_type = v_clean
                    elif k_clean == "authentication":
                        auth_str = v_clean
                    elif k_clean == "encryption":
                        enc_str = v_clean

            sec_info = cls.classify_security(auth_str, enc_str)

            # Process each BSSID block
            for b_idx in range(1, len(bssid_blocks)):
                b_block = bssid_blocks[b_idx]
                b_lines = b_block.splitlines()
                if not b_lines:
                    continue

                bssid_header = b_lines[0]
                bssid_match = re.search(r"BSSID\s+\d+\s*:\s*([0-9a-fA-F:-]+)", bssid_header)
                bssid_val = bssid_match.group(1).strip() if bssid_match else "00:00:00:00:00:00"

                signal_pct = 0
                radio_val = "Unknown"
                channel_val = None
                rates_list: List[float] = []

                for b_line in b_lines[1:]:
                    if ":" in b_line:
                        bk, bv = b_line.split(":", 1)
                        bk_clean = bk.strip().lower()
                        bv_clean = bv.strip()

                        if "signal" in bk_clean:
                            sig_m = re.search(r"(\d+)%", bv_clean)
                            if sig_m:
                                signal_pct = int(sig_m.group(1))
                        elif "radio type" in bk_clean:
                            radio_val = bv_clean
                        elif "channel" in bk_clean:
                            if bv_clean.isdigit():
                                channel_val = int(bv_clean)
                        elif "rates" in bk_clean:
                            for token in bv_clean.split():
                                try:
                                    rates_list.append(float(token))
                                except ValueError:
                                    pass

                freq_ghz, band_name = cls.channel_to_frequency(channel_val)

                net_obj = WiFiNetwork(
                    ssid=ssid_name,
                    bssid=bssid_val,
                    signal_percent=signal_pct,
                    channel=channel_val,
                    frequency_ghz=freq_ghz,
                    band=band_name,
                    radio_type=radio_val,
                    network_type=net_type,
                    security=sec_info,
                    is_hidden=is_hidden,
                    interface=active_iface,
                    rates_mbps=rates_list
                )
                networks.append(net_obj)

        return networks

    def _scan_linux(self, interface: Optional[str] = None) -> List[WiFiNetwork]:
        """
        Gracefully scans Wi-Fi on Linux using nmcli dev wifi list if available.
        """
        networks: List[WiFiNetwork] = []
        try:
            cmd = ["nmcli", "-t", "-f", "SSID,BSSID,CHAN,SIGNAL,SECURITY,BARS", "dev", "wifi", "list"]
            if interface:
                cmd.extend(["ifname", interface])

            res = subprocess.run(cmd, capture_output=True, text=True, timeout=self.timeout, check=False)
            if res.returncode == 0 and res.stdout:
                for line in res.stdout.splitlines():
                    # Format: SSID:BSSID:CHAN:SIGNAL:SECURITY:BARS (Note BSSID has colons)
                    parts = line.strip().split(":")
                    if len(parts) >= 8:
                        # Reconstruct BSSID from parts[1:7]
                        ssid = parts[0].strip() or "<Hidden SSID>"
                        is_hidden = ssid == "<Hidden SSID>"
                        bssid = ":".join(parts[1:7]).strip()
                        chan_str = parts[7].strip()
                        sig_str = parts[8].strip() if len(parts) > 8 else "0"
                        sec_raw = parts[9].strip() if len(parts) > 9 else "Unknown"

                        channel_val = int(chan_str) if chan_str.isdigit() else None
                        signal_val = int(sig_str) if sig_str.isdigit() else 0
                        freq_ghz, band_name = self.channel_to_frequency(channel_val)
                        sec_info = self.classify_security(sec_raw, sec_raw)

                        networks.append(WiFiNetwork(
                            ssid=ssid,
                            bssid=bssid,
                            signal_percent=signal_val,
                            channel=channel_val,
                            frequency_ghz=freq_ghz,
                            band=band_name,
                            radio_type="802.11",
                            security=sec_info,
                            is_hidden=is_hidden,
                            interface=interface or "wlan0"
                        ))
                return networks
        except Exception as err:
            self.logger.warning(f"Linux Wi-Fi scan error: {err}")

        return networks
