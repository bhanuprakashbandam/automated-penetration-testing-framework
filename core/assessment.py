from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Dict, Any, Optional
import uuid
import time
from modules.network_recon.network_inventory import NetworkAsset
from core.finding import Finding
from core.evidence import Evidence
from core.risk_summary import RiskSummaryCalculator
from core.remediation import RemediationEngine


@dataclass
class Assessment:
    """
    Unified representation of a complete network security assessment engagement.
    Encapsulates lifecycle, discovered assets, findings, technical evidence, risk aggregation, and reports.
    """
    id: str = field(default_factory=lambda: f"ASM-{uuid.uuid4().hex[:8].upper()}")
    target: str = "127.0.0.1"
    status: str = "RUNNING"  # RUNNING, COMPLETED, PARTIAL, FAILED
    started_at: str = field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    completed_at: Optional[str] = None
    duration_seconds: float = 0.0
    assets: List[NetworkAsset] = field(default_factory=list)
    findings: List[Finding] = field(default_factory=list)
    evidence: List[Evidence] = field(default_factory=list)
    summary: Dict[str, Any] = field(default_factory=dict)
    risk_summary: Dict[str, Any] = field(default_factory=dict)
    recommendations: List[Dict[str, Any]] = field(default_factory=list)
    reports: Dict[str, str] = field(default_factory=dict)
    _start_timestamp: float = field(default_factory=time.time)

    def add_asset(self, asset: NetworkAsset):
        """Add a discovered network asset."""
        self.assets.append(asset)

    def add_finding(self, finding: Finding):
        """Add a vulnerability finding."""
        finding.assessment_id = self.id
        self.findings.append(finding)

    def add_evidence(self, evidence_item: Evidence):
        """Add a technical evidence observation."""
        evidence_item.assessment_id = self.id
        self.evidence.append(evidence_item)

    def calculate_risk_summary(self):
        """Compute aggregated risk metrics and prioritized remediation."""
        self.risk_summary = RiskSummaryCalculator.calculate(self.findings)
        self.recommendations = RemediationEngine.generate_recommendations(self.findings)
        prev_error = self.summary.get("error")
        self.summary = {
            "total_assets": len(self.assets),
            "total_findings": len(self.findings),
            "total_evidence_items": len(self.evidence),
            "overall_risk_level": self.risk_summary.get("overall_risk_level", "CLEAN / INFORMATIONAL"),
            "max_risk_score": self.risk_summary.get("max_risk_score", 0.0)
        }
        if prev_error:
            self.summary["error"] = prev_error

    def complete(self, status: str = "COMPLETED"):
        """Mark assessment as finished and record completion metadata."""
        self.status = status
        self.completed_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.duration_seconds = round(time.time() - self._start_timestamp, 2)
        self.calculate_risk_summary()

    def fail(self, error_message: str):
        """Mark assessment as failed with error summary."""
        self.status = "FAILED"
        self.completed_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.duration_seconds = round(time.time() - self._start_timestamp, 2)
        self.calculate_risk_summary()
        self.summary["error"] = error_message

    def to_dict(self) -> Dict[str, Any]:
        """Serialize assessment to comprehensive dictionary."""
        return {
            "id": self.id,
            "target": self.target,
            "status": self.status,
            "started_at": self.started_at,
            "completed_at": self.completed_at,
            "duration_seconds": self.duration_seconds,
            "summary": self.summary,
            "risk_summary": self.risk_summary,
            "recommendations": self.recommendations,
            "reports": self.reports,
            "assets": [a.to_dict() if hasattr(a, "to_dict") else a for a in self.assets],
            "findings": [f.to_dict() if hasattr(f, "to_dict") else f for f in self.findings],
            "evidence": [e.to_dict() if hasattr(e, "to_dict") else e for e in self.evidence]
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Assessment":
        """Deserialize assessment from dictionary."""
        assets = [
            NetworkAsset.from_dict(a) if isinstance(a, dict) else a
            for a in data.get("assets", [])
        ]
        findings = [
            Finding.from_dict(f) if isinstance(f, dict) else f
            for f in data.get("findings", [])
        ]
        evidence = [
            Evidence.from_dict(e) if isinstance(e, dict) else e
            for e in data.get("evidence", [])
        ]

        instance = cls(
            id=data.get("id", f"ASM-{uuid.uuid4().hex[:8].upper()}"),
            target=data.get("target", "127.0.0.1"),
            status=data.get("status", "COMPLETED"),
            started_at=data.get("started_at", datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
            completed_at=data.get("completed_at"),
            duration_seconds=float(data.get("duration_seconds", 0.0)),
            assets=assets,
            findings=findings,
            evidence=evidence,
            summary=data.get("summary", {}),
            risk_summary=data.get("risk_summary", {}),
            recommendations=data.get("recommendations", []),
            reports=data.get("reports", {})
        )
        return instance
