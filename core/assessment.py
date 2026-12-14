from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Dict, Any, Optional, Union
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
    Unified representation of a complete security assessment engagement.
    Encapsulates lifecycle, scope, discovered assets, findings, technical evidence,
    risk aggregation, prioritized remediations, and multi-format reports.
    """
    assessment_id: str = field(default_factory=lambda: f"ASM-{uuid.uuid4().hex[:8].upper()}")
    target: str = "127.0.0.1"
    scope: List[str] = field(default_factory=list)
    status: str = "RUNNING"  # PENDING, RUNNING, COMPLETED, PARTIAL, FAILED
    started_at: str = field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    completed_at: Optional[str] = None
    duration_seconds: float = 0.0
    modules: List[str] = field(default_factory=list)
    assets: List[NetworkAsset] = field(default_factory=list)
    findings: List[Finding] = field(default_factory=list)
    evidence: List[Evidence] = field(default_factory=list)
    summary: Dict[str, Any] = field(default_factory=dict)
    risk_summary: Dict[str, Any] = field(default_factory=dict)
    recommendations: List[Dict[str, Any]] = field(default_factory=list)
    reports: Dict[str, str] = field(default_factory=dict)
    error_info: Optional[str] = None
    _start_timestamp: float = field(default_factory=time.time)

    def __init__(
        self,
        assessment_id: Optional[str] = None,
        id: Optional[str] = None,
        target: str = "127.0.0.1",
        scope: Optional[Union[List[str], str]] = None,
        status: str = "RUNNING",
        started_at: Optional[str] = None,
        completed_at: Optional[str] = None,
        duration_seconds: float = 0.0,
        modules: Optional[List[str]] = None,
        assets: Optional[List[Any]] = None,
        findings: Optional[List[Any]] = None,
        evidence: Optional[List[Any]] = None,
        summary: Optional[Dict[str, Any]] = None,
        risk_summary: Optional[Dict[str, Any]] = None,
        recommendations: Optional[List[Dict[str, Any]]] = None,
        reports: Optional[Dict[str, str]] = None,
        error_info: Optional[str] = None,
        **kwargs
    ):
        self.assessment_id = assessment_id or id or f"ASM-{uuid.uuid4().hex[:8].upper()}"
        self.target = target
        
        if scope is None:
            self.scope = [target]
        elif isinstance(scope, str):
            self.scope = [scope]
        else:
            self.scope = list(scope)

        self.status = status
        self.started_at = started_at or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.completed_at = completed_at
        self.duration_seconds = float(duration_seconds)
        self.modules = list(modules) if modules is not None else []
        self.assets = list(assets) if assets is not None else []
        self.findings = list(findings) if findings is not None else []
        self.evidence = list(evidence) if evidence is not None else []
        self.summary = dict(summary) if summary is not None else {}
        self.risk_summary = dict(risk_summary) if risk_summary is not None else {}
        self.recommendations = list(recommendations) if recommendations is not None else []
        self.reports = dict(reports) if reports is not None else {}
        self.error_info = error_info or self.summary.get("error")
        self._start_timestamp = time.time()

    @property
    def id(self) -> str:
        """Backward-compatible alias for assessment_id."""
        return self.assessment_id

    @id.setter
    def id(self, value: str):
        self.assessment_id = value

    @property
    def asset_count(self) -> int:
        """Number of discovered assets."""
        return len(self.assets)

    @property
    def finding_count(self) -> int:
        """Number of identified findings."""
        return len(self.findings)

    @property
    def overall_risk(self) -> str:
        """Computed overall assessment risk level."""
        return self.risk_summary.get("overall_risk_level", "CLEAN / INFORMATIONAL")

    @property
    def error(self) -> Optional[str]:
        """Accessor for error message if any."""
        return self.error_info or self.summary.get("error")

    def add_module(self, module_name: str):
        """Track execution of an assessment module."""
        if module_name not in self.modules:
            self.modules.append(module_name)

    def add_asset(self, asset: NetworkAsset):
        """Add a discovered network asset."""
        self.assets.append(asset)

    def add_finding(self, finding: Finding):
        """Add a vulnerability finding."""
        finding.assessment_id = self.assessment_id
        self.findings.append(finding)

    def add_evidence(self, evidence_item: Evidence):
        """Add a technical evidence observation."""
        evidence_item.assessment_id = self.assessment_id
        self.evidence.append(evidence_item)

    def calculate_risk_summary(self):
        """Compute aggregated risk metrics and prioritized remediation without overwriting custom summary keys."""
        self.risk_summary = RiskSummaryCalculator.calculate(self.findings)
        self.recommendations = RemediationEngine.generate_recommendations(self.findings)
        prev_error = self.error_info or self.summary.get("error")
        
        # Update summary preserving any preexisting error or metadata keys
        self.summary.update({
            "total_assets": len(self.assets),
            "total_findings": len(self.findings),
            "total_evidence_items": len(self.evidence),
            "overall_risk_level": self.risk_summary.get("overall_risk_level", "CLEAN / INFORMATIONAL"),
            "max_risk_score": self.risk_summary.get("max_risk_score", 0.0)
        })
        if prev_error:
            self.summary["error"] = prev_error
            self.error_info = prev_error

    def start(self):
        """Transition assessment to RUNNING state."""
        self.status = "RUNNING"
        self._start_timestamp = time.time()
        self.started_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def complete(self, status: str = "COMPLETED"):
        """Mark assessment as finished (COMPLETED or PARTIAL) and record completion metadata."""
        self.status = status
        self.completed_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.duration_seconds = round(time.time() - self._start_timestamp, 2)
        self.calculate_risk_summary()

    def fail(self, error_message: str):
        """Mark assessment as failed with error summary."""
        self.status = "FAILED"
        self.completed_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.duration_seconds = round(time.time() - self._start_timestamp, 2)
        self.error_info = error_message
        self.calculate_risk_summary()
        self.summary["error"] = error_message

    def to_dict(self) -> Dict[str, Any]:
        """Serialize assessment to comprehensive dictionary."""
        return {
            "assessment_id": self.assessment_id,
            "id": self.assessment_id,  # backward compatibility alias
            "target": self.target,
            "scope": list(self.scope),
            "status": self.status,
            "started_at": self.started_at,
            "completed_at": self.completed_at,
            "duration_seconds": self.duration_seconds,
            "modules": list(self.modules),
            "asset_count": self.asset_count,
            "finding_count": self.finding_count,
            "overall_risk": self.overall_risk,
            "error_info": self.error_info,
            "summary": dict(self.summary),
            "risk_summary": dict(self.risk_summary),
            "recommendations": list(self.recommendations),
            "reports": dict(self.reports),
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
            assessment_id=data.get("assessment_id") or data.get("id"),
            id=data.get("id") or data.get("assessment_id"),
            target=data.get("target", "127.0.0.1"),
            scope=data.get("scope"),
            status=data.get("status", "COMPLETED"),
            started_at=data.get("started_at", datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
            completed_at=data.get("completed_at"),
            duration_seconds=float(data.get("duration_seconds", 0.0)),
            modules=data.get("modules", []),
            assets=assets,
            findings=findings,
            evidence=evidence,
            summary=data.get("summary", {}),
            risk_summary=data.get("risk_summary", {}),
            recommendations=data.get("recommendations", []),
            reports=data.get("reports", {}),
            error_info=data.get("error_info") or data.get("summary", {}).get("error")
        )
        return instance


__all__ = ["Assessment"]
