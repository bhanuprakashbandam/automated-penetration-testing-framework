from core.finding import Finding


def test_finding_model_instantiation_and_serialization():
    finding = Finding(
        id="FIND-TEST01",
        assessment_id="ASSESS-100",
        target="192.168.1.50",
        host="192.168.1.50",
        port=21,
        protocol="tcp",
        module="vulnerability_assessment",
        category="Known CVE Vulnerability",
        title="vsFTPd Backdoor RCE",
        description="Backdoor in vsftpd 2.3.4",
        severity="Critical",
        risk_score=10.0,
        evidence="Port 21 banner matched vsftpd 2.3.4",
        remediation="Upgrade to vsftpd 3.x",
        cve_id="CVE-2011-2523",
        references=["https://nvd.nist.gov/vuln/detail/CVE-2011-2523"],
        metadata={"version": "2.3.4"}
    )

    data = finding.to_dict()
    assert data["id"] == "FIND-TEST01"
    assert data["cve_id"] == "CVE-2011-2523"
    assert data["risk_score"] == 10.0
    assert data["severity"] == "Critical"

    reconstructed = Finding.from_dict(data)
    assert reconstructed.id == finding.id
    assert reconstructed.cve_id == finding.cve_id
    assert reconstructed.references == finding.references
