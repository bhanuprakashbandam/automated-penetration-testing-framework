from typing import Dict, Any, Optional
from core.interfaces import BaseAdapter
from modules.wifi_assessment.wifi_assessment import WiFiAssessment
from core.logger_adapter import LoggerAdapter
from core.persistence import PersistenceManager
from core.finding import Finding
from core.evidence import Evidence


class WiFiAdapter(BaseAdapter):
    """
    Adapter integrating Passive Wi-Fi Security Assessment into the Core Assessment architecture.
    Decoupled from direct database manipulation.
    """

    def __init__(self, persistence: Optional[PersistenceManager] = None, db_file: Optional[str] = None):
        self.assessment = WiFiAssessment()
        self.logger = LoggerAdapter()
        self.persistence = persistence
        self.db_file = db_file
        if not self.persistence and db_file:
            self.persistence = PersistenceManager(db_file=db_file)

    def name(self) -> str:
        return "wifi_assessment"

    def is_available(self) -> bool:
        return True

    def execute(
        self,
        interface: Optional[str] = None,
        target: str = "Local Wireless Environment",
        **kwargs
    ) -> Dict[str, Any]:
        """
        Executes passive Wi-Fi security assessment, returns standardized structured result summary,
        and optionally persists findings if a persistence manager was provided for standalone usage.
        """
        self.logger.info(f"Initiating Wi-Fi Security Assessment on: {target}")

        try:
            result = self.assessment.run_assessment(interface=interface, target=target)

            # Optional persistence if explicitly configured for standalone adapter execution
            if self.persistence and result.get("status") == "success":
                for finding_dict in result.get("findings", []):
                    try:
                        finding_obj = Finding.from_dict(finding_dict)
                        self.persistence.save_finding(finding_obj)
                    except Exception as persist_err:
                        self.logger.warning(f"Error persisting Wi-Fi finding: {persist_err}")

                for evid_dict in result.get("evidence", []):
                    try:
                        evid_obj = Evidence.from_dict(evid_dict)
                        self.persistence.save_evidence(evid_obj)
                    except Exception as persist_err:
                        self.logger.warning(f"Error persisting Wi-Fi evidence: {persist_err}")

            # Standardize return dictionary
            standardized = dict(result)
            standardized.update({
                "assets": result.get("networks", []),
                "errors": [],
                "metadata": {
                    "interface": interface,
                    "target": target,
                    "interfaces_count": len(result.get("interfaces", [])),
                    "networks_count": len(result.get("networks", []))
                }
            })
            return standardized

        except Exception as err:
            self.logger.error(f"Error during Wi-Fi Adapter execution: {err}")
            return {
                "status": "error",
                "target": target,
                "error": str(err),
                "errors": [str(err)],
                "assets": [],
                "interfaces": [],
                "networks": [],
                "findings": [],
                "evidence": [],
                "summary": {"total_findings": 0},
                "metadata": {"interface": interface},
                "reports": {}
            }


__all__ = ["WiFiAdapter"]
