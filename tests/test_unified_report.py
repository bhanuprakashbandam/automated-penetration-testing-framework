import os
import json
import csv
from core.unified_report import UnifiedReportGenerator
from core.assessment import Assessment
from core.finding import Finding
from core.evidence import Evidence
from modules.network_recon.network_inventory import NetworkAsset


def test_unified_report_generation():
    reporter = UnifiedReportGenerator()

    asm = Assessment(id="ASM-REPTEST", target="127.0.0.1")
    asm.add_asset(NetworkAsset(target="127.0.0.1", host="127.0.0.1", port=8000, service="HTTP", product="SimpleHTTP", version="0.6"))
    
    finding = Finding(
        id="FIND-REP01",
        target="127.0.0.1",
        host="127.0.0.1",
        port=8000,
        title="Missing HTTP Security Headers",
        severity="Low",
        risk_score=2.5,
        description="Missing CSP header",
        evidence="Observed headers missing Content-Security-Policy",
        remediation="Add Content-Security-Policy header"
    )
    asm.add_finding(finding)

    evid = Evidence(
        id="EVID-REP01",
        assessment_id=asm.id,
        finding_id=finding.id,
        evidence_type="http_header",
        data="Missing CSP"
    )
    asm.add_evidence(evid)
    asm.complete()

    json_path = reporter.generate_json(asm)
    csv_path = reporter.generate_csv(asm)
    html_path = reporter.generate_html(asm)

    assert os.path.exists(json_path)
    assert os.path.exists(csv_path)
    assert os.path.exists(html_path)

    # Validate JSON content
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    assert data["metadata"]["assessment_id"] == "ASM-REPTEST"
    assert data["executive_summary"]["overall_risk_level"] == "LOW"
    assert len(data["network_assets"]) == 1
    assert len(data["vulnerability_findings"]) == 1

    # Validate CSV content
    with open(csv_path, "r", encoding="utf-8") as f:
        rows = list(csv.reader(f))
    assert rows[0][0] == "Assessment ID"
    assert rows[1][0] == "ASM-REPTEST"

    # Validate HTML content
    with open(html_path, "r", encoding="utf-8") as f:
        content = f.read()
    assert "ASM-REPTEST" in content
    assert "Missing HTTP Security Headers" in content
    assert "SimpleHTTP" in content
