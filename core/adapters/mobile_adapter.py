from typing import Dict, Any, Optional
from core.interfaces import BaseAdapter
from modules.mobile_assessment.mobile_assessment import MobileAssessment
from core.logger_adapter import LoggerAdapter
from core.persistence import PersistenceManager
from core.finding import Finding
from core.evidence import Evidence


class MobileAdapter(BaseAdapter):
    """
    Adapter integrating Android Mobile Security Assessment into the Core Assessment architecture.
    Decoupled from direct database manipulation.
    """

    def __init__(self, persistence: Optional[PersistenceManager] = None, db_file: Optional[str] = None):
        self.assessment = MobileAssessment()
        self.logger = LoggerAdapter()
        self.persistence = persistence
        self.db_file = db_file
        if not self.persistence and db_file:
            self.persistence = PersistenceManager(db_file=db_file)

    def name(self) -> str:
        return "mobile_assessment"

    def is_available(self) -> bool:
        return self.assessment.adb.is_available()

    def execute(
        self,
        device_id: Optional[str] = None,
        target: str = "Local Android Device",
        **kwargs
    ) -> Dict[str, Any]:
        """
        Executes mobile security assessment against connected Android device,
        returns standardized structured result summary, and optionally persists findings
        if a persistence manager was provided for standalone usage.
        """
        self.logger.info(f"Initiating Mobile Security Assessment on: {target}")

        try:
            result = self.assessment.run_assessment(device_id=device_id, target=target)

            # Optional persistence if explicitly configured for standalone adapter execution
            if self.persistence and result.get("status") == "success":
                for finding_dict in result.get("findings", []):
                    try:
                        finding_obj = Finding.from_dict(finding_dict)
                        self.persistence.save_finding(finding_obj)
                    except Exception as persist_err:
                        self.logger.warning(f"Error persisting mobile finding: {persist_err}")

                for evid_dict in result.get("evidence", []):
                    try:
                        evid_obj = Evidence.from_dict(evid_dict)
                        self.persistence.save_evidence(evid_obj)
                    except Exception as persist_err:
                        self.logger.warning(f"Error persisting mobile evidence: {persist_err}")

            # Standardize return dictionary
            standardized = dict(result)
            standardized.update({
                "assets": result.get("devices", []) + result.get("applications", []),
                "errors": [],
                "metadata": {
                    "device_id": device_id,
                    "target": target,
                    "devices_count": len(result.get("devices", [])),
                    "applications_count": len(result.get("applications", []))
                }
            })
            return standardized

        except Exception as err:
            self.logger.error(f"Error during Mobile Adapter execution: {err}")
            return {
                "status": "error",
                "target": target,
                "error": str(err),
                "errors": [str(err)],
                "assets": [],
                "devices": [],
                "applications": [],
                "findings": [],
                "evidence": [],
                "summary": {"total_findings": 0},
                "metadata": {"device_id": device_id},
                "reports": {}
            }


__all__ = ["MobileAdapter"]
