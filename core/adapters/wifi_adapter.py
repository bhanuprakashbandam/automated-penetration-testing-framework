from typing import Dict, Any, Optional
from core.interfaces import BaseAdapter
from modules.wifi_assessment.wifi_assessment import WiFiAssessment
from modules.network_recon.database import Database
from modules.network_recon.logger import Logger
from core.finding import Finding
from core.evidence import Evidence


class WiFiAdapter(BaseAdapter):
    """
    Adapter integrating Passive Wi-Fi Security Assessment into the Core Assessment architecture.
    """

    def __init__(self, db_file: str = None):
        self.assessment = WiFiAssessment()
        self.database = Database(db_file=db_file)
        self.logger = Logger()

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
        Executes passive Wi-Fi security assessment, persists findings and evidence to database,
        and returns structured result summary.
        """
        self.logger.info(f"Initiating Wi-Fi Security Assessment on: {target}")

        try:
            result = self.assessment.run_assessment(interface=interface, target=target)

            # Persist findings to database
            if result.get("status") == "success":
                for finding_dict in result.get("findings", []):
                    try:
                        finding_obj = Finding.from_dict(finding_dict)
                        self.database.save_finding(finding_obj)
                    except Exception as persist_err:
                        self.logger.warning(f"Error persisting Wi-Fi finding to DB: {persist_err}")

                for evid_dict in result.get("evidence", []):
                    try:
                        evid_obj = Evidence.from_dict(evid_dict)
                        self.database.save_evidence(evid_obj)
                    except Exception as persist_err:
                        self.logger.warning(f"Error persisting Wi-Fi evidence to DB: {persist_err}")

            return result

        except Exception as err:
            self.logger.error(f"Error during Wi-Fi Adapter execution: {err}")
            return {
                "status": "error",
                "target": target,
                "error": str(err),
                "interfaces": [],
                "networks": [],
                "findings": [],
                "evidence": [],
                "summary": {"total_findings": 0},
                "reports": {}
            }
        finally:
            self.database.close()
