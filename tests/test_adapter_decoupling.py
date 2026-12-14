import os
import tempfile
from unittest.mock import patch, MagicMock
from core.adapters.network_adapter import NetworkAdapter
from core.adapters.vulnerability_adapter import VulnerabilityAdapter
from core.adapters.wifi_adapter import WiFiAdapter
from core.adapters.mobile_adapter import MobileAdapter
from core.adapters.web_adapter import WebAdapter
from core.adapters.password_adapter import PasswordAdapter
from core.persistence import PersistenceManager
from modules.wifi_assessment.wifi_assessment import WiFiAssessment
from modules.mobile_assessment.mobile_assessment import MobileAssessment


def test_adapters_uniform_run_interface():
    web = WebAdapter()
    pwd = PasswordAdapter()

    assert hasattr(web, "run")
    assert hasattr(pwd, "run")

    # Mock web scanner scan
    with patch.object(web.web_scanner, "scan", return_value={"headers": [], "status": 200}):
        res = web.run("127.0.0.1", port=8080)
        assert res["status"] == "success"
        assert res["target"] == "127.0.0.1"
        assert "assets" in res
        assert "findings" in res
        assert "evidence" in res
        assert "errors" in res
        assert "metadata" in res


def test_vulnerability_adapter_decoupled_execution():
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as tf:
        temp_db = tf.name

    try:
        pm = PersistenceManager(db_file=temp_db)
        adapter = VulnerabilityAdapter(persistence=pm)

        sample_asset = {
            "target": "127.0.0.1",
            "host": "127.0.0.1",
            "port": 21,
            "service": "FTP",
            "version": "vsftpd 2.3.4",
            "banner": "220 (vsFTPd 2.3.4)"
        }

        res = adapter.execute(target="127.0.0.1", scan_results=[sample_asset])
        assert res["status"] == "success"
        assert len(res["findings"]) >= 1
        assert "assets" in res
        assert "evidence" in res
        assert "errors" in res

        # Verify findings persisted into pm without closing connection
        persisted = pm.get_findings("127.0.0.1")
        assert len(persisted) >= 1

        pm.close()
    finally:
        if os.path.exists(temp_db):
            try:
                os.remove(temp_db)
            except Exception:
                pass


def test_wifi_adapter_decoupled_execution():
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as tf:
        temp_db = tf.name

    try:
        pm = PersistenceManager(db_file=temp_db)
        adapter = WiFiAdapter(persistence=pm)

        with patch.object(WiFiAssessment, "run_assessment") as mock_run:
            mock_run.return_value = {
                "status": "success",
                "target": "Local Wireless Environment",
                "interfaces": [],
                "networks": [],
                "findings": [],
                "evidence": [],
                "summary": {},
                "reports": {}
            }

            res = adapter.run("Local Wireless Environment")
            assert res["status"] == "success"
            assert "assets" in res
            assert "findings" in res
            assert "evidence" in res
            assert "errors" in res

        pm.close()
    finally:
        if os.path.exists(temp_db):
            try:
                os.remove(temp_db)
            except Exception:
                pass
