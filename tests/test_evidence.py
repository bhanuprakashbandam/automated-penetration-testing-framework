from core.evidence import Evidence


def test_evidence_creation_and_serialization():
    evid = Evidence(
        id="EVID-TEST01",
        assessment_id="ASM-100",
        finding_id="FIND-200",
        evidence_type="service_banner",
        source="banner_grabber",
        description="SSH Server Banner",
        data="SSH-2.0-OpenSSH_8.9p1 Ubuntu-3ubuntu0.6",
        metadata={"port": 22, "protocol": "tcp"}
    )

    data = evid.to_dict()
    assert data["id"] == "EVID-TEST01"
    assert data["assessment_id"] == "ASM-100"
    assert data["finding_id"] == "FIND-200"
    assert data["evidence_type"] == "service_banner"
    assert "OpenSSH" in data["data"]

    reconstructed = Evidence.from_dict(data)
    assert reconstructed.id == evid.id
    assert reconstructed.finding_id == evid.finding_id
    assert reconstructed.metadata == evid.metadata
