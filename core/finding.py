from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import Dict, Any, Optional, List
import uuid
from modules.network_recon.network_inventory import NetworkAsset


@dataclass
class Finding:
    """
    Standard core finding representation across assessment domains.
    Supports network vulnerabilities, configuration issues, and security advisories.
    """
    id: str = field(default_factory=lambda: f"FIND-{uuid.uuid4().hex[:8].upper()}")
    assessment_id: str = "ASSESSMENT-DEFAULT"
    target: str = "127.0.0.1"
    host: str = "127.0.0.1"
    port: int = 0
    protocol: str = "tcp"
    module: str = "vulnerability_assessment"
    category: str = "Vulnerability"  # Vulnerability, Configuration, Information Disclosure, Policy
    title: str = ""
    description: str = ""
    severity: str = "Info"  # Info, Low, Medium, High, Critical
    risk_score: float = 0.0
    evidence: str = ""
    remediation: str = ""
    cve_id: Optional[str] = None
    references: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    timestamp: str = field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

    def to_dict(self) -> Dict[str, Any]:
        """Convert finding to standard dictionary format."""
        return {
            "id": self.id,
            "assessment_id": self.assessment_id,
            "target": self.target,
            "host": self.host,
            "port": self.port,
            "protocol": self.protocol,
            "module": self.module,
            "category": self.category,
            "title": self.title,
            "description": self.description,
            "severity": self.severity,
            "risk_score": self.risk_score,
            "evidence": self.evidence,
            "remediation": self.remediation,
            "cve_id": self.cve_id,
            "references": self.references,
            "metadata": self.metadata,
            "timestamp": self.timestamp
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Finding":
        """Construct a Finding instance from dictionary data."""
        return cls(
            id=data.get("id", f"FIND-{uuid.uuid4().hex[:8].upper()}"),
            assessment_id=data.get("assessment_id", "ASSESSMENT-DEFAULT"),
            target=data.get("target", "127.0.0.1"),
            host=data.get("host", data.get("target", "127.0.0.1")),
            port=int(data.get("port", 0)),
            protocol=data.get("protocol", "tcp"),
            module=data.get("module", "vulnerability_assessment"),
            category=data.get("category", "Vulnerability"),
            title=data.get("title", ""),
            description=data.get("description", ""),
            severity=data.get("severity", "Info"),
            risk_score=float(data.get("risk_score", 0.0)),
            evidence=data.get("evidence", ""),
            remediation=data.get("remediation", ""),
            cve_id=data.get("cve_id"),
            references=data.get("references", []),
            metadata=data.get("metadata", {}),
            timestamp=data.get("timestamp", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        )


__all__ = ["Finding", "NetworkAsset"]
