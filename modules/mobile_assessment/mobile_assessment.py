from typing import Dict, Any, Optional, List
from core.risk_summary import RiskSummaryCalculator
from modules.network_recon.logger import Logger
from .adb_client import ADBClient
from .device_detector import DeviceDetector
from .app_inventory import AppInventoryScanner
from .permission_analyzer import PermissionAnalyzer
from .security_analyzer import MobileSecurityAnalyzer
from .report import MobileReport
from .models import MobileDevice, MobileApp


class MobileAssessment:
    """
    Main controller and orchestrator for the Mobile Security Assessment module.
    Coordinates Android device detection, system property evaluation, package inventory,
    permission analysis, security weakness classification, risk scoring, evidence capture,
    and multi-format report generation.
    """

    def __init__(self, adb_path: str = "adb", timeout: int = 10):
        self.adb = ADBClient(adb_path=adb_path, timeout=timeout)
        self.detector = DeviceDetector(adb_client=self.adb)
        self.perm_analyzer = PermissionAnalyzer()
        self.inventory_scanner = AppInventoryScanner(adb_client=self.adb, perm_analyzer=self.perm_analyzer)
        self.analyzer = MobileSecurityAnalyzer(perm_analyzer=self.perm_analyzer)
        self.report = MobileReport()
        self.logger = Logger()

    def run_assessment(
        self,
        device_id: Optional[str] = None,
        target: str = "Local Android Device"
    ) -> Dict[str, Any]:
        """
        Executes complete defensive mobile security assessment.
        """
        self.logger.info(f"Starting Mobile Security Assessment on target: {target}")

        # 1. Verify ADB Availability
        if not self.adb.is_available():
            err_msg = "Android Debug Bridge (adb) is not installed or not accessible on system PATH."
            self.logger.warning(err_msg)
            return {
                "status": "adb_unavailable",
                "target": target,
                "error": err_msg,
                "devices": [],
                "applications": [],
                "findings": [],
                "evidence": [],
                "summary": {
                    "total_devices": 0,
                    "total_apps": 0,
                    "total_findings": 0,
                    "overall_risk_level": "UNKNOWN",
                    "max_risk_score": 0.0
                },
                "reports": {}
            }

        # 2. Discover Devices
        devices = self.detector.detect_devices()
        if not devices:
            err_msg = "No Android devices or emulators currently attached via ADB."
            self.logger.info(err_msg)
            return {
                "status": "no_devices",
                "target": target,
                "error": err_msg,
                "devices": [],
                "applications": [],
                "findings": [],
                "evidence": [],
                "summary": {
                    "total_devices": 0,
                    "total_apps": 0,
                    "total_findings": 0,
                    "overall_risk_level": "CLEAN / INFORMATIONAL",
                    "max_risk_score": 0.0
                },
                "reports": {}
            }

        # 3. Select Target Device
        selected_device: Optional[MobileDevice] = None
        if device_id:
            for d in devices:
                if d.device_id == device_id:
                    selected_device = d
                    break
            if not selected_device:
                err_msg = f"Specified device ID '{device_id}' was not found among attached devices."
                self.logger.warning(err_msg)
                return {
                    "status": "device_not_found",
                    "target": target,
                    "error": err_msg,
                    "devices": [d.to_dict() for d in devices],
                    "applications": [],
                    "findings": [],
                    "evidence": [],
                    "summary": {"total_devices": len(devices)},
                    "reports": {}
                }
        else:
            selected_device = devices[0]

        target_serial = selected_device.device_id
        target_name = f"{selected_device.manufacturer} {selected_device.model} ({target_serial})"

        # 4. Handle Unauthorized or Offline Devices
        apps: List[MobileApp] = []
        if selected_device.state != "device":
            self.logger.warning(f"Device '{target_serial}' is in state: {selected_device.state}")
            findings, evidence = self.analyzer.analyze(selected_device, apps, target_scope=target_name)
        else:
            # 5. Scan Installed Packages & Permissions (Authorized Device)
            self.logger.info(f"Scanning package inventory for device '{target_serial}'...")
            apps = self.inventory_scanner.scan_inventory(device_id=target_serial)
            selected_device.total_apps = len(apps)
            selected_device.third_party_apps_count = len([a for a in apps if not a.is_system_app])

            # 6. Analyze Security Findings
            findings, evidence = self.analyzer.analyze(selected_device, apps, target_scope=target_name)

        # 7. Compute Risk Summary
        find_dicts = [f.to_dict() for f in findings]
        risk_sum = RiskSummaryCalculator.calculate(find_dicts)

        summary = {
            "total_devices": len(devices),
            "target_device": selected_device.to_dict(),
            "total_apps": len(apps),
            "third_party_apps": len([a for a in apps if not a.is_system_app]),
            "total_findings": len(findings),
            "total_evidence_items": len(evidence),
            "overall_risk_level": risk_sum.get("overall_risk_level", "CLEAN / INFORMATIONAL"),
            "max_risk_score": risk_sum.get("max_risk_score", 0.0),
            "average_risk_score": risk_sum.get("average_risk_score", 0.0),
            "severity_distribution": risk_sum.get("severity_distribution", {})
        }

        # 8. Generate Reports
        dev_list = [selected_device]
        json_rep = self.report.generate_json(target_name, dev_list, apps, findings, evidence, summary)
        csv_rep = self.report.generate_csv(target_name, dev_list, apps, findings)
        html_rep = self.report.generate_html(target_name, dev_list, apps, findings, evidence, summary)

        reports_dict = {
            "json": json_rep,
            "csv": csv_rep,
            "html": html_rep
        }

        return {
            "status": "success",
            "target": target_name,
            "device": selected_device.to_dict(),
            "devices": [d.to_dict() for d in devices],
            "applications": [a.to_dict() for a in apps],
            "findings": find_dicts,
            "evidence": [e.to_dict() for e in evidence],
            "summary": summary,
            "risk_summary": risk_sum,
            "reports": reports_dict
        }

    def print_results(self, result: Dict[str, Any]):
        """
        Renders structured console output for the Mobile Security Assessment.
        """
        print("\n" + "=" * 70)
        print("MOBILE SECURITY ASSESSMENT RESULTS")
        print("=" * 70)

        status = result.get("status", "unknown")
        if status == "adb_unavailable":
            print(f"[-] ADB Unavailable: {result.get('error')}")
            print("    Please install the Android SDK Platform-Tools and add 'adb' to your system PATH.")
            print("=" * 70)
            return

        if status == "no_devices":
            print("[-] No Android devices detected.")
            print("    Ensure your device is connected via USB, powered on, and 'USB Debugging' is enabled.")
            print("=" * 70)
            return

        if status != "success":
            print(f"[-] Assessment returned status: {status} | Error: {result.get('error', 'N/A')}")
            print("=" * 70)
            return

        device_dict = result.get("device", {})
        sec_dict = device_dict.get("security", {})
        summary = result.get("summary", {})
        findings = result.get("findings", [])
        reports = result.get("reports", {})

        print(f"Target Device      : {device_dict.get('manufacturer')} {device_dict.get('model')} ({device_dict.get('device_id')})")
        print(f"Android Version    : {device_dict.get('android_version')} (SDK {device_dict.get('sdk_version') or 'N/A'})")
        print(f"Security Patch     : {sec_dict.get('security_patch_level')} (Outdated: {sec_dict.get('is_patch_outdated')})")
        print(f"Storage Encryption : {sec_dict.get('storage_encryption')}")
        print(f"Verified Boot      : {sec_dict.get('verified_boot_state')}")
        print(f"SELinux Mode       : {sec_dict.get('selinux_mode')}")
        print(f"Overall Risk Level : {summary.get('overall_risk_level', 'N/A')}")
        print(f"Max Risk Score     : {summary.get('max_risk_score', 0.0)} / 10.0")
        print(f"Packages Audited   : {summary.get('total_apps')} ({summary.get('third_party_apps')} 3rd-party)")
        print(f"Security Findings  : {len(findings)}")
        print("=" * 70)

        # Print Findings
        print(f"\n[+] Security Findings ({len(findings)}):")
        if findings:
            for f in findings:
                sev = f.get("severity", "Info")
                print(f"  [{sev.upper()}] {f.get('title')} (Risk: {f.get('risk_score')})")
                print(f"     Evidence: {f.get('evidence')[:110]}...")
        else:
            print("  [+] Clean / No configuration weaknesses or excessive permissions identified.")

        # Reports
        if reports:
            print("\n[+] Assessment Reports Generated:")
            print(f"  JSON : {reports.get('json')}")
            print(f"  CSV  : {reports.get('csv')}")
            print(f"  HTML : {reports.get('html')}")
        print("=" * 70)
