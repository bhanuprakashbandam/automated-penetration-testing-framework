from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, Any, Optional
import uuid


@dataclass
class Evidence:
    """
    Structured representation of observable technical evidence collected during assessment.
    Strictly collects non-sensitive technical data (e.g. open ports, banners, HTTP headers, version cues).
    """
    id: str = field(default_factory=lambda: f"EVID-{uuid.uuid4().hex[:8].upper()}")
    assessment_id: str = "ASSESSMENT-DEFAULT"
    finding_id: Optional[str] = None
    evidence_type: str = "banner"  # port_open, banner, http_header, version_signature, config_observation
    source: str = "network_probe"  # network_probe, http_request, service_fingerprint, banner_grabber
    description: str = ""
    data: str = ""
    timestamp: str = field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Convert evidence to dictionary."""
        return {
            "id": self.id,
            "assessment_id": self.assessment_id,
            "finding_id": self.finding_id,
            "evidence_type": self.evidence_type,
            "source": self.source,
            "description": self.description,
            "data": self.data,
            "timestamp": self.timestamp,
            "metadata": self.metadata
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Evidence":
        """Construct Evidence from dictionary."""
        return cls(
            id=data.get("id", f"EVID-{uuid.uuid4().hex[:8].upper()}"),
            assessment_id=data.get("assessment_id", "ASSESSMENT-DEFAULT"),
            finding_id=data.get("finding_id"),
            evidence_type=data.get("evidence_type", "banner"),
            source=data.get("source", "network_probe"),
            description=data.get("description", ""),
            data=data.get("data", ""),
            timestamp=data.get("timestamp", datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
            metadata=data.get("metadata", {})
        )
