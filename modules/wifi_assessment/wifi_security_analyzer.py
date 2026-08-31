from typing import List, Dict, Any, Tuple
from collections import defaultdict
from core.finding import Finding
from core.evidence import Evidence
from modules.vulnerability_assessment.risk_score import RiskScore
from .models import WiFiNetwork, WiFiInterface, WiFiSecurityInfo


class WiFiSecurityAnalyzer:
    """
    Evaluates wireless networks and local adapter states for security weaknesses,
    obsolete cryptography, rogue AP indicators, and misconfigurations.
    Strictly defensive and non-intrusive.
    """

    def __init__(self):
        self.risk_scorer = RiskScore()

    def analyze(
        self,
        networks: List[WiFiNetwork],
        interfaces: List[WiFiInterface],
        target: str = "Local Wireless Environment"
    ) -> Tuple[List[Finding], List[Evidence]]:
        """
        Executes complete passive security analysis on detected Wi-Fi networks and local interfaces.
        Returns a tuple of (findings, evidence_items).
        """
        findings: List[Finding] = []
        evidence_items: List[Evidence] = []

        # 1. Analyze Individual Discovered Networks
        for net in networks:
            # Generate baseline technical evidence for discovered access point
            evid = Evidence(
                evidence_type="wireless_observation",
                source="wifi_scanner",
                description=f"Wireless Access Point: '{net.ssid}' ({net.bssid}) on Channel {net.channel or 'N/A'}",
                data=(
                    f"SSID: {net.ssid} | BSSID: {net.bssid} | Signal: {net.signal_percent}% | "
                    f"Channel: {net.channel} ({net.band}) | Radio: {net.radio_type} | "
                    f"Auth: {net.security.authentication} | Enc: {net.security.encryption}"
                ),
                metadata={
                    "ssid": net.ssid,
                    "bssid": net.bssid,
                    "channel": net.channel,
                    "band": net.band,
                    "signal_percent": net.signal_percent,
                    "security_type": net.security.security_type,
                    "radio_type": net.radio_type
                }
            )
            evidence_items.append(evid)

            # Check 1: Open / Unencrypted Wireless Network
            if net.security.is_open:
                score = self.risk_scorer.calculate(severity="High", is_cleartext=True, base_override=7.0)
                f = Finding(
                    target=target,
                    host=net.bssid,
                    port=0,
                    protocol="802.11",
                    module="wifi_assessment",
                    category="Insecure Wireless Configuration",
                    title=f"Unsecured Open Wi-Fi Network: '{net.ssid}' ({net.bssid})",
                    description=(
                        f"The wireless network '{net.ssid}' broadcasting on BSSID {net.bssid} "
                        f"(Channel {net.channel or 'N/A'}, {net.band}) provides no link-layer encryption or authentication (Open / None). "
                        "Unauthenticated wireless traffic can be passively intercepted, captured, or subjected to local network abuse."
                    ),
                    severity="High",
                    risk_score=score,
                    evidence=(
                        f"SSID: '{net.ssid}', BSSID: {net.bssid}, Channel: {net.channel}, "
                        f"Signal: {net.signal_percent}%, Auth: {net.security.authentication}, Encryption: {net.security.encryption}"
                    ),
                    remediation=(
                        "Migrate the wireless network to WPA2-Personal (AES/CCMP), WPA3-Personal (SAE), or 802.1X Enterprise. "
                        "If guest access without credentials is required, enable Opportunistic Wireless Encryption (OWE / Enhanced Open) "
                        "and enforce client isolation."
                    ),
                    references=[
                        "NIST SP 800-153: Guidelines for Securing Wireless Local Area Networks",
                        "Wi-Fi Alliance: WPA3 & Enhanced Open Specification"
                    ],
                    metadata={"ssid": net.ssid, "bssid": net.bssid, "security_type": "Open"}
                )
                findings.append(f)

            # Check 2: Obsolete / Broken WEP Security
            elif net.security.is_wep:
                score = self.risk_scorer.calculate(severity="Critical", base_override=9.0)
                f = Finding(
                    target=target,
                    host=net.bssid,
                    port=0,
                    protocol="802.11",
                    module="wifi_assessment",
                    category="Deprecated Insecure Cryptography",
                    title=f"Deprecated Insecure WEP Security: '{net.ssid}' ({net.bssid})",
                    description=(
                        f"The wireless network '{net.ssid}' on BSSID {net.bssid} uses Wired Equivalent Privacy (WEP). "
                        "WEP contains severe, mathematically proven RC4 key scheduling and IV collision vulnerabilities. "
                        "Encryption keys can be rapidly recovered by passive analysis of broadcast IV frames."
                    ),
                    severity="Critical",
                    risk_score=score,
                    evidence=(
                        f"SSID: '{net.ssid}', BSSID: {net.bssid}, Channel: {net.channel}, "
                        f"Authentication: {net.security.authentication}, Encryption: {net.security.encryption}"
                    ),
                    remediation=(
                        "Decommission WEP immediately. Reconfigure the access point to require WPA2-Enterprise or WPA2/WPA3-Personal with AES/CCMP. "
                        "Replace legacy client hardware that cannot support WPA2+."
                    ),
                    references=[
                        "IEEE 802.11i Amendment (WEP Deprecation)",
                        "NIST SP 800-153 Section 3.1"
                    ],
                    metadata={"ssid": net.ssid, "bssid": net.bssid, "security_type": "WEP"}
                )
                findings.append(f)

            # Check 3: Legacy WPA1 / TKIP Weakness
            elif net.security.is_wpa_legacy or "TKIP" in net.security.encryption.upper():
                score = self.risk_scorer.calculate(severity="Medium", base_override=5.5)
                f = Finding(
                    target=target,
                    host=net.bssid,
                    port=0,
                    protocol="802.11",
                    module="wifi_assessment",
                    category="Weak Cryptographic Suite",
                    title=f"Legacy WPA1 / TKIP Cipher Suite: '{net.ssid}' ({net.bssid})",
                    description=(
                        f"The wireless network '{net.ssid}' on BSSID {net.bssid} permits legacy WPA1 or Temporal Key Integrity Protocol (TKIP). "
                        "TKIP relies on RC4 and is vulnerable to keystream recovery and message integrity bypass attacks."
                    ),
                    severity="Medium",
                    risk_score=score,
                    evidence=(
                        f"SSID: '{net.ssid}', BSSID: {net.bssid}, Channel: {net.channel}, "
                        f"Authentication: {net.security.authentication}, Encryption: {net.security.encryption}"
                    ),
                    remediation=(
                        "Configure the wireless infrastructure to enforce WPA2-AES (CCMP) or WPA3 exclusively. "
                        "Disable mixed mode WPA/WPA2 with TKIP fallback."
                    ),
                    references=[
                        "Wi-Fi Alliance Discontinuation of TKIP (2012)",
                        "NIST SP 800-153 Section 3.2"
                    ],
                    metadata={"ssid": net.ssid, "bssid": net.bssid, "security_type": "WPA-Legacy"}
                )
                findings.append(f)

            # Check 4: Hidden SSID Broadcast Observation
            if net.is_hidden or net.ssid == "<Hidden SSID>":
                f = Finding(
                    target=target,
                    host=net.bssid,
                    port=0,
                    protocol="802.11",
                    module="wifi_assessment",
                    category="Information Disclosure & Obscurity",
                    title=f"Hidden / Suppressed SSID Broadcast: ({net.bssid})",
                    description=(
                        f"An access point with BSSID {net.bssid} on Channel {net.channel or 'N/A'} ({net.band}) is broadcasting beacon frames with a hidden SSID. "
                        "SSID hiding does not enhance wireless security and causes client devices to probe for the network continuously, leaking network profiles in probe requests."
                    ),
                    severity="Info",
                    risk_score=0.0,
                    evidence=f"BSSID: {net.bssid}, Channel: {net.channel}, Band: {net.band}, Signal: {net.signal_percent}%, Radio: {net.radio_type}",
                    remediation=(
                        "Do not rely on hidden SSIDs as a security boundary. Enable standard SSID broadcast and rely on robust WPA2/WPA3 authentication."
                    ),
                    references=[
                        "NIST SP 800-153 Section 2.3: Security Through Obscurity in 802.11"
                    ],
                    metadata={"bssid": net.bssid, "is_hidden": True}
                )
                findings.append(f)

        # 2. Correlate Discovered Networks: Check for Suspicious Duplicate SSID Security Mismatch
        ssid_map = defaultdict(list)
        for net in networks:
            if not net.is_hidden and net.ssid != "<Hidden SSID>":
                ssid_map[net.ssid].append(net)

        for ssid, net_list in ssid_map.items():
            if len(net_list) > 1:
                # Compare security types across all APs broadcasting this SSID
                sec_types = {n.security.security_type for n in net_list}
                enc_types = {n.security.encryption for n in net_list}

                # If one is Open or WEP and another is WPA2/WPA3, flag high anomaly
                has_open_or_wep = any(n.security.is_open or n.security.is_wep for n in net_list)
                has_secure = any(n.security.is_wpa2 or n.security.is_wpa3 for n in net_list)

                if (has_open_or_wep and has_secure) or len(sec_types) > 1:
                    score = self.risk_scorer.calculate(severity="High", base_override=7.5)
                    bssid_details = ", ".join([f"{n.bssid} ({n.security.security_type}/{n.security.encryption})" for n in net_list])
                    f = Finding(
                        target=target,
                        host="multiple",
                        port=0,
                        protocol="802.11",
                        module="wifi_assessment",
                        category="Rogue AP / Security Inconsistency",
                        title=f"Security Mismatch Across Duplicate SSIDs: '{ssid}' (Potential Rogue AP Indicator)",
                        description=(
                            f"Multiple access points broadcasting the identical SSID '{ssid}' exhibit conflicting security profiles: {bssid_details}. "
                            "This discrepancy may indicate an unauthorized rogue access point, an evil-twin deception attempt, or an inconsistent access point configuration."
                        ),
                        severity="High",
                        risk_score=score,
                        evidence=f"SSID: '{ssid}' detected across {len(net_list)} APs: {bssid_details}",
                        remediation=(
                            "Perform physical and RF auditing to verify authorized BSSID ownership. "
                            "Inspect wireless controller configuration templates to ensure uniform security profiles across all APs."
                        ),
                        references=[
                            "NIST SP 800-153 Section 4: Wireless Rogue Access Point Detection"
                        ],
                        metadata={"ssid": ssid, "affected_bssids": [n.bssid for n in net_list]}
                    )
                    findings.append(f)

        # 3. Analyze Connected Interface Security Posture
        for iface in interfaces:
            if iface.state.lower() == "connected" and iface.ssid:
                auth_upper = (iface.authentication or "").upper()
                cipher_upper = (iface.cipher or "").upper()

                if "OPEN" in auth_upper and ("NONE" in cipher_upper or not cipher_upper):
                    score = self.risk_scorer.calculate(severity="High", is_cleartext=True, base_override=8.0)
                    f = Finding(
                        target=target,
                        host=iface.name,
                        port=0,
                        protocol="802.11",
                        module="wifi_assessment",
                        category="Active Interface Insecure Connection",
                        title=f"Local Interface '{iface.name}' Actively Connected to Unencrypted Network '{iface.ssid}'",
                        description=(
                            f"The local wireless adapter '{iface.name}' ({iface.physical_address}) is currently associated with an unencrypted wireless network '{iface.ssid}'. "
                            "All local host traffic transmitted over this adapter is subject to local eavesdropping unless encrypted at higher protocol layers."
                        ),
                        severity="High",
                        risk_score=score,
                        evidence=f"Interface: {iface.name}, MAC: {iface.physical_address}, Connected SSID: {iface.ssid}, BSSID: {iface.bssid}, Auth: {iface.authentication}",
                        remediation=(
                            "Disconnect from unencrypted networks or enforce a full-tunnel VPN for all endpoint traffic."
                        ),
                        references=[
                            "NIST SP 800-153 Section 5: Wireless Client Security"
                        ],
                        metadata={"interface": iface.name, "connected_ssid": iface.ssid}
                    )
                    findings.append(f)

        return findings, evidence_items
