import os
import tempfile
from unittest.mock import patch
from core.assessment_manager import AssessmentManager


def test_complete_network_assessment_workflow():
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as tf:
        temp_db = tf.name

    try:
        manager = AssessmentManager(db_file=temp_db)
        net_adapter = manager.get_adapter("network_recon")

        # Mock reconnaissance probe methods
        with patch.object(net_adapter.recon_manager.discovery, "ping", return_value=True), \
             patch.object(net_adapter.recon_manager.scanner, "scan", return_value=[(21, "FTP")]), \
             patch.object(net_adapter.recon_manager.banner_grabber, "grab", return_value="220 (vsFTPd 2.3.4)"):

            assessment = manager.run_complete_network_assessment("192.168.1.100", 20, 25)

            assert assessment.status == "COMPLETED"
            assert len(assessment.assets) == 1
            assert len(assessment.findings) >= 1
            assert len(assessment.evidence) >= 1
            assert assessment.risk_summary["overall_risk_level"] in ("CRITICAL", "HIGH")
            assert len(assessment.recommendations) >= 1

            # Reports generated
            assert "json" in assessment.reports
            assert "csv" in assessment.reports
            assert "html" in assessment.reports

            # Database persistence verified
            saved_asm = manager.persistence.get_assessment(assessment.id)
            assert saved_asm is not None
            assert saved_asm["target"] == "192.168.1.100"

            saved_evidence = manager.persistence.get_evidence(assessment.id)
            assert len(saved_evidence) >= 1

        manager.persistence.close()
    finally:
        if os.path.exists(temp_db):
            try:
                os.remove(temp_db)
            except Exception:
                pass


def test_complete_workflow_invalid_target():
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as tf:
        temp_db = tf.name

    try:
        manager = AssessmentManager(db_file=temp_db)
        assessment = manager.run_complete_network_assessment("invalid_host_format", 1, 100)

        assert assessment.status == "FAILED"
        assert "Reconnaissance Phase Failed" in assessment.summary.get("error", "")

        manager.persistence.close()
    finally:
        if os.path.exists(temp_db):
            try:
                os.remove(temp_db)
            except Exception:
                pass
