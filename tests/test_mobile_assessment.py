import pytest
import os
import json
import csv
from unittest.mock import MagicMock, patch

from modules.mobile_assessment.models import (
    MobileDevice,
    MobileApp,
    MobilePermission,
    MobileSecurityInfo
)
from modules.mobile_assessment.adb_client import ADBClient
from modules.mobile_assessment.device_detector import DeviceDetector
from modules.mobile_assessment.permission_analyzer import PermissionAnalyzer
from modules.mobile_assessment.app_inventory import AppInventoryScanner
from modules.mobile_assessment.security_analyzer import MobileSecurityAnalyzer
from modules.mobile_assessment.report import MobileReport
from modules.mobile_assessment.mobile_assessment import MobileAssessment
from core.adapters.mobile_adapter import MobileAdapter
from core.assessment_manager import AssessmentManager
from core.finding import Finding
from core.evidence import Evidence


# -------------------------------------------------------------
# Sample Mock Outputs
# -------------------------------------------------------------

SAMPLE_ADB_DEVICES_OUTPUT = """
List of devices attached
emulator-5554          device product:sdk_gphone64_arm64 model:sdk_gphone64_arm64 device:emulator64_arm64 transport_id:1
RF8M30ABCDE            unauthorized transport_id:2
192.168.1.50:5555      offline transport_id:3
"""

SAMPLE_GETPROP_OUTPUT = """
[ro.build.version.release]: [14]
[ro.build.version.sdk]: [34]
[ro.build.version.security_patch]: [2024-05-01]
[ro.product.manufacturer]: [Google]
[ro.product.model]: [Pixel 8 Pro]
[ro.product.name]: [husky]
[ro.product.brand]: [google]
[ro.product.cpu.abi]: [arm64-v8a]
[ro.build.display.id]: [AP1A.240505.004]
[ro.build.fingerprint]: [google/husky/husky:14/AP1A.240505.004/11756543:user/release-keys]
[ro.boot.verifiedbootstate]: [green]
[ro.crypto.state]: [encrypted]
[vold.decrypt]: [0]
"""

SAMPLE_PM_LIST_3RD = """
package:com.example.bankapp
package:com.suspicious.tracker
package:com.simple.flashlight
"""

SAMPLE_PM_LIST_SYS = """
package:com.android.settings
package:com.android.systemui
package:com.google.android.gms
"""

SAMPLE_DUMPSYS_PACKAGE_TRACKER = """
Activity Resolver Table:
  Non-Data Actions:
    android.intent.action.MAIN:
      4821a8c com.suspicious.tracker/.MainActivity filter 78d91f5
Packages:
  Package [com.suspicious.tracker] (b34190):
    userId=10182
    pkg=Package{8e96bf1 com.suspicious.tracker}
    codePath=/data/app/~~aBc123==/com.suspicious.tracker-xYz==
    resourcePath=/data/app/~~aBc123==/com.suspicious.tracker-xYz==
    versionCode=102 minSdk=26 targetSdk=33
    versionName=1.2.0
    installerPackageName=com.android.vending
    requested permissions:
      android.permission.CAMERA
      android.permission.RECORD_AUDIO
      android.permission.ACCESS_FINE_LOCATION
      android.permission.ACCESS_BACKGROUND_LOCATION
      android.permission.READ_SMS
      android.permission.SYSTEM_ALERT_WINDOW
      android.permission.READ_CONTACTS
      android.permission.INTERNET
    install permissions:
      android.permission.INTERNET: granted=true
    runtime permissions:
      android.permission.CAMERA: granted=true
"""


# -------------------------------------------------------------
# 1. Models Serialization & Deserialization Tests
# -------------------------------------------------------------

def test_mobile_permission_serialization():
    perm = MobilePermission(
        name="android.permission.CAMERA",
        category="Hardware / Privacy",
        is_dangerous=True,
        description="Camera stream capture.",
        protection_level="dangerous"
    )
    d = perm.to_dict()
    assert d["name"] == "android.permission.CAMERA"
    assert d["is_dangerous"] is True

    reconstructed = MobilePermission.from_dict(d)
    assert reconstructed.name == perm.name
    assert reconstructed.is_dangerous is True
    assert reconstructed.protection_level == "dangerous"


def test_mobile_app_serialization():
    app = MobileApp(
        package_name="com.test.app",
        version_name="2.1.0",
        version_code=42,
        is_system_app=False,
        target_sdk=34,
        min_sdk=26,
        declared_permissions=["android.permission.INTERNET", "android.permission.CAMERA"],
        dangerous_permissions=["android.permission.CAMERA"],
        installer="com.android.vending",
        enabled=True
    )
    d = app.to_dict()
    assert d["package_name"] == "com.test.app"
    assert d["target_sdk"] == 34
    assert len(d["dangerous_permissions"]) == 1

    reconstructed = MobileApp.from_dict(d)
    assert reconstructed.package_name == app.package_name
    assert reconstructed.version_code == 42
    assert reconstructed.is_system_app is False


def test_mobile_security_info_serialization():
    sec = MobileSecurityInfo(
        security_patch_level="2024-05-01",
        is_patch_outdated=False,
        patch_age_months=2,
        usb_debugging_enabled=True,
        storage_encryption="encrypted (file)",
        is_encrypted=True,
        verified_boot_state="green",
        selinux_mode="Enforcing",
        is_selinux_enforcing=True,
        adb_authorization_state="device"
    )
    d = sec.to_dict()
    assert d["security_patch_level"] == "2024-05-01"
    assert d["is_encrypted"] is True

    reconstructed = MobileSecurityInfo.from_dict(d)
    assert reconstructed.security_patch_level == "2024-05-01"
    assert reconstructed.verified_boot_state == "green"
    assert reconstructed.is_selinux_enforcing is True


def test_mobile_device_serialization():
    sec = MobileSecurityInfo(security_patch_level="2024-05-01")
    dev = MobileDevice(
        device_id="emulator-5554",
        manufacturer="Google",
        model="Pixel 8",
        android_version="14",
        sdk_version=34,
        state="device",
        security=sec,
        total_apps=120,
        third_party_apps_count=15
    )
    d = dev.to_dict()
    assert d["device_id"] == "emulator-5554"
    assert d["total_apps"] == 120

    reconstructed = MobileDevice.from_dict(d)
    assert reconstructed.device_id == dev.device_id
    assert reconstructed.manufacturer == "Google"
    assert reconstructed.security.security_patch_level == "2024-05-01"


# -------------------------------------------------------------
# 2. ADB Client Unit Tests
# -------------------------------------------------------------

@patch("subprocess.run")
def test_adb_client_is_available_true(mock_run):
    mock_run.return_value = MagicMock(returncode=0, stdout="Android Debug Bridge version 1.0.41\nVersion 34.0.5")
    client = ADBClient()
    assert client.is_available() is True


@patch("subprocess.run")
def test_adb_client_is_available_false(mock_run):
    mock_run.side_effect = FileNotFoundError()
    client = ADBClient()
    assert client.is_available() is False


def test_adb_client_parse_devices_output():
    devices = ADBClient.parse_devices_output(SAMPLE_ADB_DEVICES_OUTPUT)
    assert len(devices) == 3

    assert devices[0]["serial"] == "emulator-5554"
    assert devices[0]["state"] == "device"
    assert devices[0]["model"] == "sdk_gphone64_arm64"

    assert devices[1]["serial"] == "RF8M30ABCDE"
    assert devices[1]["state"] == "unauthorized"

    assert devices[2]["serial"] == "192.168.1.50:5555"
    assert devices[2]["state"] == "offline"


def test_adb_client_parse_getprop_output():
    props = ADBClient.parse_getprop_output(SAMPLE_GETPROP_OUTPUT)
    assert props["ro.build.version.release"] == "14"
    assert props["ro.product.model"] == "Pixel 8 Pro"
    assert props["ro.crypto.state"] == "encrypted"
    assert props["ro.boot.verifiedbootstate"] == "green"


def test_adb_client_command_whitelist_rejection():
    client = ADBClient()
    # Attempting unpermitted command (e.g. rm, reboot, cat /data)
    res = client.execute_safe_shell(["rm", "-rf", "/sdcard"])
    assert res["success"] is False
    assert "Security Policy Violation" in res["stderr"]


@patch("subprocess.run")
def test_adb_client_safe_command_execution(mock_run):
    mock_run.return_value = MagicMock(returncode=0, stdout="Enforcing\n", stderr="")
    client = ADBClient()
    res = client.execute_safe_shell(["getenforce"], device_id="emulator-5554")
    assert res["success"] is True
    assert res["stdout"].strip() == "Enforcing"


# -------------------------------------------------------------
# 3. Device Discovery & Property Inspection Tests
# -------------------------------------------------------------

@patch.object(ADBClient, "list_devices")
@patch.object(ADBClient, "get_all_properties")
@patch.object(ADBClient, "execute_safe_shell")
def test_device_detector_single_authorized_device(mock_shell, mock_props, mock_list):
    mock_list.return_value = [{"serial": "emulator-5554", "state": "device", "model": "sdk_gphone64_arm64"}]
    mock_props.return_value = ADBClient.parse_getprop_output(SAMPLE_GETPROP_OUTPUT)
    mock_shell.return_value = {"success": True, "stdout": "Enforcing\n", "stderr": "", "returncode": 0}

    detector = DeviceDetector()
    devices = detector.detect_devices()

    assert len(devices) == 1
    dev = devices[0]
    assert dev.device_id == "emulator-5554"
    assert dev.state == "device"
    assert dev.manufacturer == "Google"
    assert dev.model == "Pixel 8 Pro"
    assert dev.android_version == "14"
    assert dev.sdk_version == 34
    assert dev.security.verified_boot_state == "green"
    assert dev.security.selinux_mode == "Enforcing"
    assert dev.security.is_encrypted is True


@patch.object(ADBClient, "list_devices")
def test_device_detector_unauthorized_and_offline(mock_list):
    mock_list.return_value = [
        {"serial": "RF8M30ABCDE", "state": "unauthorized", "model": "Unknown"},
        {"serial": "192.168.1.50:5555", "state": "offline", "model": "Unknown"}
    ]

    detector = DeviceDetector()
    devices = detector.detect_devices()

    assert len(devices) == 2
    assert devices[0].device_id == "RF8M30ABCDE"
    assert devices[0].state == "unauthorized"
    assert devices[1].device_id == "192.168.1.50:5555"
    assert devices[1].state == "offline"


# -------------------------------------------------------------
# 4. Permission Analyzer Tests
# -------------------------------------------------------------

def test_permission_analyzer_classification():
    analyzer = PermissionAnalyzer()

    p1 = analyzer.classify_permission("android.permission.CAMERA")
    assert p1.is_dangerous is True
    assert "Hardware" in p1.category

    p2 = analyzer.classify_permission("android.permission.INTERNET")
    assert p2.is_dangerous is False
    assert p2.protection_level == "normal"


def test_permission_analyzer_sensitive_combinations():
    analyzer = PermissionAnalyzer()

    # 1. SMS + UI Overlay combination
    perms_sms_overlay = ["android.permission.READ_SMS", "android.permission.SYSTEM_ALERT_WINDOW"]
    _, _, combos1 = analyzer.analyze_app_permissions(perms_sms_overlay)
    assert any(c["type"] == "SMS_OVERLAY_CAPABILITY" for c in combos1)

    # 2. Background Location Access
    perms_bg_loc = ["android.permission.ACCESS_FINE_LOCATION", "android.permission.ACCESS_BACKGROUND_LOCATION"]
    _, _, combos2 = analyzer.analyze_app_permissions(perms_bg_loc)
    assert any(c["type"] == "BACKGROUND_LOCATION_CAPABILITY" for c in combos2)

    # 3. Accessibility Service + Window Overlay
    perms_acc = ["android.permission.BIND_ACCESSIBILITY_SERVICE", "android.permission.SYSTEM_ALERT_WINDOW"]
    _, _, combos3 = analyzer.analyze_app_permissions(perms_acc)
    assert any(c["type"] == "ACCESSIBILITY_OVERLAY_CAPABILITY" for c in combos3)

    # 4. Package Installation Capability
    perms_pkg = ["android.permission.REQUEST_INSTALL_PACKAGES"]
    _, _, combos4 = analyzer.analyze_app_permissions(perms_pkg)
    assert any(c["type"] == "PACKAGE_INSTALL_CAPABILITY" for c in combos4)


# -------------------------------------------------------------
# 5. App Inventory Scanner Tests
# -------------------------------------------------------------

def test_app_inventory_parse_dumpsys_package():
    app = AppInventoryScanner.parse_dumpsys_package(
        SAMPLE_DUMPSYS_PACKAGE_TRACKER,
        package_name="com.suspicious.tracker",
        is_system=False
    )

    assert app.package_name == "com.suspicious.tracker"
    assert app.version_name == "1.2.0"
    assert app.version_code == 102
    assert app.target_sdk == 33
    assert app.min_sdk == 26
    assert app.installer == "com.android.vending"
    assert "android.permission.CAMERA" in app.dangerous_permissions
    assert "android.permission.SYSTEM_ALERT_WINDOW" in app.dangerous_permissions
    assert len(app.dangerous_permissions) >= 5


@patch.object(ADBClient, "execute_safe_shell")
def test_app_inventory_get_installed_packages(mock_shell):
    def fake_shell(cmd_args, device_id=None):
        if "-3" in cmd_args:
            return {"success": True, "stdout": SAMPLE_PM_LIST_3RD, "stderr": "", "returncode": 0}
        if "-s" in cmd_args:
            return {"success": True, "stdout": SAMPLE_PM_LIST_SYS, "stderr": "", "returncode": 0}
        return {"success": False, "stdout": "", "stderr": "", "returncode": -1}

    mock_shell.side_effect = fake_shell
    scanner = AppInventoryScanner()
    pkgs = scanner.get_installed_packages()

    assert "com.example.bankapp" in pkgs["third_party"]
    assert "com.suspicious.tracker" in pkgs["third_party"]
    assert "com.android.settings" in pkgs["system"]


# -------------------------------------------------------------
# 6. Security Posture Analyzer & Finding Generation Tests
# -------------------------------------------------------------

def test_security_analyzer_unauthorized_device():
    sec = MobileSecurityInfo(adb_authorization_state="unauthorized")
    dev = MobileDevice(device_id="UNAUTH123", state="unauthorized", security=sec)

    analyzer = MobileSecurityAnalyzer()
    findings, evidence = analyzer.analyze(dev, [])

    assert len(findings) == 1
    assert "Unauthorized" in findings[0].title
    assert findings[0].severity == "Low"
    assert len(evidence) >= 1


def test_security_analyzer_vulnerable_device_posture():
    sec = MobileSecurityInfo(
        security_patch_level="2020-01-01",
        is_patch_outdated=True,
        patch_age_months=48,
        usb_debugging_enabled=True,
        storage_encryption="unencrypted",
        is_encrypted=False,
        verified_boot_state="orange",
        selinux_mode="Permissive",
        is_selinux_enforcing=False,
        adb_authorization_state="device"
    )
    dev = MobileDevice(device_id="VULN_DEV", state="device", security=sec)

    # Sideloaded app declaring 13 dangerous permissions and accessibility overlay combo
    app = MobileApp(
        package_name="com.suspicious.sideload",
        installer="unknown_source",
        declared_permissions=[
            "android.permission.CAMERA",
            "android.permission.RECORD_AUDIO",
            "android.permission.ACCESS_FINE_LOCATION",
            "android.permission.ACCESS_BACKGROUND_LOCATION",
            "android.permission.READ_SMS",
            "android.permission.SEND_SMS",
            "android.permission.RECEIVE_SMS",
            "android.permission.READ_CONTACTS",
            "android.permission.WRITE_CONTACTS",
            "android.permission.READ_CALENDAR",
            "android.permission.READ_CALL_LOG",
            "android.permission.READ_EXTERNAL_STORAGE",
            "android.permission.WRITE_EXTERNAL_STORAGE",
            "android.permission.BIND_ACCESSIBILITY_SERVICE",
            "android.permission.SYSTEM_ALERT_WINDOW"
        ],
        dangerous_permissions=[
            "android.permission.CAMERA",
            "android.permission.RECORD_AUDIO",
            "android.permission.ACCESS_FINE_LOCATION",
            "android.permission.ACCESS_BACKGROUND_LOCATION",
            "android.permission.READ_SMS",
            "android.permission.SEND_SMS",
            "android.permission.RECEIVE_SMS",
            "android.permission.READ_CONTACTS",
            "android.permission.WRITE_CONTACTS",
            "android.permission.READ_CALENDAR",
            "android.permission.READ_CALL_LOG",
            "android.permission.READ_EXTERNAL_STORAGE",
            "android.permission.WRITE_EXTERNAL_STORAGE"
        ],
        is_system_app=False
    )

    analyzer = MobileSecurityAnalyzer()
    findings, evidence = analyzer.analyze(dev, [app])

    titles = [f.title for f in findings]

    assert any("Outdated Android Security Patch" in t for t in titles)
    assert any("USB Debugging" in t for t in titles)
    assert any("Device Storage Encryption Inactive" in t for t in titles)
    assert any("Unlocked Bootloader" in t for t in titles)
    assert any("SELinux" in t for t in titles)
    assert any("Broad Declared Runtime Permissions" in t for t in titles)
    assert any("Accessibility Service and Overlay" in t for t in titles)

    assert len(evidence) >= 1
    selinux_finding = next(f for f in findings if "SELinux" in f.title)
    assert selinux_finding.severity == "Critical"
    assert selinux_finding.risk_score >= 9.0


# -------------------------------------------------------------
# 7. Regression Tests: False Positive Elimination & Specific Checks
# -------------------------------------------------------------

def test_regression_legitimate_camera_location_audio_apps():
    """
    Regression test: Verifies that standard store-installed video calling/camera apps
    (e.g., Webex, Meet, Zoom) requesting Camera + Audio + Location are NOT flagged
    as 'Surveillance Bundle' or given false Medium-severity vulnerability findings.
    """
    sec = MobileSecurityInfo(security_patch_level="2024-05-01", is_encrypted=True, verified_boot_state="green")
    dev = MobileDevice(device_id="DEV_OK", state="device", security=sec)

    meet_app = MobileApp(
        package_name="com.google.android.apps.tachyon",
        installer="com.android.vending",
        declared_permissions=[
            "android.permission.CAMERA",
            "android.permission.RECORD_AUDIO",
            "android.permission.ACCESS_FINE_LOCATION",
            "android.permission.READ_CONTACTS"
        ],
        dangerous_permissions=[
            "android.permission.CAMERA",
            "android.permission.RECORD_AUDIO",
            "android.permission.ACCESS_FINE_LOCATION",
            "android.permission.READ_CONTACTS"
        ],
        is_system_app=False
    )

    analyzer = MobileSecurityAnalyzer()
    findings, _ = analyzer.analyze(dev, [meet_app])

    # Should NOT have any surveillance findings or excessive permission findings for standard Meet app
    for f in findings:
        assert "Surveillance" not in f.title
        assert "Surveillance" not in f.description
        assert "Excessive" not in f.title
        assert f.severity != "High"
        assert f.severity != "Critical"


def test_regression_legitimate_file_manager_package_install():
    """
    Regression test: Verifies that standard file managers or browsers declaring
    REQUEST_INSTALL_PACKAGES are classified as Informational capability observations
    and NOT labeled as 'Package Droppers' or Medium vulnerabilities.
    """
    sec = MobileSecurityInfo(security_patch_level="2024-05-01", is_encrypted=True, verified_boot_state="green")
    dev = MobileDevice(device_id="DEV_OK", state="device", security=sec)

    files_app = MobileApp(
        package_name="com.google.android.apps.nbu.files",
        installer="com.android.vending",
        declared_permissions=[
            "android.permission.REQUEST_INSTALL_PACKAGES",
            "android.permission.READ_EXTERNAL_STORAGE",
            "android.permission.WRITE_EXTERNAL_STORAGE"
        ],
        dangerous_permissions=[
            "android.permission.READ_EXTERNAL_STORAGE",
            "android.permission.WRITE_EXTERNAL_STORAGE"
        ],
        is_system_app=False
    )

    analyzer = MobileSecurityAnalyzer()
    findings, _ = analyzer.analyze(dev, [files_app])

    pkg_finding = next((f for f in findings if "Package Installation" in f.title), None)
    assert pkg_finding is not None
    assert pkg_finding.severity == "Info"
    assert "Dropper" not in pkg_finding.title
    assert "Dropper" not in pkg_finding.description


def test_regression_genuinely_excessive_permission_combinations():
    """
    Regression test: Confirms that genuine high-privilege combinations (Accessibility + Overlay)
    are accurately identified and assigned proportional Medium severity.
    """
    sec = MobileSecurityInfo(security_patch_level="2024-05-01", is_encrypted=True, verified_boot_state="green")
    dev = MobileDevice(device_id="DEV_OK", state="device", security=sec)

    suspicious_app = MobileApp(
        package_name="com.advisory.overlaytool",
        installer="unknown_source",
        declared_permissions=[
            "android.permission.BIND_ACCESSIBILITY_SERVICE",
            "android.permission.SYSTEM_ALERT_WINDOW"
        ],
        dangerous_permissions=[],
        is_system_app=False
    )

    analyzer = MobileSecurityAnalyzer()
    findings, _ = analyzer.analyze(dev, [suspicious_app])

    acc_finding = next((f for f in findings if "Accessibility Service and Overlay" in f.title), None)
    assert acc_finding is not None
    assert acc_finding.severity == "Medium"


def test_regression_usb_debugging_finding():
    """
    Regression test: Verifies that USB debugging finding explains RSA authorization
    and is rated as Low severity.
    """
    sec = MobileSecurityInfo(security_patch_level="2024-05-01", usb_debugging_enabled=True, is_encrypted=True, verified_boot_state="green")
    dev = MobileDevice(device_id="DEV_DEBUG", state="device", security=sec)

    analyzer = MobileSecurityAnalyzer()
    findings, _ = analyzer.analyze(dev, [])

    adb_finding = next(f for f in findings if "USB Debugging" in f.title)
    assert adb_finding.severity == "Low"
    assert "RSA" in adb_finding.description or "RSA" in adb_finding.evidence


# -------------------------------------------------------------
# 8. Mobile Report Generation Tests
# -------------------------------------------------------------

def test_mobile_report_generation(tmp_path):
    report_gen = MobileReport(output_dir=str(tmp_path))

    sec = MobileSecurityInfo(security_patch_level="2024-05-01", is_encrypted=True, verified_boot_state="green")
    dev = MobileDevice(device_id="TEST_DEV", model="Pixel 8", security=sec)
    app = MobileApp(package_name="com.test.app", dangerous_permissions=["android.permission.CAMERA"])
    finding = Finding(title="Active USB Debugging Configuration", severity="Low", risk_score=2.5, description="Test finding", evidence="adbd active")
    evidence = Evidence(evidence_type="mobile_device_profile", description="Device profile")
    summary = {
        "overall_risk_level": "LOW RISK",
        "max_risk_score": 2.5,
        "total_findings": 1,
        "severity_distribution": {"low": 1}
    }

    json_file = report_gen.generate_json("Test Android Target", [dev], [app], [finding], [evidence], summary)
    csv_file = report_gen.generate_csv("Test Android Target", [dev], [app], [finding])
    html_file = report_gen.generate_html("Test Android Target", [dev], [app], [finding], [evidence], summary)

    assert os.path.exists(json_file)
    assert os.path.exists(csv_file)
    assert os.path.exists(html_file)

    with open(json_file, "r", encoding="utf-8") as f:
        data = json.load(f)
        assert data["metadata"]["report_title"] == "Android Mobile Security Assessment Report"
        assert len(data["security_findings"]) == 1

    with open(html_file, "r", encoding="utf-8") as f:
        content = f.read()
        assert "Android Mobile Security Assessment Report" in content
        assert "Active USB Debugging Configuration" in content


# -------------------------------------------------------------
# 9. Mobile Assessment Controller Orchestration Tests
# -------------------------------------------------------------

@patch.object(ADBClient, "is_available")
def test_mobile_assessment_adb_unavailable(mock_avail):
    mock_avail.return_value = False
    controller = MobileAssessment()
    res = controller.run_assessment()
    assert res["status"] == "adb_unavailable"
    assert "not installed" in res["error"]


@patch.object(ADBClient, "is_available")
@patch.object(DeviceDetector, "detect_devices")
def test_mobile_assessment_no_devices(mock_detect, mock_avail):
    mock_avail.return_value = True
    mock_detect.return_value = []
    controller = MobileAssessment()
    res = controller.run_assessment()
    assert res["status"] == "no_devices"
    assert "No Android devices" in res["error"]


@patch.object(ADBClient, "is_available")
@patch.object(DeviceDetector, "detect_devices")
@patch.object(AppInventoryScanner, "scan_inventory")
def test_mobile_assessment_end_to_end_success(mock_scan, mock_detect, mock_avail, tmp_path):
    mock_avail.return_value = True
    sec = MobileSecurityInfo(security_patch_level="2024-05-01", is_encrypted=True, verified_boot_state="green")
    dev = MobileDevice(device_id="EMU123", manufacturer="Google", model="Pixel", state="device", security=sec)
    mock_detect.return_value = [dev]
    mock_scan.return_value = [MobileApp(package_name="com.test.sample", is_system_app=False)]

    controller = MobileAssessment()
    controller.report.output_dir = str(tmp_path)

    res = controller.run_assessment()
    assert res["status"] == "success"
    assert res["device"]["device_id"] == "EMU123"
    assert len(res["applications"]) == 1
    assert "json" in res["reports"]
    assert "csv" in res["reports"]
    assert "html" in res["reports"]


# -------------------------------------------------------------
# 10. Adapter & AssessmentManager Integration Tests
# -------------------------------------------------------------

@patch.object(MobileAssessment, "run_assessment")
def test_mobile_adapter_execution(mock_run, tmp_path):
    db_file = str(tmp_path / "test_mobile.db")
    adapter = MobileAdapter(db_file=db_file)

    mock_run.return_value = {
        "status": "success",
        "target": "Local Android Device",
        "devices": [],
        "applications": [],
        "findings": [
            Finding(title="Active USB Debugging Configuration", severity="Low", risk_score=2.5).to_dict()
        ],
        "evidence": [
            Evidence(evidence_type="mobile_device_profile", description="Pixel 8").to_dict()
        ],
        "summary": {"total_findings": 1},
        "reports": {}
    }

    assert adapter.name() == "mobile_assessment"
    res = adapter.execute()
    assert res["status"] == "success"
    assert len(res["findings"]) == 1


@patch.object(MobileAssessment, "run_assessment")
def test_assessment_manager_mobile_integration(mock_run, tmp_path):
    db_file = str(tmp_path / "test_mgr_mob.db")
    manager = AssessmentManager(db_file=db_file)

    assert "mobile_assessment" in manager.list_adapters()

    mock_run.return_value = {
        "status": "success",
        "target": "Local Android Device",
        "devices": [],
        "applications": [],
        "findings": [],
        "evidence": [],
        "summary": {"total_findings": 0},
        "reports": {}
    }

    res = manager.run_mobile_assessment()
    assert res["status"] == "success"


# -------------------------------------------------------------
# 11. Regression Test: Standalone Imports
# -------------------------------------------------------------

def test_independent_mobile_module_imports():
    """
    Regression test: ensures models and adb_client can be imported independently
    without circular import side-effects.
    """
    import importlib

    models_mod = importlib.import_module("modules.mobile_assessment.models")
    assert hasattr(models_mod, "MobileDevice")
    assert hasattr(models_mod, "MobileApp")
    assert hasattr(models_mod, "MobilePermission")
    assert hasattr(models_mod, "MobileSecurityInfo")

    adb_mod = importlib.import_module("modules.mobile_assessment.adb_client")
    assert hasattr(adb_mod, "ADBClient")
