from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, Any, Optional
import uuid
import json


@dataclass
class Evidence:
    """
    Structured representation of observable technical evidence collected during assessment.
    Strictly describes facts actually observed by the assessment (e.g. open ports, banners,
    HTTP headers, Wi-Fi beacons, ADB properties). Never fabricates data.
    """
    evidence_id: str = field(default_factory=lambda: f"EVID-{uuid.uuid4().hex[:8].upper()}")
    assessment_id: str = "ASSESSMENT-DEFAULT"
    asset_id: Optional[str] = None
    finding_id: Optional[str] = None
    module: str = "network_recon"
    type: str = "banner"  # port_open, banner, http_header, version_signature, config_observation, wireless_observation, mobile_device_profile
    source: str = "network_probe"  # network_probe, http_request, service_fingerprint, banner_grabber, adb, wifi_scanner
    description: str = ""
    raw_value: str = ""
    structured_value: Dict[str, Any] = field(default_factory=dict)
    timestamp: str = field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

    def __init__(
        self,
        evidence_id: Optional[str] = None,
        id: Optional[str] = None,
        assessment_id: str = "ASSESSMENT-DEFAULT",
        asset_id: Optional[str] = None,
        finding_id: Optional[str] = None,
        module: str = "network_recon",
        type: Optional[str] = None,
        evidence_type: Optional[str] = None,
        source: str = "network_probe",
        description: str = "",
        raw_value: Optional[str] = None,
        data: Optional[str] = None,
        structured_value: Optional[Dict[str, Any]] = None,
        metadata: Optional[Dict[str, Any]] = None,
        timestamp: Optional[str] = None,
        **kwargs
    ):
        self.evidence_id = evidence_id or id or f"EVID-{uuid.uuid4().hex[:8].upper()}"
        self.assessment_id = assessment_id
        self.asset_id = asset_id
        self.finding_id = finding_id
        self.module = module
        self.type = type or evidence_type or "banner"
        self.source = source
        self.description = description
        self.raw_value = raw_value if raw_value is not None else (data or "")
        
        struct_val = structured_value if structured_value is not None else (metadata or {})
        self.structured_value = dict(struct_val)
        if kwargs:
            self.structured_value.update(kwargs)

        self.timestamp = timestamp or datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    @property
    def id(self) -> str:
        """Backward-compatible alias for evidence_id."""
        return self.evidence_id

    @id.setter
    def id(self, value: str):
        self.evidence_id = value

    @property
    def evidence_type(self) -> str:
        """Backward-compatible alias for type."""
        return self.type

    @evidence_type.setter
    def evidence_type(self, value: str):
        self.type = value

    @property
    def data(self) -> str:
        """Backward-compatible alias for raw_value."""
        return self.raw_value

    @data.setter
    def data(self, value: str):
        self.raw_value = value

    @property
    def metadata(self) -> Dict[str, Any]:
        """Backward-compatible alias for structured_value."""
        return self.structured_value

    @metadata.setter
    def metadata(self, value: Dict[str, Any]):
        self.structured_value = value

    def to_dict(self) -> Dict[str, Any]:
        """Convert evidence to standard dictionary format with backward-compatible aliases."""
        return {
            "evidence_id": self.evidence_id,
            "id": self.evidence_id,  # backward compatibility alias
            "assessment_id": self.assessment_id,
            "asset_id": self.asset_id,
            "finding_id": self.finding_id,
            "module": self.module,
            "type": self.type,
            "evidence_type": self.type,  # backward compatibility alias
            "source": self.source,
            "description": self.description,
            "raw_value": self.raw_value,
            "data": self.raw_value,  # backward compatibility alias
            "structured_value": dict(self.structured_value),
            "metadata": dict(self.structured_value),  # backward compatibility alias
            "timestamp": self.timestamp
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Evidence":
        """Construct Evidence from dictionary."""
        return cls(
            evidence_id=data.get("evidence_id") or data.get("id"),
            id=data.get("id") or data.get("evidence_id"),
            assessment_id=data.get("assessment_id", "ASSESSMENT-DEFAULT"),
            asset_id=data.get("asset_id"),
            finding_id=data.get("finding_id"),
            module=data.get("module", "network_recon"),
            type=data.get("type") or data.get("evidence_type", "banner"),
            evidence_type=data.get("evidence_type") or data.get("type", "banner"),
            source=data.get("source", "network_probe"),
            description=data.get("description", ""),
            raw_value=data.get("raw_value") if data.get("raw_value") is not None else data.get("data", ""),
            data=data.get("data") if data.get("data") is not None else data.get("raw_value", ""),
            structured_value=data.get("structured_value") if data.get("structured_value") is not None else data.get("metadata", {}),
            metadata=data.get("metadata") if data.get("metadata") is not None else data.get("structured_value", {}),
            timestamp=data.get("timestamp", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        )


__all__ = ["Evidence"]
