import os
import tempfile
from database.connection import DatabaseConnection
from core.repositories.assessment_repository import AssessmentRepository
from core.repositories.asset_repository import AssetRepository
from core.repositories.finding_repository import FindingRepository
from core.repositories.evidence_repository import EvidenceRepository
from core.repositories.remediation_repository import RemediationRepository
from core.repositories.vulnerability_repository import VulnerabilityRepository
from core.finding import Finding
from core.evidence import Evidence
from core.remediation import Remediation


def test_repository_suite_operations():
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as tf:
        temp_db = tf.name

    try:
        conn_mgr = DatabaseConnection(db_file=temp_db)

        # 1. AssessmentRepository
        asm_repo = AssessmentRepository(conn_mgr)
        asm_repo.save({
            "assessment_id": "ASM-REPO-01",
            "target": "10.0.0.5",
            "scope": ["10.0.0.5"],
            "status": "RUNNING",
            "started_at": "2026-09-23 12:00:00"
        })
        asm = asm_repo.get_by_id("ASM-REPO-01")
        assert asm is not None
        assert asm["target"] == "10.0.0.5"
        assert asm["status"] == "RUNNING"

        asm_repo.save_module_execution(
            assessment_id="ASM-REPO-01",
            module_name="network_recon",
            status="COMPLETED"
        )
        runs = asm_repo.get_module_executions("ASM-REPO-01")
        assert len(runs) == 1
        assert runs[0]["module_name"] == "network_recon"

        # 2. AssetRepository
        asset_repo = AssetRepository(conn_mgr)
        asset_id = asset_repo.save_asset({
            "target": "10.0.0.5",
            "host": "10.0.0.5",
            "operating_system": "FreeBSD"
        }, assessment_id="ASM-REPO-01")
        assert asset_id is not None

        asset_repo.save_service({
            "port": 22,
            "protocol": "tcp",
            "service": "SSH",
            "version": "OpenSSH 9.0"
        }, asset_id=asset_id, assessment_id="ASM-REPO-01")

        services = asset_repo.get_services_by_asset(asset_id)
        assert len(services) == 1
        assert services[0]["port"] == 22

        # 3. FindingRepository
        finding_repo = FindingRepository(conn_mgr)
        finding_repo.save(Finding(
            finding_id="F-REPO-01",
            assessment_id="ASM-REPO-01",
            asset_id=asset_id,
            title="Outdated SSH",
            severity="Medium",
            risk_score=5.0
        ))
        f = finding_repo.get_by_id("F-REPO-01")
        assert f is not None
        assert f["risk_score"] == 5.0
        assert f["severity"] == "Medium"

        # 4. EvidenceRepository
        evid_repo = EvidenceRepository(conn_mgr)
        evid_repo.save(Evidence(
            evidence_id="E-REPO-01",
            assessment_id="ASM-REPO-01",
            asset_id=asset_id,
            finding_id="F-REPO-01",
            type="service_banner",
            raw_value="SSH-2.0-OpenSSH_9.0"
        ))
        e = evid_repo.get_by_id("E-REPO-01")
        assert e is not None
        assert e["raw_value"] == "SSH-2.0-OpenSSH_9.0"
        assert e["data"] == "SSH-2.0-OpenSSH_9.0"

        # 5. RemediationRepository
        rem_repo = RemediationRepository(conn_mgr)
        rem_repo.save(Remediation(
            remediation_id="R-REPO-01",
            finding_id="F-REPO-01",
            assessment_id="ASM-REPO-01",
            recommendation="Upgrade OpenSSH to latest stable release",
            priority="Short-term Hardening (P2)"
        ))
        r = rem_repo.get_by_id("R-REPO-01")
        assert r is not None
        assert r["priority"] == "Short-term Hardening (P2)"

        # 6. VulnerabilityRepository
        vuln_repo = VulnerabilityRepository(conn_mgr)
        vuln_repo.save({
            "cve_id": "CVE-2023-38408",
            "title": "OpenSSH PKCS#11 Provider RCE",
            "description": "Remote code execution in OpenSSH",
            "severity": "Critical",
            "cvss_score": 9.8,
            "references": ["https://nvd.nist.gov/vuln/detail/CVE-2023-38408"]
        })
        v = vuln_repo.get_by_cve("CVE-2023-38408")
        assert v is not None
        assert v["cvss_score"] == 9.8
        assert v["severity"] == "Critical"

        conn_mgr.close()
    finally:
        if os.path.exists(temp_db):
            try:
                os.remove(temp_db)
            except Exception:
                pass
