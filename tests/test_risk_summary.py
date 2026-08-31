from core.risk_summary import RiskSummaryCalculator
from core.finding import Finding


def test_risk_summary_aggregation():
    findings = [
        Finding(title="F1", severity="High", risk_score=8.0),
        Finding(title="F2", severity="Medium", risk_score=5.0),
        Finding(title="F3", severity="Low", risk_score=2.5),
        Finding(title="F4", severity="Info", risk_score=0.0)
    ]

    summary = RiskSummaryCalculator.calculate(findings)
    assert summary["total_findings"] == 4
    assert summary["severity_distribution"]["high"] == 1
    assert summary["severity_distribution"]["medium"] == 1
    assert summary["severity_distribution"]["low"] == 1
    assert summary["severity_distribution"]["info"] == 1
    assert summary["max_risk_score"] == 8.0
    assert summary["overall_risk_level"] == "HIGH"


def test_risk_summary_clean():
    summary = RiskSummaryCalculator.calculate([])
    assert summary["total_findings"] == 0
    assert summary["max_risk_score"] == 0.0
    assert summary["overall_risk_level"] == "CLEAN / INFORMATIONAL"
