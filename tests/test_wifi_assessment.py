import pytest
import os
import json
import subprocess
from unittest.mock import patch, MagicMock
from modules.wifi_assessment.models import WiFiSecurityInfo, WiFiInterface, WiFiNetwork
from modules.wifi_assessment.wifi_interface import WiFiInterfaceDetector
from modules.wifi_assessment.wifi_scanner import WiFiScanner
from modules.wifi_assessment.wifi_security_analyzer import WiFiSecurityAnalyzer
from modules.wifi_assessment.report import WiFiReport
from modules.wifi_assessment.wifi_assessment import WiFiAssessment
from core.adapters.wifi_adapter import WiFiAdapter
from core.assessment_manager import AssessmentManager
from core.finding import Finding
from core.evidence import Evidence


# Sample Windows netsh command outputs for mocking
SAMPLE_NETSH_INTERFACES_OUTPUT = """
There is 1 interface on the system: 

    Name                   : Wi-Fi
    Description            : Intel(R) Wi-Fi 6 AX200 160MHz
    GUID                   : 7a8b9c0d-1e2f-3a4b-5c6d-7e8f9a0b1c2d
    Physical address       : aa:bb:cc:dd:ee:ff
    Interface type         : Primary
    State                  : connected
    SSID                   : Corporate_Secure
    BSSID                  : 00:11:22:33:44:55
    Network type           : Infrastructure
    Radio type             : 802.11ax
    Authentication         : WPA2-Personal
    Cipher                 : CCMP
    Connection mode        : Auto Connect
    Channel                : 36
    Receive rate (Mbps)    : 1201
    Transmit rate (Mbps)   : 1201
    Signal                 : 95% 
    Profile                : Corporate_Secure 
"""

SAMPLE_NETSH_INTERFACES_DISCONNECTED = """
There is 1 interface on the system: 

    Name                   : Wi-Fi 2
    Description            : Realtek 8812BU Wireless LAN 802.11ac USB NIC
    GUID                   : 12345678-abcd-ef01-2345-6789abcdef01
    Physical address       : 11:22:33:44:55:66
    Interface type         : Primary
    State                  : disconnected
    Radio type             : 802.11ac
"""

SAMPLE_NETSH_NETWORKS_OUTPUT = """
Interface name : Wi-Fi 
There are 4 networks currently visible. 

SSID 1 : Corporate_Secure
    Network type            : Infrastructure
    Authentication          : WPA2-Enterprise
    Encryption              : CCMP 
    BSSID 1                 : 00:11:22:33:44:55
         Signal             : 95% 
         Radio type         : 802.11ax
         Channel            : 36 
         Basic rates (Mbps) : 6 12 24
         Other rates (Mbps) : 9 18 36 48 54
    BSSID 2                 : 00:11:22:33:44:56
         Signal             : 75% 
         Radio type         : 802.11ax
         Channel            : 1 

SSID 2 : Guest_Open
    Network type            : Infrastructure
    Authentication          : Open
    Encryption              : None 
    BSSID 1                 : 00:11:22:33:44:aa
         Signal             : 80% 
         Radio type         : 802.11ac
         Channel            : 6 

SSID 3 : Legacy_WEP_Net
    Network type            : Infrastructure
    Authentication          : Open
    Encryption              : WEP 
    BSSID 1                 : 00:11:22:33:44:bb
         Signal             : 60% 
         Radio type         : 802.11g
         Channel            : 11

SSID 4 : 
    Network type            : Infrastructure
    Authentication          : WPA2-Personal
    Encryption              : CCMP 
    BSSID 1                 : 00:11:22:33:44:cc
         Signal             : 40% 
         Radio type         : 802.11n
         Channel            : 6
"""


# -------------------------------------------------------------
# 1. Models & Serialization Tests
# -------------------------------------------------------------

def test_wifi_security_info_serialization():
    sec = WiFiSecurityInfo(
        security_type="WPA3-Personal",
        authentication="WPA3-Personal",
        encryption="CCMP",
        is_wpa3=True
    )
    data = sec.to_dict()
    assert data["security_type"] == "WPA3-Personal"
    assert data["is_wpa3"] is True

    sec_restored = WiFiSecurityInfo.from_dict(data)
    assert sec_restored.security_type == "WPA3-Personal"
    assert sec_restored.is_wpa3 is True


def test_wifi_interface_serialization():
    iface = WiFiInterface(
        name="Wi-Fi",
        description="Intel Adapter",
        physical_address="aa:bb:cc:dd:ee:ff",
        state="connected",
        ssid="TestNet",
        channel=36,
        signal_percent=95
    )
    d = iface.to_dict()
    assert d["name"] == "Wi-Fi"
    assert d["state"] == "connected"
    assert d["channel"] == 36

    iface_restored = WiFiInterface.from_dict(d)
    assert iface_restored.name == "Wi-Fi"
    assert iface_restored.physical_address == "aa:bb:cc:dd:ee:ff"
    assert iface_restored.signal_percent == 95


def test_wifi_network_serialization():
    sec = WiFiSecurityInfo(security_type="Open", authentication="Open", encryption="None", is_open=True)
    net = WiFiNetwork(
        ssid="Public_WiFi",
        bssid="00:11:22:33:44:55",
        signal_percent=85,
        channel=6,
        frequency_ghz=2.437,
        band="2.4 GHz",
        security=sec
    )
    d = net.to_dict()
    assert d["ssid"] == "Public_WiFi"
    assert d["security"]["is_open"] is True

    net_restored = WiFiNetwork.from_dict(d)
    assert net_restored.ssid == "Public_WiFi"
    assert net_restored.security.is_open is True


# -------------------------------------------------------------
# 2. Interface Detection Tests
# -------------------------------------------------------------

def test_parse_windows_interfaces_connected():
    interfaces = WiFiInterfaceDetector.parse_windows_interfaces_output(SAMPLE_NETSH_INTERFACES_OUTPUT)
    assert len(interfaces) == 1
    iface = interfaces[0]
    assert iface.name == "Wi-Fi"
    assert iface.state == "connected"
    assert iface.ssid == "Corporate_Secure"
    assert iface.bssid == "00:11:22:33:44:55"
    assert iface.physical_address == "aa:bb:cc:dd:ee:ff"
    assert iface.channel == 36
    assert iface.signal_percent == 95
    assert iface.radio_type == "802.11ax"
    assert iface.receive_rate_mbps == 1201.0


def test_parse_windows_interfaces_disconnected():
    interfaces = WiFiInterfaceDetector.parse_windows_interfaces_output(SAMPLE_NETSH_INTERFACES_DISCONNECTED)
    assert len(interfaces) == 1
    iface = interfaces[0]
    assert iface.name == "Wi-Fi 2"
    assert iface.state == "disconnected"
    assert iface.ssid is None
    assert iface.physical_address == "11:22:33:44:55:66"


def test_parse_windows_interfaces_empty():
    assert WiFiInterfaceDetector.parse_windows_interfaces_output("") == []
    assert WiFiInterfaceDetector.parse_windows_interfaces_output("There is no wireless interface on the system.") == []


@patch("subprocess.run")
def test_get_windows_interfaces_command_mock(mock_run):
    mock_run.return_value = MagicMock(returncode=0, stdout=SAMPLE_NETSH_INTERFACES_OUTPUT, stderr="")
    detector = WiFiInterfaceDetector()
    with patch("platform.system", return_value="Windows"):
        interfaces = detector.get_interfaces()
        assert len(interfaces) == 1
        assert interfaces[0].name == "Wi-Fi"


@patch("subprocess.run", side_effect=subprocess.TimeoutExpired(cmd="netsh", timeout=5))
def test_get_windows_interfaces_timeout(mock_run):
    detector = WiFiInterfaceDetector(timeout=5)
    with patch("platform.system", return_value="Windows"):
        interfaces = detector.get_interfaces()
        assert interfaces == []


@patch("subprocess.run", side_effect=FileNotFoundError("netsh not found"))
def test_get_windows_interfaces_missing_command(mock_run):
    detector = WiFiInterfaceDetector()
    with patch("platform.system", return_value="Windows"):
        interfaces = detector.get_interfaces()
        assert interfaces == []


# -------------------------------------------------------------
# 3. Wi-Fi Scanner & Security Classification Tests
# -------------------------------------------------------------

def test_channel_to_frequency():
    freq, band = WiFiScanner.channel_to_frequency(1)
    assert band == "2.4 GHz"
    assert freq == 2.412

    freq, band = WiFiScanner.channel_to_frequency(6)
    assert band == "2.4 GHz"
    assert freq == 2.437

    freq, band = WiFiScanner.channel_to_frequency(36)
    assert band == "5 GHz"
    assert freq == 5.180

    freq, band = WiFiScanner.channel_to_frequency(None)
    assert band == "Unknown"
    assert freq is None


def test_classify_security():
    # Open
    sec_open = WiFiScanner.classify_security("Open", "None")
    assert sec_open.is_open is True
    assert sec_open.security_type == "Open"

    # WEP
    sec_wep = WiFiScanner.classify_security("Open", "WEP")
    assert sec_wep.is_wep is True
    assert sec_wep.security_type == "WEP"

    # WPA1 / TKIP
    sec_wpa = WiFiScanner.classify_security("WPA-Personal", "TKIP")
    assert sec_wpa.is_wpa_legacy is True
    assert sec_wpa.security_type == "WPA-Personal"

    # WPA2
    sec_wpa2 = WiFiScanner.classify_security("WPA2-Personal", "CCMP")
    assert sec_wpa2.is_wpa2 is True
    assert sec_wpa2.security_type == "WPA2-Personal"

    # WPA3
    sec_wpa3 = WiFiScanner.classify_security("WPA3-Personal", "CCMP")
    assert sec_wpa3.is_wpa3 is True
    assert sec_wpa3.security_type == "WPA3-Personal"

    # Enterprise
    sec_ent = WiFiScanner.classify_security("WPA2-Enterprise", "CCMP")
    assert sec_ent.is_enterprise is True
    assert sec_ent.security_type == "WPA2-Enterprise"


def test_parse_windows_scan_output():
    networks = WiFiScanner.parse_windows_scan_output(SAMPLE_NETSH_NETWORKS_OUTPUT, default_interface="Wi-Fi")
    # 4 SSIDs: SSID 1 has 2 BSSIDs, SSID 2 has 1, SSID 3 has 1, SSID 4 has 1 -> Total 5 BSSID records
    assert len(networks) == 5

    # Check SSID 1 - BSSID 1
    net1 = networks[0]
    assert net1.ssid == "Corporate_Secure"
    assert net1.bssid == "00:11:22:33:44:55"
    assert net1.channel == 36
    assert net1.band == "5 GHz"
    assert net1.signal_percent == 95
    assert net1.security.is_enterprise is True

    # Check SSID 1 - BSSID 2
    net2 = networks[1]
    assert net2.ssid == "Corporate_Secure"
    assert net2.bssid == "00:11:22:33:44:56"
    assert net2.channel == 1
    assert net2.band == "2.4 GHz"

    # Check SSID 2 - Open Network
    net3 = networks[2]
    assert net3.ssid == "Guest_Open"
    assert net3.security.is_open is True

    # Check SSID 3 - WEP Network
    net4 = networks[3]
    assert net4.ssid == "Legacy_WEP_Net"
    assert net4.security.is_wep is True

    # Check SSID 4 - Hidden SSID
    net5 = networks[4]
    assert net5.is_hidden is True
    assert net5.ssid == "<Hidden SSID>"


def test_parse_windows_scan_output_empty():
    assert WiFiScanner.parse_windows_scan_output("") == []
    assert WiFiScanner.parse_windows_scan_output("There are 0 networks currently visible.") == []


@patch("subprocess.run")
def test_scan_windows_mock(mock_run):
    mock_run.return_value = MagicMock(returncode=0, stdout=SAMPLE_NETSH_NETWORKS_OUTPUT, stderr="")
    scanner = WiFiScanner()
    with patch("platform.system", return_value="Windows"):
        networks = scanner.scan()
        assert len(networks) == 5


# -------------------------------------------------------------
# 4. Security Analyzer & Finding Generation Tests
# -------------------------------------------------------------

def test_analyzer_findings_generation():
    analyzer = WiFiSecurityAnalyzer()

    # Create test networks: Open, WEP, Legacy WPA, Hidden SSID
    net_open = WiFiNetwork(
        ssid="Cafe_Open",
        bssid="00:11:22:33:44:01",
        channel=6,
        band="2.4 GHz",
        signal_percent=80,
        security=WiFiSecurityInfo(security_type="Open", authentication="Open", encryption="None", is_open=True)
    )
    net_wep = WiFiNetwork(
        ssid="Old_AP",
        bssid="00:11:22:33:44:02",
        channel=11,
        band="2.4 GHz",
        signal_percent=60,
        security=WiFiSecurityInfo(security_type="WEP", authentication="Open", encryption="WEP", is_wep=True)
    )
    net_tkip = WiFiNetwork(
        ssid="WPA1_AP",
        bssid="00:11:22:33:44:03",
        channel=1,
        band="2.4 GHz",
        signal_percent=70,
        security=WiFiSecurityInfo(security_type="WPA-Personal", authentication="WPA-Personal", encryption="TKIP", is_wpa_legacy=True)
    )
    net_hidden = WiFiNetwork(
        ssid="<Hidden SSID>",
        bssid="00:11:22:33:44:04",
        channel=36,
        band="5 GHz",
        signal_percent=50,
        is_hidden=True,
        security=WiFiSecurityInfo(security_type="WPA2-Personal", authentication="WPA2-Personal", encryption="CCMP", is_wpa2=True)
    )

    networks = [net_open, net_wep, net_tkip, net_hidden]
    interfaces = []

    findings, evidence = analyzer.analyze(networks, interfaces)

    # Validate findings
    assert len(findings) == 4
    assert len(evidence) == 4

    severities = {f.severity for f in findings}
    assert "High" in severities  # Open Wi-Fi
    assert "Critical" in severities  # WEP
    assert "Medium" in severities  # WPA1 / TKIP
    assert "Info" in severities  # Hidden SSID

    # Check specific fields
    wep_finding = next(f for f in findings if "WEP" in f.title)
    assert wep_finding.severity == "Critical"
    assert wep_finding.risk_score >= 8.5
    assert "remediation" in wep_finding.to_dict()


def test_analyzer_duplicate_ssid_mismatch_rogue_ap():
    analyzer = WiFiSecurityAnalyzer()

    # Same SSID 'CorpNet' on two APs: one WPA2-Enterprise, another Open
    ap1 = WiFiNetwork(
        ssid="CorpNet",
        bssid="00:11:22:33:44:11",
        channel=36,
        security=WiFiSecurityInfo(security_type="WPA2-Enterprise", authentication="WPA2-Enterprise", encryption="CCMP", is_wpa2=True, is_enterprise=True)
    )
    ap2 = WiFiNetwork(
        ssid="CorpNet",
        bssid="00:11:22:33:44:22",
        channel=6,
        security=WiFiSecurityInfo(security_type="Open", authentication="Open", encryption="None", is_open=True)
    )

    findings, evidence = analyzer.analyze([ap1, ap2], [])

    # Should detect Open finding AND Duplicate SSID mismatch finding (Potential Rogue AP)
    mismatch_findings = [f for f in findings if "Mismatch" in f.title or "Rogue" in f.title]
    assert len(mismatch_findings) == 1
    mismatch = mismatch_findings[0]
    assert mismatch.severity == "High"
    assert "CorpNet" in mismatch.title


def test_analyzer_connected_interface_on_open_network():
    analyzer = WiFiSecurityAnalyzer()

    iface_open = WiFiInterface(
        name="Wi-Fi",
        physical_address="aa:bb:cc:dd:ee:ff",
        state="connected",
        ssid="Unsecured_Hotel",
        bssid="00:11:22:33:44:99",
        authentication="Open",
        cipher="None"
    )

    findings, evidence = analyzer.analyze([], [iface_open])
    conn_findings = [f for f in findings if "Actively Connected to Unencrypted Network" in f.title]
    assert len(conn_findings) == 1
    assert conn_findings[0].severity == "High"


# -------------------------------------------------------------
# 5. Report Generation Tests
# -------------------------------------------------------------

def test_wifi_report_generation(tmp_path):
    report_gen = WiFiReport(output_dir=str(tmp_path))

    sec = WiFiSecurityInfo(security_type="Open", is_open=True)
    net = WiFiNetwork(ssid="TestNet", bssid="00:11:22:33:44:55", security=sec)
    iface = WiFiInterface(name="Wi-Fi", state="connected", ssid="TestNet")
    finding = Finding(title="Test Finding", severity="High", risk_score=7.5, evidence="Test Evid", remediation="Test Rem")
    evidence = Evidence(evidence_type="wireless_observation", description="Test Evid Item", data="Sample")
    summary = {
        "overall_risk_level": "HIGH",
        "max_risk_score": 7.5,
        "total_interfaces": 1,
        "total_networks": 1,
        "total_findings": 1,
        "severity_distribution": {"high": 1}
    }

    # JSON Report
    json_path = report_gen.generate_json("Test Scope", [iface], [net], [finding], [evidence], summary)
    assert os.path.exists(json_path)
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)
        assert data["metadata"]["target_scope"] == "Test Scope"
        assert len(data["discovered_networks"]) == 1

    # CSV Report
    csv_path = report_gen.generate_csv("Test Scope", [net], [finding])
    assert os.path.exists(csv_path)
    with open(csv_path, "r", encoding="utf-8") as f:
        content = f.read()
        assert "Test Finding" in content
        assert "TestNet" in content

    # HTML Report
    html_path = report_gen.generate_html("Test Scope", [iface], [net], [finding], [evidence], summary)
    assert os.path.exists(html_path)
    with open(html_path, "r", encoding="utf-8") as f:
        html_content = f.read()
        assert "<!DOCTYPE html>" in html_content
        assert "Test Finding" in html_content
        assert "TestNet" in html_content


# -------------------------------------------------------------
# 6. WiFiAssessment Controller Tests
# -------------------------------------------------------------

@patch.object(WiFiInterfaceDetector, "get_interfaces")
@patch.object(WiFiScanner, "scan")
def test_wifi_assessment_run(mock_scan, mock_ifaces, tmp_path):
    mock_ifaces.return_value = [
        WiFiInterface(name="Wi-Fi", state="connected", ssid="SecureCorp", channel=36)
    ]
    mock_scan.return_value = [
        WiFiNetwork(
            ssid="SecureCorp",
            bssid="00:11:22:33:44:55",
            channel=36,
            security=WiFiSecurityInfo(security_type="WPA2-Personal", is_wpa2=True)
        ),
        WiFiNetwork(
            ssid="Guest_Open",
            bssid="00:11:22:33:44:aa",
            channel=6,
            security=WiFiSecurityInfo(security_type="Open", is_open=True)
        )
    ]

    controller = WiFiAssessment()
    controller.report.output_dir = str(tmp_path)

    result = controller.run_assessment()
    assert result["status"] == "success"
    assert len(result["interfaces"]) == 1
    assert len(result["networks"]) == 2
    assert len(result["findings"]) == 1  # 1 finding for Guest_Open
    assert result["summary"]["total_findings"] == 1
    assert "json" in result["reports"]
    assert "csv" in result["reports"]
    assert "html" in result["reports"]


# -------------------------------------------------------------
# 7. WiFiAdapter & AssessmentManager Integration Tests
# -------------------------------------------------------------

@patch.object(WiFiAssessment, "run_assessment")
def test_wifi_adapter_execution(mock_run, tmp_path):
    db_file = str(tmp_path / "test_pentest.db")
    adapter = WiFiAdapter(db_file=db_file)

    mock_run.return_value = {
        "status": "success",
        "target": "Local Wireless Environment",
        "interfaces": [],
        "networks": [],
        "findings": [
            Finding(title="Open Network", severity="High", risk_score=7.0).to_dict()
        ],
        "evidence": [
            Evidence(evidence_type="wireless_observation", description="Nearby AP").to_dict()
        ],
        "summary": {"total_findings": 1},
        "reports": {}
    }

    assert adapter.name() == "wifi_assessment"
    assert adapter.is_available() is True

    res = adapter.execute()
    assert res["status"] == "success"
    assert len(res["findings"]) == 1


@patch.object(WiFiAssessment, "run_assessment")
def test_assessment_manager_wifi_integration(mock_run, tmp_path):
    db_file = str(tmp_path / "test_mgr.db")
    manager = AssessmentManager(db_file=db_file)

    assert "wifi_assessment" in manager.list_adapters()

    mock_run.return_value = {
        "status": "success",
        "target": "Local Wireless Environment",
        "interfaces": [],
        "networks": [],
        "findings": [],
        "evidence": [],
        "summary": {"total_findings": 0},
        "reports": {}
    }

    res = manager.run_wifi_assessment()
    assert res["status"] == "success"


# -------------------------------------------------------------
# 8. Regression Tests (Circular Imports & Modern AP BSSID Format)
# -------------------------------------------------------------

def test_independent_module_imports():
    """
    Regression test: ensures models and wifi_interface can be imported independently
    without triggering circular dependencies from AssessmentManager / adapters.
    """
    import importlib

    models_mod = importlib.import_module("modules.wifi_assessment.models")
    assert hasattr(models_mod, "WiFiInterface")
    assert hasattr(models_mod, "WiFiNetwork")
    assert hasattr(models_mod, "WiFiSecurityInfo")

    iface_mod = importlib.import_module("modules.wifi_assessment.wifi_interface")
    assert hasattr(iface_mod, "WiFiInterfaceDetector")


SAMPLE_NETSH_MODERN_WINDOWS_OUTPUT = """
There is 1 interface on the system: 

    Name                   : Wi-Fi
    Description            : Intel(R) Wireless-AC 9560 160MHz
    GUID                   : 21eb8755-2f56-427f-8427-00d13ca118a6
    Physical address       : f4:46:37:b9:c1:d4
    Interface type         : Primary
    State                  : connected
    SSID                   : Bandam@SV Cable
    AP BSSID               : b4:f9:49:b5:06:60
    Band                   : 2.4 GHz
    Channel                : 11
    Network type           : Infrastructure
    Radio type             : 802.11n
    Authentication         : WPA2-Personal
    Cipher                 : CCMP
    Connection mode        : Auto Connect
    Receive rate (Mbps)    : 13.5
    Transmit rate (Mbps)   : 27
    Signal                 : 90% 
    Profile                : Bandam@SV Cable 
"""


def test_parse_windows_interfaces_modern_ap_bssid():
    """
    Regression test: ensures Windows 10/11 'AP BSSID' field is properly parsed
    and populated into WiFiInterface.bssid.
    """
    interfaces = WiFiInterfaceDetector.parse_windows_interfaces_output(SAMPLE_NETSH_MODERN_WINDOWS_OUTPUT)
    assert len(interfaces) == 1
    iface = interfaces[0]
    assert iface.name == "Wi-Fi"
    assert iface.state == "connected"
    assert iface.ssid == "Bandam@SV Cable"
    assert iface.bssid == "b4:f9:49:b5:06:60"
    assert iface.physical_address == "f4:46:37:b9:c1:d4"
    assert iface.channel == 11
    assert iface.signal_percent == 90

