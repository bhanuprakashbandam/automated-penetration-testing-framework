from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, Any, Optional, List
import uuid
from modules.network_recon.network_inventory import NetworkAsset


@dataclass
class Finding:
    """
    Standard core finding representation across assessment domains.
    Supports network vulnerabilities, configuration weaknesses, mobile/wifi issues,
    and security advisories.
    """
    finding_id: str = field(default_factory=lambda: f"FIND-{uuid.uuid4().hex[:8].upper()}")
    assessment_id: str = "ASSESSMENT-DEFAULT"
    asset_id: Optional[str] = None
    module: str = "vulnerability_assessment"
    category: str = "Vulnerability"  # Vulnerability, Configuration, Information Disclosure, Policy
    title: str = ""
    description: str = ""
    severity: str = "Info"  # Info, Low, Medium, High, Critical
    confidence: str = "Confirmed"  # Confirmed, High, Medium, Low, Tentative
    risk_score: float = 0.0  # Contextual internal score (0.0 - 10.0), NOT CVSS
    cve_id: Optional[str] = None
    cvss_score: Optional[float] = None  # Standard external CVSS score; strictly None if unavailable
    evidence_ids: List[str] = field(default_factory=list)
    remediation: str = ""
    status: str = "open"  # open, verified, mitigated, accepted, false_positive
    created_at: str = field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

    # Backward compatibility attributes for network & legacy scanners
    target: str = "127.0.0.1"
    host: str = "127.0.0.1"
    port: int = 0
    protocol: str = "tcp"
    evidence: str = ""
    references: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def __init__(
        self,
        finding_id: Optional[str] = None,
        id: Optional[str] = None,
        assessment_id: str = "ASSESSMENT-DEFAULT",
        asset_id: Optional[str] = None,
        module: str = "vulnerability_assessment",
        category: str = "Vulnerability",
        title: str = "",
        description: str = "",
        severity: str = "Info",
        confidence: str = "Confirmed",
        risk_score: float = 0.0,
        cve_id: Optional[str] = None,
        cvss_score: Optional[float] = None,
        evidence_ids: Optional[List[str]] = None,
        remediation: str = "",
        status: str = "open",
        created_at: Optional[str] = None,
        timestamp: Optional[str] = None,
        target: str = "127.0.0.1",
        host: Optional[str] = None,
        port: int = 0,
        protocol: str = "tcp",
        evidence: str = "",
        references: Optional[List[str]] = None,
        metadata: Optional[Dict[str, Any]] = None,
        **kwargs
    ):
        # Support both finding_id and id
        self.finding_id = finding_id or id or f"FIND-{uuid.uuid4().hex[:8].upper()}"
        self.assessment_id = assessment_id
        self.asset_id = asset_id
        self.module = module
        self.category = category
        self.title = title
        self.description = description
        self.severity = severity
        self.confidence = confidence
        self.risk_score = float(risk_score) if risk_score is not None else 0.0
        self.cve_id = cve_id
        self.cvss_score = float(cvss_score) if cvss_score is not None else None
        self.evidence_ids = list(evidence_ids) if evidence_ids is not None else []
        self.remediation = remediation
        self.status = status

        time_val = created_at or timestamp or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.created_at = time_val

        self.target = target
        self.host = host if host is not None else target
        self.port = int(port)
        self.protocol = protocol
        self.evidence = evidence
        self.references = list(references) if references is not None else []
        self.metadata = dict(metadata) if metadata is not None else {}
        if kwargs:
            self.metadata.update(kwargs)

    @property
    def id(self) -> str:
        """Backward-compatible alias for finding_id."""
        return self.finding_id

    @id.setter
    def id(self, value: str):
        self.finding_id = value

    @property
    def timestamp(self) -> str:
        """Backward-compatible alias for created_at."""
        return self.created_at

    @timestamp.setter
    def timestamp(self, value: str):
        self.created_at = value

    def to_dict(self) -> Dict[str, Any]:
        """Convert finding to standard dictionary format with backward-compatible aliases."""
        return {
            "finding_id": self.finding_id,
            "id": self.finding_id,  # backward compatibility alias
            "assessment_id": self.assessment_id,
            "asset_id": self.asset_id,
            "module": self.module,
            "category": self.category,
            "title": self.title,
            "description": self.description,
            "severity": self.severity,
            "confidence": self.confidence,
            "risk_score": self.risk_score,
            "cve_id": self.cve_id,
            "cvss_score": self.cvss_score,
            "evidence_ids": list(self.evidence_ids),
            "remediation": self.remediation,
            "status": self.status,
            "created_at": self.created_at,
            "timestamp": self.created_at,  # backward compatibility alias
            "target": self.target,
            "host": self.host,
            "port": self.port,
            "protocol": self.protocol,
            "evidence": self.evidence,
            "references": list(self.references),
            "metadata": dict(self.metadata)
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Finding":
        """Construct a Finding instance from dictionary data."""
        return cls(
            finding_id=data.get("finding_id") or data.get("id"),
            id=data.get("id") or data.get("finding_id"),
            assessment_id=data.get("assessment_id", "ASSESSMENT-DEFAULT"),
            asset_id=data.get("asset_id"),
            module=data.get("module", "vulnerability_assessment"),
            category=data.get("category", "Vulnerability"),
            title=data.get("title", ""),
            description=data.get("description", ""),
            severity=data.get("severity", "Info"),
            confidence=data.get("confidence", "Confirmed"),
            risk_score=float(data.get("risk_score", 0.0)),
            cve_id=data.get("cve_id"),
            cvss_score=float(data["cvss_score"]) if data.get("cvss_score") is not None else None,
            evidence_ids=data.get("evidence_ids", []),
            remediation=data.get("remediation", ""),
            status=data.get("status", "open"),
            created_at=data.get("created_at") or data.get("timestamp"),
            timestamp=data.get("timestamp") or data.get("created_at"),
            target=data.get("target", "127.0.0.1"),
            host=data.get("host", data.get("target", "127.0.0.1")),
            port=int(data.get("port", 0)),
            protocol=data.get("protocol", "tcp"),
            evidence=data.get("evidence", ""),
            references=data.get("references", []),
            metadata=data.get("metadata", {})
        )


__all__ = ["Finding", "NetworkAsset"]
