import os
import tempfile
from unittest.mock import patch
from core.assessment_manager import AssessmentManager
from core.adapters.network_adapter import NetworkAdapter
from core.interfaces import BaseAdapter


def test_core_assessment_manager_registration():
    manager = AssessmentManager()
    assert "network_recon" in manager.list_adapters()
    adapter = manager.get_adapter("network_recon")
    assert isinstance(adapter, BaseAdapter)
    assert adapter.name() == "network_recon"
    assert adapter.is_available() is True


def test_core_assessment_manager_run():
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as tf:
        temp_db = tf.name

    try:
        manager = AssessmentManager(db_file=temp_db)
        net_adapter = manager.get_adapter("network_recon")

        with patch.object(net_adapter.recon_manager.discovery, "ping", return_value=True), \
             patch.object(net_adapter.recon_manager.scanner, "scan", return_value=[(80, "HTTP")]), \
             patch.object(net_adapter.recon_manager.banner_grabber, "grab", return_value="Apache/2.4.52 (Debian)"):

            result = manager.run_recon("127.0.0.1", 1, 100)
            assert result["status"] == "success"
            assert result["total_open_ports"] == 1
            assert result["results"][0]["service"] == "HTTP"
            assert result["results"][0]["operating_system"] == "Debian Linux"

            # Check database via persistence manager
            stored = manager.persistence.get_network_results("127.0.0.1")
            assert len(stored) == 1

        manager.persistence.close()
    finally:
        if os.path.exists(temp_db):
            try:
                os.remove(temp_db)
            except Exception:
                pass
