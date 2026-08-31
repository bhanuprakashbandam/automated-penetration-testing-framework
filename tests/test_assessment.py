from core.assessment import Assessment
from core.finding import Finding
from core.evidence import Evidence
from modules.network_recon.network_inventory import NetworkAsset


def test_assessment_lifecycle():
    asm = Assessment(target="192.168.1.50")
    assert asm.status == "RUNNING"
    assert asm.target == "192.168.1.50"

    asset = NetworkAsset(
        target="192.168.1.50",
        host="192.168.1.50",
        port=80,
        service="HTTP",
        product="Apache",
        version="2.4.52"
    )
    asm.add_asset(asset)
    assert len(asm.assets) == 1

    finding = Finding(
        target="192.168.1.50",
        host="192.168.1.50",
        port=80,
        title="Missing HTTP Headers",
        severity="Low",
        risk_score=2.5,
        remediation="Set security headers"
    )
    asm.add_finding(finding)
    assert len(asm.findings) == 1
    assert finding.assessment_id == asm.id

    evid = Evidence(
        finding_id=finding.id,
        evidence_type="http_headers",
        data="Server: Apache/2.4.52"
    )
    asm.add_evidence(evid)
    assert len(asm.evidence) == 1
    assert evid.assessment_id == asm.id

    asm.complete()
    assert asm.status == "COMPLETED"
    assert asm.completed_at is not None
    assert asm.risk_summary["overall_risk_level"] == "LOW"
    assert asm.risk_summary["max_risk_score"] == 2.5
    assert len(asm.recommendations) >= 1

    # Serialization
    data = asm.to_dict()
    assert data["id"] == asm.id
    assert len(data["assets"]) == 1
    assert len(data["findings"]) == 1
    assert len(data["evidence"]) == 1

    reconstructed = Assessment.from_dict(data)
    assert reconstructed.id == asm.id
    assert len(reconstructed.assets) == 1
    assert len(reconstructed.findings) == 1


def test_assessment_failure():
    asm = Assessment(target="invalid_ip")
    asm.fail("Target invalid")
    assert asm.status == "FAILED"
    assert asm.summary["error"] == "Target invalid"
