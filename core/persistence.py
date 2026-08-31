from typing import List, Dict, Any, Union, Optional
from modules.network_recon.database import Database


class PersistenceManager:
    """
    Core persistence manager bridging domain results with persistent storage.
    Supports network reconnaissance results, vulnerability findings, unified assessments, and evidence.
    """

    def __init__(self, db_file: str = None):
        self.db = Database(db_file=db_file)

    def save_network_result(self, target: str, result: Union[Dict[str, Any], Any]):
        """Persist a network reconnaissance asset/result."""
        self.db.save(target, result)

    def get_network_results(self, target: str) -> List[Dict[str, Any]]:
        """Retrieve stored reconnaissance results for target."""
        return self.db.get_results_by_target(target)

    def save_finding(self, finding: Union[Dict[str, Any], Any]):
        """Persist a vulnerability finding."""
        self.db.save_finding(finding)

    def get_findings(self, target: str) -> List[Dict[str, Any]]:
        """Retrieve stored vulnerability findings for target."""
        return self.db.get_findings_by_target(target)

    def get_all_findings(self) -> List[Dict[str, Any]]:
        """Retrieve all stored vulnerability findings."""
        return self.db.get_all_findings()

    def save_assessment(self, assessment: Union[Dict[str, Any], Any]):
        """Persist a complete unified assessment."""
        self.db.save_assessment(assessment)

    def get_assessment(self, assessment_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve a specific assessment by ID."""
        return self.db.get_assessment(assessment_id)

    def get_assessment_history(self, target: Optional[str] = None) -> List[Dict[str, Any]]:
        """Retrieve historical assessments."""
        return self.db.get_assessment_history(target=target)

    def save_evidence(self, evidence_item: Union[Dict[str, Any], Any]):
        """Persist a technical evidence record."""
        self.db.save_evidence(evidence_item)

    def get_evidence(self, assessment_id: str) -> List[Dict[str, Any]]:
        """Retrieve all evidence records for an assessment."""
        return self.db.get_evidence_by_assessment(assessment_id)

    def get_evidence_for_finding(self, finding_id: str) -> List[Dict[str, Any]]:
        """Retrieve evidence linked to a specific finding."""
        return self.db.get_evidence_by_finding(finding_id)

    def close(self):
        """Close database connection."""
        self.db.close()
