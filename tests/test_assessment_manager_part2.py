import os
import tempfile
from unittest.mock import patch
from core.assessment_manager import AssessmentManager
from modules.network_recon.network_inventory import NetworkAsset


def test_assessment_manager_adapters_registered():
    manager = AssessmentManager()
    adapters = manager.list_adapters()
    assert "network_recon" in adapters
    assert "vulnerability_assessment" in adapters
    assert "web_assessment" in adapters
    assert "password_assessment" in adapters


def test_assessment_manager_full_assessment():
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as tf:
        temp_db = tf.name

    try:
        manager = AssessmentManager(db_file=temp_db)
        net_adapter = manager.get_adapter("network_recon")

        # Mock reconnaissance step
        with patch.object(net_adapter.recon_manager.discovery, "ping", return_value=True), \
             patch.object(net_adapter.recon_manager.scanner, "scan", return_value=[(21, "FTP")]), \
             patch.object(net_adapter.recon_manager.banner_grabber, "grab", return_value="220 (vsFTPd 2.3.4)"):

            result = manager.run_full_assessment("192.168.1.100", 20, 25)

            assert result["status"] == "success"
            assert result["reconnaissance"]["total_open_ports"] == 1
            vuln_findings = result["vulnerability_assessment"]["findings"]
            assert len(vuln_findings) >= 1
            assert any(f["cve_id"] == "CVE-2011-2523" for f in vuln_findings)

            # Check persistence of findings
            saved_findings = manager.persistence.get_findings("192.168.1.100")
            assert len(saved_findings) >= 1

        manager.persistence.close()
    finally:
        if os.path.exists(temp_db):
            try:
                os.remove(temp_db)
            except Exception:
                pass
