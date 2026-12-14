import os
import tempfile
from unittest.mock import patch
from core.assessment_manager import AssessmentManager


def test_partial_module_failure():
    """
    Verifies that if reconnaissance succeeds but vulnerability analysis crashes,
    the assessment finishes with status='PARTIAL', persists discovered assets,
    records the module error in assessment_modules, and still generates reports.
    """
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as tf:
        temp_db = tf.name

    try:
        manager = AssessmentManager(db_file=temp_db)
        net_adapter = manager.get_adapter("network_recon")
        vuln_adapter = manager.get_adapter("vulnerability_assessment")

        # Mock reconnaissance probe methods to succeed
        with patch.object(net_adapter.recon_manager.discovery, "ping", return_value=True), \
             patch.object(net_adapter.recon_manager.scanner, "scan", return_value=[(80, "HTTP")]), \
             patch.object(net_adapter.recon_manager.banner_grabber, "grab", return_value="Apache/2.4.52"), \
             patch.object(vuln_adapter.scanner, "scan_to_findings", side_effect=RuntimeError("Simulated scanner exception")):

            assessment = manager.run_complete_network_assessment("192.168.1.100", 80, 80)

            # Assessment status must be PARTIAL (not FAILED, since recon succeeded)
            assert assessment.status == "PARTIAL"
            assert len(assessment.assets) == 1
            assert len(assessment.evidence) >= 1
            assert "vuln_error" in assessment.summary

            # Persisted record check
            persisted = manager.persistence.get_assessment(assessment.id)
            assert persisted is not None
            assert persisted["status"] == "PARTIAL"

            # Check module execution records
            module_runs = manager.persistence.get_module_executions(assessment.id)
            status_by_mod = {m["module_name"]: m["status"] for m in module_runs}
            assert status_by_mod.get("network_recon") == "COMPLETED"
            assert status_by_mod.get("vulnerability_assessment") == "FAILED"

            # Unified reports should still be generated
            assert "json" in assessment.reports
            assert "csv" in assessment.reports
            assert "html" in assessment.reports

        manager.persistence.close()
    finally:
        if os.path.exists(temp_db):
            try:
                os.remove(temp_db)
            except Exception:
                pass


def test_validation_failure_marks_failed():
    """
    Verifies invalid target input marks assessment as FAILED and persists.
    """
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as tf:
        temp_db = tf.name

    try:
        manager = AssessmentManager(db_file=temp_db)
        assessment = manager.run_complete_network_assessment("invalid::ip??", 1, 10)

        assert assessment.status == "FAILED"
        assert "Validation Error" in str(assessment.error)

        persisted = manager.persistence.get_assessment(assessment.id)
        assert persisted is not None
        assert persisted["status"] == "FAILED"

        manager.persistence.close()
    finally:
        if os.path.exists(temp_db):
            try:
                os.remove(temp_db)
            except Exception:
                pass
