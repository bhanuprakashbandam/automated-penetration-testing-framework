import os
import tempfile
from modules.network_recon.database import Database
from core.assessment import Assessment
from core.evidence import Evidence


def test_database_assessments_and_evidence_persistence():
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as tf:
        temp_db_path = tf.name

    try:
        db = Database(db_file=temp_db_path)

        asm = Assessment(id="ASM-TEST101", target="192.168.1.100")
        asm.complete(status="COMPLETED")

        db.save_assessment(asm)

        retrieved = db.get_assessment("ASM-TEST101")
        assert retrieved is not None
        assert retrieved["id"] == "ASM-TEST101"
        assert retrieved["target"] == "192.168.1.100"
        assert retrieved["status"] == "COMPLETED"

        # Evidence persistence
        evid = Evidence(
            id="EVID-101",
            assessment_id="ASM-TEST101",
            finding_id="FIND-505",
            evidence_type="banner",
            source="banner_grabber",
            data="vsftpd 2.3.4 banner"
        )
        db.save_evidence(evid)

        evid_by_asm = db.get_evidence_by_assessment("ASM-TEST101")
        assert len(evid_by_asm) == 1
        assert evid_by_asm[0]["id"] == "EVID-101"

        evid_by_finding = db.get_evidence_by_finding("FIND-505")
        assert len(evid_by_finding) == 1

        history = db.get_assessment_history()
        assert len(history) >= 1
        assert history[0]["id"] == "ASM-TEST101"

        db.close()
    finally:
        if os.path.exists(temp_db_path):
            try:
                os.remove(temp_db_path)
            except Exception:
                pass
