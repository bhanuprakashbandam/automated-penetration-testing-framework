from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Dict, Any, Union, Optional
import uuid


@dataclass
class Remediation:
    """
    Standardized defensive remediation action linked to a security assessment finding.
    Strictly provides actionable hardening, mitigation, or verification guidance.
    """
    remediation_id: str = field(default_factory=lambda: f"REM-{uuid.uuid4().hex[:8].upper()}")
    finding_id: str = ""
    assessment_id: Optional[str] = None
    recommendation: str = ""
    priority: str = "Hygiene & Best Practice (P3)"  # P1, P2, P3, P4
    verification_method: str = "Re-scan affected port / host"
    status: str = "open"  # open, in_progress, resolved
    created_at: str = field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

    def to_dict(self) -> Dict[str, Any]:
        return {
            "remediation_id": self.remediation_id,
            "id": self.remediation_id,
            "finding_id": self.finding_id,
            "assessment_id": self.assessment_id,
            "recommendation": self.recommendation,
            "remediation": self.recommendation,  # alias
            "priority": self.priority,
            "verification_method": self.verification_method,
            "status": self.status,
            "created_at": self.created_at
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Remediation":
        return cls(
            remediation_id=data.get("remediation_id") or data.get("id", f"REM-{uuid.uuid4().hex[:8].upper()}"),
            finding_id=data.get("finding_id", ""),
            assessment_id=data.get("assessment_id"),
            recommendation=data.get("recommendation") or data.get("remediation", ""),
            priority=data.get("priority", "Hygiene & Best Practice (P3)"),
            verification_method=data.get("verification_method", "Re-scan affected port / host"),
            status=data.get("status", "open"),
            created_at=data.get("created_at", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        )


class RemediationEngine:
    """
    Analyzes assessment findings and generates prioritized defensive recommendations.
    Never produces offensive or exploit instructions.
    """

    @classmethod
    def determine_priority(cls, severity: str, score: float) -> str:
        """Helper to determine prioritized tier."""
        sev = severity.capitalize()
        if sev in ("Critical", "High") or score >= 7.0:
            return "Immediate Action (P1)"
        elif sev == "Medium" or score >= 4.0:
            return "Short-term Hardening (P2)"
        elif sev == "Low" or score >= 1.0:
            return "Hygiene & Best Practice (P3)"
        return "Informational (P4)"

    @classmethod
    def generate_recommendations(cls, findings: List[Union[Dict[str, Any], Any]]) -> List[Dict[str, Any]]:
        """
        Groups and ranks defensive remediation guidance by priority.
        Preserves legacy dictionary contract for reporting and API consumption while
        including standardized remediation fields.
        """
        recommendations = []
        seen_remediations = set()

        sorted_findings = sorted(
            findings,
            key=lambda x: x.get("risk_score", 0.0) if isinstance(x, dict) else getattr(x, "risk_score", 0.0),
            reverse=True
        )

        for item in sorted_findings:
            if hasattr(item, "to_dict"):
                data = item.to_dict()
            elif isinstance(item, dict):
                data = item
            else:
                continue

            remediation_text = data.get("remediation", "").strip()
            if not remediation_text or remediation_text in seen_remediations:
                continue

            seen_remediations.add(remediation_text)

            severity = str(data.get("severity", "Info")).capitalize()
            score = float(data.get("risk_score", 0.0))
            priority = cls.determine_priority(severity, score)
            finding_id = data.get("finding_id") or data.get("id", "")
            asm_id = data.get("assessment_id")
            rem_id = f"REM-{uuid.uuid4().hex[:8].upper()}"

            recommendations.append({
                "remediation_id": rem_id,
                "finding_id": finding_id,
                "assessment_id": asm_id,
                "recommendation": remediation_text,
                "priority": priority,
                "verification_method": f"Verify port {data.get('port', 0)} / service mitigation via repeat non-destructive probe",
                "status": "open",
                "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                # Legacy fields for reports
                "finding_title": data.get("title", ""),
                "affected_port": data.get("port", 0),
                "severity": severity,
                "risk_score": score,
                "remediation": remediation_text,
                "references": data.get("references", [])
            })

        return recommendations

    @classmethod
    def generate_remediations(cls, findings: List[Union[Dict[str, Any], Any]]) -> List[Remediation]:
        """Returns structured Remediation instances for persistence."""
        recs = cls.generate_recommendations(findings)
        return [Remediation.from_dict(r) for r in recs]


__all__ = ["Remediation", "RemediationEngine"]
