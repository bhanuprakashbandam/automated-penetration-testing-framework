import os
import tempfile
from unittest.mock import patch
from modules.network_recon.recon_manager import ReconManager


def test_recon_manager_end_to_end_mocked():
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as tf:
        temp_db = tf.name

    try:
        rm = ReconManager(db_file=temp_db)

        with patch.object(rm.discovery, "ping", return_value=True), \
             patch.object(rm.scanner, "scan", return_value=[(80, "HTTP"), (22, "SSH")]), \
             patch.object(rm.banner_grabber, "grab", side_effect=lambda ip, port: "Apache/2.4.52 (Ubuntu)" if port == 80 else "SSH-2.0-OpenSSH_8.9p1"):

            result = rm.run("127.0.0.1", 1, 100)

            assert result["status"] == "success"
            assert result["total_open_ports"] == 2
            assert len(result["results"]) == 2
            assert result["results"][0]["port"] == 80
            assert result["results"][0]["service"] == "HTTP"
            assert "Apache" in result["results"][0]["version"]
            assert result["results"][0]["operating_system"] == "Ubuntu Linux"

            # Check files created in reports
            assert os.path.exists(result["reports"]["json"])
            assert os.path.exists(result["reports"]["csv"])
            assert os.path.exists(result["reports"]["html"])

            # Verify persisted in database
            db_records = rm.database.get_results_by_target("127.0.0.1")
            assert len(db_records) == 2

    finally:
        if os.path.exists(temp_db):
            try:
                os.remove(temp_db)
            except Exception:
                pass


def test_recon_manager_invalid_target():
    rm = ReconManager()
    result = rm.run("invalid_ip_format", 1, 100)
    assert result["status"] == "error"
    assert "Invalid target specification" in result["error"]
