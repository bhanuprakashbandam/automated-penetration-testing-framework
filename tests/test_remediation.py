from core.remediation import RemediationEngine
from core.finding import Finding


def test_remediation_engine_prioritization():
    findings = [
        Finding(
            title="Telnet Cleartext Protocol",
            port=23,
            severity="High",
            risk_score=8.5,
            remediation="Disable Telnet and enable SSH"
        ),
        Finding(
            title="Missing Security Headers",
            port=80,
            severity="Low",
            risk_score=2.5,
            remediation="Add Content-Security-Policy header"
        ),
        Finding(
            title="vsFTPd Backdoor RCE",
            port=21,
            severity="Critical",
            risk_score=10.0,
            remediation="Upgrade vsFTPd to 3.x immediately"
        )
    ]

    recs = RemediationEngine.generate_recommendations(findings)
    assert len(recs) == 3

    # Ensure prioritized order: Critical first, then High, then Low
    assert recs[0]["priority"] == "Immediate Action (P1)"
    assert recs[0]["finding_title"] == "vsFTPd Backdoor RCE"
    assert recs[1]["priority"] == "Immediate Action (P1)"
    assert recs[2]["priority"] == "Hygiene & Best Practice (P3)"
