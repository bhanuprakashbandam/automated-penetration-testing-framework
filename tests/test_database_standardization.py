import os
import tempfile
import sqlite3
from database.connection import DatabaseConnection
from core.persistence import PersistenceManager
from core.finding import Finding
from core.evidence import Evidence
from core.assessment import Assessment


def test_all_9_tables_and_indexes_created():
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as tf:
        temp_db = tf.name

    try:
        conn_mgr = DatabaseConnection(db_file=temp_db)
        conn = conn_mgr.get_connection()
        cursor = conn.cursor()

        # Check all 9 required tables + 2 legacy compatibility tables exist
        tables_res = cursor.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
        table_names = {t[0] for t in tables_res}

        required_tables = {
            "assessments",
            "assets",
            "services",
            "findings",
            "evidence",
            "vulnerabilities",
            "remediations",
            "verification_results",
            "assessment_modules",
            "scan_results",
            "vulnerability_findings"
        }
        for rt in required_tables:
            assert rt in table_names, f"Table '{rt}' missing from database schema."

        # Check indexes exist
        indexes_res = cursor.execute("SELECT name FROM sqlite_master WHERE type='index'").fetchall()
        index_names = {i[0] for i in indexes_res}
        assert "idx_findings_assessment" in index_names
        assert "idx_evidence_assessment" in index_names
        assert "idx_services_asset" in index_names
        assert "idx_assessment_modules_asm" in index_names

        conn_mgr.close()
    finally:
        if os.path.exists(temp_db):
            try:
                os.remove(temp_db)
            except Exception:
                pass


def test_relationships_and_foreign_key_persistence():
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as tf:
        temp_db = tf.name

    try:
        pm = PersistenceManager(db_file=temp_db)

        # 1. Assessment
        asm = Assessment(assessment_id="ASM-REL-01", target="192.168.1.200")
        asm.complete()
        pm.save_assessment(asm)

        # 2. Asset & Service
        asset_id = pm.save_asset({
            "target": "192.168.1.200",
            "host": "192.168.1.200",
            "operating_system": "Linux 6.1"
        }, assessment_id="ASM-REL-01")

        pm.save_service({
            "port": 80,
            "protocol": "tcp",
            "service": "HTTP",
            "product": "nginx",
            "version": "1.24.0",
            "banner": "nginx/1.24.0"
        }, asset_id=asset_id, assessment_id="ASM-REL-01")

        # 3. Evidence
        evid = Evidence(
            evidence_id="EVID-REL-01",
            assessment_id="ASM-REL-01",
            asset_id=asset_id,
            module="network_recon",
            type="port_open",
            description="Port 80 open",
            raw_value="HTTP nginx 1.24.0"
        )
        pm.save_evidence(evid)

        # 4. Finding referencing Evidence
        finding = Finding(
            finding_id="FIND-REL-01",
            assessment_id="ASM-REL-01",
            asset_id=asset_id,
            module="vulnerability_assessment",
            title="Missing Security Headers",
            severity="Low",
            risk_score=2.0,
            evidence_ids=["EVID-REL-01"],
            remediation="Add X-Content-Type-Options header"
        )
        pm.save_finding(finding)

        # 5. Remediation referencing Finding
        pm.save_remediation({
            "remediation_id": "REM-REL-01",
            "finding_id": "FIND-REL-01",
            "assessment_id": "ASM-REL-01",
            "recommendation": "Add X-Content-Type-Options header",
            "priority": "Hygiene & Best Practice (P3)"
        })

        # Verify cross-table querying
        retrieved_asm = pm.get_assessment("ASM-REL-01")
        assert retrieved_asm is not None

        assets = pm.get_assets_by_assessment("ASM-REL-01")
        assert len(assets) == 1
        assert assets[0]["asset_id"] == asset_id

        services = pm.get_services_by_asset(asset_id)
        assert len(services) == 1
        assert services[0]["port"] == 80

        findings = pm.get_findings_by_assessment("ASM-REL-01")
        assert len(findings) == 1
        assert findings[0]["finding_id"] == "FIND-REL-01"
        assert findings[0]["evidence_ids"] == ["EVID-REL-01"]

        rems = pm.get_remediations_for_finding("FIND-REL-01")
        assert len(rems) == 1
        assert rems[0]["remediation_id"] == "REM-REL-01"

        pm.close()
    finally:
        if os.path.exists(temp_db):
            try:
                os.remove(temp_db)
            except Exception:
                pass


def test_duplicate_safe_upserts():
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as tf:
        temp_db = tf.name

    try:
        pm = PersistenceManager(db_file=temp_db)

        # Save finding first time
        f1 = Finding(
            finding_id="FIND-DUP-01",
            assessment_id="ASM-DUP",
            title="Initial Title",
            severity="Low",
            risk_score=2.0
        )
        pm.save_finding(f1)

        # Update finding with new severity and score
        f2 = Finding(
            finding_id="FIND-DUP-01",
            assessment_id="ASM-DUP",
            title="Updated Title",
            severity="Medium",
            risk_score=5.0
        )
        pm.save_finding(f2)

        # Should overwrite in place without duplicate row error
        all_f = pm.get_findings_by_assessment("ASM-DUP")
        assert len(all_f) == 1
        assert all_f[0]["title"] == "Updated Title"
        assert all_f[0]["severity"] == "Medium"
        assert all_f[0]["risk_score"] == 5.0

        pm.close()
    finally:
        if os.path.exists(temp_db):
            try:
                os.remove(temp_db)
            except Exception:
                pass
