from typing import Dict, Any, Optional, List
from core.risk_summary import RiskSummaryCalculator
from modules.network_recon.logger import Logger
from .wifi_interface import WiFiInterfaceDetector
from .wifi_scanner import WiFiScanner
from .wifi_security_analyzer import WiFiSecurityAnalyzer
from .report import WiFiReport
from .models import WiFiInterface, WiFiNetwork


class WiFiAssessment:
    """
    Main controller and orchestrator for the Passive Wi-Fi Security Assessment module.
    Coordinates wireless interface detection, nearby network scanning, security weakness
    classification, risk scoring, evidence capture, and multi-format report generation.
    """

    def __init__(self, timeout: int = 15):
        self.detector = WiFiInterfaceDetector(timeout=timeout)
        self.scanner = WiFiScanner(timeout=timeout)
        self.analyzer = WiFiSecurityAnalyzer()
        self.report = WiFiReport()
        self.logger = Logger()


    def run_assessment(
        self,
        interface: Optional[str] = None,
        target: str = "Local Wireless Environment"
    ) -> Dict[str, Any]:
        """
        Executes complete passive wireless assessment lifecycle.
        """
        self.logger.info(f"Starting Wi-Fi Security Assessment on target scope: {target}")

        try:
            # 1. Detect Interfaces
            interfaces = self.detector.get_interfaces()
            self.logger.info(f"Discovered {len(interfaces)} wireless interface(s).")

            # 2. Discover Visible Nearby Networks
            networks = self.scanner.scan(interface=interface)
            self.logger.info(f"Discovered {len(networks)} visible wireless network(s)/BSSID(s).")

            # 3. Analyze Security Weaknesses & Generate Findings/Evidence
            findings, evidence = self.analyzer.analyze(networks, interfaces, target=target)
            self.logger.info(f"Identified {len(findings)} finding(s) and {len(evidence)} evidence observation(s).")

            # 4. Compute Unified Risk Summary
            finding_dicts = [f.to_dict() for f in findings]
            risk_summary = RiskSummaryCalculator.calculate(finding_dicts)

            summary = {
                "total_interfaces": len(interfaces),
                "total_networks": len(networks),
                "total_findings": len(findings),
                "total_evidence_items": len(evidence),
                "overall_risk_level": risk_summary.get("overall_risk_level", "CLEAN / INFORMATIONAL"),
                "max_risk_score": risk_summary.get("max_risk_score", 0.0),
                "average_risk_score": risk_summary.get("average_risk_score", 0.0),
                "severity_distribution": risk_summary.get("severity_distribution", {})
            }

            # 5. Generate Reports
            iface_dicts = [i.to_dict() for i in interfaces]
            net_dicts = [n.to_dict() for n in networks]
            evid_dicts = [e.to_dict() for e in evidence]

            json_rep = self.report.generate_json(target, interfaces, networks, findings, evidence, summary)
            csv_rep = self.report.generate_csv(target, networks, findings)
            html_rep = self.report.generate_html(target, interfaces, networks, findings, evidence, summary)

            reports_dict = {
                "json": json_rep,
                "csv": csv_rep,
                "html": html_rep
            }

            result_payload = {
                "status": "success",
                "target": target,
                "interfaces": iface_dicts,
                "networks": net_dicts,
                "findings": finding_dicts,
                "evidence": evid_dicts,
                "summary": summary,
                "risk_summary": risk_summary,
                "reports": reports_dict
            }

            return result_payload

        except Exception as err:
            self.logger.error(f"Error during Wi-Fi security assessment: {err}")
            return {
                "status": "error",
                "target": target,
                "error": str(err),
                "interfaces": [],
                "networks": [],
                "findings": [],
                "evidence": [],
                "summary": {
                    "total_interfaces": 0,
                    "total_networks": 0,
                    "total_findings": 0,
                    "overall_risk_level": "UNKNOWN",
                    "max_risk_score": 0.0
                },
                "reports": {}
            }

    def print_results(self, result: Dict[str, Any]):
        """
        Renders structured console output for the Wi-Fi assessment.
        """
        print("\n" + "=" * 70)
        print("PASSIVE WI-FI SECURITY ASSESSMENT RESULTS")
        print("=" * 70)

        status = result.get("status", "unknown")
        if status != "success":
            print(f"[-] Assessment failed or returned error: {result.get('error', 'Unknown Error')}")
            print("=" * 70)
            return

        summary = result.get("summary", {})
        interfaces = result.get("interfaces", [])
        networks = result.get("networks", [])
        findings = result.get("findings", [])
        reports = result.get("reports", {})

        print(f"Overall Risk Level : {summary.get('overall_risk_level', 'N/A')}")
        print(f"Max Risk Score     : {summary.get('max_risk_score', 0.0)} / 10.0")
        print(f"Interfaces Active  : {len(interfaces)}")
        print(f"Visible Networks   : {len(networks)}")
        print(f"Security Findings  : {len(findings)}")
        print("=" * 70)

        # Print Interfaces
        print("\n[+] Wireless Interfaces:")
        if interfaces:
            for iface in interfaces:
                state_str = iface.get("state", "disconnected").upper()
                conn_info = f" (Connected to '{iface.get('ssid')}' | BSSID: {iface.get('bssid')})" if iface.get("ssid") else ""
                print(f"  - {iface.get('name')}: [{state_str}]{conn_info} | MAC: {iface.get('physical_address')}")
        else:
            print("  [-] No wireless interfaces detected.")

        # Print Visible Networks Sample (Up to 10)
        print(f"\n[+] Discovered Wireless Networks ({len(networks)}):")
        if networks:
            for n in networks[:10]:
                sec = n.get("security", {})
                sec_type = sec.get("security_type", "Unknown")
                chan_str = f"Ch {n.get('channel')}" if n.get('channel') else "Ch N/A"
                print(f"  * {n.get('ssid'):<24} | {n.get('bssid')} | {chan_str:<6} | {n.get('signal_percent', 0):>3}% | {sec_type:<15}")
            if len(networks) > 10:
                print(f"  ... and {len(networks) - 10} more visible networks.")
        else:
            print("  [-] No wireless networks visible.")

        # Print Findings
        print(f"\n[+] Security Findings ({len(findings)}):")
        if findings:
            for f in findings:
                sev = f.get("severity", "Info")
                print(f"  [{sev.upper()}] {f.get('title')} (Risk: {f.get('risk_score')})")
                print(f"     Evidence: {f.get('evidence')[:100]}...")
        else:
            print("  [+] Clean / No wireless configuration weaknesses identified.")

        # Reports
        if reports:
            print("\n[+] Assessment Reports Generated:")
            print(f"  JSON : {reports.get('json')}")
            print(f"  CSV  : {reports.get('csv')}")
            print(f"  HTML : {reports.get('html')}")
        print("=" * 70)
