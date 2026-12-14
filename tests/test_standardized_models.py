from core.finding import Finding
from core.evidence import Evidence
from core.assessment import Assessment
from core.remediation import Remediation, RemediationEngine


def test_finding_standardized_fields_and_aliases():
    finding = Finding(
        finding_id="FIND-STD-01",
        assessment_id="ASM-2026",
        asset_id="ASSET-192_168_1_50",
        module="network_recon",
        category="Configuration Weakness",
        title="Telnet Exposure",
        description="Cleartext telnet service exposed",
        severity="High",
        confidence="High",
        risk_score=7.5,
        cve_id=None,
        cvss_score=None,  # CVSS strictly None when unavailable
        evidence_ids=["EVID-01", "EVID-02"],
        remediation="Disable telnet daemon and activate SSH",
        status="open",
        created_at="2026-09-23 10:00:00"
    )

    # Verify primary standardized fields
    assert finding.finding_id == "FIND-STD-01"
    assert finding.asset_id == "ASSET-192_168_1_50"
    assert finding.confidence == "High"
    assert finding.cvss_score is None
    assert finding.risk_score == 7.5
    assert finding.evidence_ids == ["EVID-01", "EVID-02"]
    assert finding.status == "open"

    # Verify backward-compatible aliases
    assert finding.id == "FIND-STD-01"
    assert finding.timestamp == "2026-09-23 10:00:00"

    # Verify dictionary serialization preserves both standard and legacy keys
    d = finding.to_dict()
    assert d["finding_id"] == "FIND-STD-01"
    assert d["id"] == "FIND-STD-01"
    assert d["asset_id"] == "ASSET-192_168_1_50"
    assert d["confidence"] == "High"
    assert d["cvss_score"] is None
    assert d["risk_score"] == 7.5
    assert d["created_at"] == "2026-09-23 10:00:00"
    assert d["timestamp"] == "2026-09-23 10:00:00"

    # Verify reconstruction from dictionary
    reconstructed = Finding.from_dict(d)
    assert reconstructed.finding_id == finding.finding_id
    assert reconstructed.id == finding.id
    assert reconstructed.cvss_score is None
    assert reconstructed.evidence_ids == ["EVID-01", "EVID-02"]


def test_evidence_standardized_fields_and_aliases():
    evid = Evidence(
        evidence_id="EVID-STD-01",
        assessment_id="ASM-2026",
        asset_id="ASSET-192_168_1_50",
        finding_id="FIND-STD-01",
        module="network_recon",
        type="service_banner",
        source="banner_grabber",
        description="SSH Server Banner capture",
        raw_value="SSH-2.0-OpenSSH_8.9",
        structured_value={"port": 22, "protocol": "tcp"}
    )

    # Primary standardized fields
    assert evid.evidence_id == "EVID-STD-01"
    assert evid.asset_id == "ASSET-192_168_1_50"
    assert evid.module == "network_recon"
    assert evid.type == "service_banner"
    assert evid.raw_value == "SSH-2.0-OpenSSH_8.9"
    assert evid.structured_value == {"port": 22, "protocol": "tcp"}

    # Backward-compatible aliases
    assert evid.id == "EVID-STD-01"
    assert evid.evidence_type == "service_banner"
    assert evid.data == "SSH-2.0-OpenSSH_8.9"
    assert evid.metadata == {"port": 22, "protocol": "tcp"}

    # Serialization roundtrip
    d = evid.to_dict()
    assert d["evidence_id"] == "EVID-STD-01"
    assert d["id"] == "EVID-STD-01"
    assert d["raw_value"] == "SSH-2.0-OpenSSH_8.9"
    assert d["data"] == "SSH-2.0-OpenSSH_8.9"

    reconstructed = Evidence.from_dict(d)
    assert reconstructed.evidence_id == evid.evidence_id
    assert reconstructed.type == evid.type
    assert reconstructed.raw_value == evid.raw_value


def test_assessment_standardized_fields_and_lifecycle():
    asm = Assessment(target="192.168.1.100", scope=["192.168.1.100", "192.168.1.101"], status="PENDING")
    assert asm.status == "PENDING"
    assert asm.assessment_id == asm.id
    assert asm.scope == ["192.168.1.100", "192.168.1.101"]
    assert asm.asset_count == 0
    assert asm.finding_count == 0

    asm.start()
    assert asm.status == "RUNNING"

    asm.add_module("network_recon")
    asm.add_module("vulnerability_assessment")
    assert asm.modules == ["network_recon", "vulnerability_assessment"]

    finding = Finding(
        title="Sample Finding",
        severity="Medium",
        risk_score=5.0,
        remediation="Sample Remediation"
    )
    asm.add_finding(finding)
    assert asm.finding_count == 1

    asm.complete(status="PARTIAL")
    assert asm.status == "PARTIAL"
    assert asm.overall_risk == "MEDIUM"

    # Serialization
    d = asm.to_dict()
    assert d["assessment_id"] == asm.assessment_id
    assert d["status"] == "PARTIAL"
    assert d["scope"] == ["192.168.1.100", "192.168.1.101"]
    assert d["modules"] == ["network_recon", "vulnerability_assessment"]
    assert d["finding_count"] == 1


def test_remediation_model_and_generation():
    findings = [
        Finding(
            finding_id="F-01",
            title="vsftpd Backdoor",
            severity="Critical",
            risk_score=9.5,
            remediation="Patch vsftpd to 3.0"
        ),
        Finding(
            finding_id="F-02",
            title="Default SSH Port",
            severity="Low",
            risk_score=2.0,
            remediation="Change default SSH port"
        )
    ]

    remediations = RemediationEngine.generate_remediations(findings)
    assert len(remediations) == 2
    assert isinstance(remediations[0], Remediation)
    assert remediations[0].finding_id == "F-01"
    assert remediations[0].priority == "Immediate Action (P1)"
    assert remediations[1].finding_id == "F-02"
    assert remediations[1].priority == "Hygiene & Best Practice (P3)"
