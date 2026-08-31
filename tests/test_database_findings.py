import os
import tempfile
from modules.network_recon.database import Database
from core.finding import Finding


def test_database_findings_persistence():
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as tf:
        temp_db_path = tf.name

    try:
        db = Database(db_file=temp_db_path)

        finding = Finding(
            id="FIND-DB01",
            target="192.168.1.100",
            host="192.168.1.100",
            port=21,
            module="vulnerability_assessment",
            category="Known CVE Vulnerability",
            title="vsFTPd 2.3.4 Backdoor",
            description="Backdoor RCE in vsFTPd 2.3.4",
            severity="Critical",
            risk_score=10.0,
            evidence="Banner match",
            remediation="Upgrade vsFTPd",
            cve_id="CVE-2011-2523",
            references=["https://nvd.nist.gov/vuln/detail/CVE-2011-2523"]
        )

        db.save_finding(finding)

        # Retrieve findings by target
        findings = db.get_findings_by_target("192.168.1.100")
        assert len(findings) == 1
        assert findings[0]["id"] == "FIND-DB01"
        assert findings[0]["cve_id"] == "CVE-2011-2523"
        assert findings[0]["severity"] == "Critical"
        assert findings[0]["risk_score"] == 10.0
        assert len(findings[0]["references"]) == 1

        # Check all findings
        all_f = db.get_all_findings()
        assert len(all_f) == 1

        db.close()
    finally:
        if os.path.exists(temp_db_path):
            try:
                os.remove(temp_db_path)
            except Exception:
                pass
