from modules.vulnerability_assessment.config_checker import ConfigChecker
from modules.network_recon.network_inventory import NetworkAsset


def test_config_checker_telnet():
    checker = ConfigChecker()
    asset_telnet = NetworkAsset(
        target="192.168.1.10",
        host="192.168.1.10",
        port=23,
        service="TELNET",
        banner="Telnet banner"
    )
    findings = checker.check_asset(asset_telnet, target_ip="192.168.1.10")
    assert any("Telnet" in f.title for f in findings)
    assert any(f.severity == "High" for f in findings)


def test_config_checker_smb():
    checker = ConfigChecker()
    asset_smb = NetworkAsset(
        target="192.168.1.10",
        host="192.168.1.10",
        port=445,
        service="SMB"
    )
    findings = checker.check_asset(asset_smb, target_ip="192.168.1.10")
    assert any("SMB" in f.title for f in findings)


def test_config_checker_database_exposure():
    checker = ConfigChecker()
    asset_mysql = NetworkAsset(
        target="192.168.1.10",
        host="192.168.1.10",
        port=3306,
        service="MYSQL",
        banner="5.7.34-log"
    )
    findings = checker.check_asset(asset_mysql, target_ip="192.168.1.10")
    assert any("Database" in f.title or "MYSQL" in f.title for f in findings)
