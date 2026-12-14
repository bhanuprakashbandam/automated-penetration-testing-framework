import sqlite3
import os
import json
from typing import List, Dict, Any, Union, Optional
from config import Config
from core.persistence import PersistenceManager


class Database:
    """
    Backward-compatible SQLite persistence adapter for network reconnaissance,
    vulnerability scan results, unified assessments, and structured technical evidence.
    Delegates to central core.PersistenceManager while preserving legacy interfaces.
    """

    def __init__(self, db_file: str = None):
        self.db_file = db_file if db_file is not None else Config.DATABASE_FILE
        self.persistence = PersistenceManager(db_file=self.db_file)
        self._ensure_connection()

    def _ensure_connection(self):
        """Ensures an active connection is open."""
        self.connection = self.persistence.conn_mgr.get_connection()
        self.cursor = self.connection.cursor()
        self._is_closed = False

    def create_tables(self):
        """Creates tables using central schema."""
        self._ensure_connection()

    def create_table(self):
        """Backward-compatible alias for create_tables()."""
        self.create_tables()

    # -------------------------------------------------------------
    # Part 1 Methods: Reconnaissance Assets
    # -------------------------------------------------------------

    def save(self, ip: str, result: Union[Dict[str, Any], Any]):
        """Saves a reconnaissance scan result dictionary or NetworkAsset."""
        self.persistence.save_network_result(ip, result)

    def get_results_by_target(self, ip: str) -> List[Dict[str, Any]]:
        """Query all stored scan results for a specific target IP."""
        return self.persistence.get_network_results(ip)

    def get_all_results(self) -> List[Dict[str, Any]]:
        """Query all stored scan results across all targets."""
        return self.persistence.get_all_network_results()

    # -------------------------------------------------------------
    # Part 2 Methods: Vulnerability Findings
    # -------------------------------------------------------------

    def save_finding(self, finding: Union[Dict[str, Any], Any]):
        """Saves a vulnerability finding."""
        self.persistence.save_finding(finding)

    def get_findings_by_target(self, ip: str) -> List[Dict[str, Any]]:
        """Query all vulnerability findings for a specific target IP."""
        return self.persistence.get_findings(ip)

    def get_all_findings(self) -> List[Dict[str, Any]]:
        """Query all vulnerability findings in the database."""
        return self.persistence.get_all_findings()

    # -------------------------------------------------------------
    # Part 3 Methods: Assessments & Evidence
    # -------------------------------------------------------------

    def save_assessment(self, assessment: Union[Dict[str, Any], Any]):
        """Saves or updates an Assessment record."""
        self.persistence.save_assessment(assessment)

    def get_assessment(self, assessment_id: str) -> Optional[Dict[str, Any]]:
        """Query a single assessment by ID."""
        return self.persistence.get_assessment(assessment_id)

    def get_assessment_history(self, target: Optional[str] = None) -> List[Dict[str, Any]]:
        """Query assessment history, optionally filtered by target."""
        return self.persistence.get_assessment_history(target=target)

    def save_evidence(self, evidence_item: Union[Dict[str, Any], Any]):
        """Saves a technical evidence record."""
        self.persistence.save_evidence(evidence_item)

    def get_evidence_by_assessment(self, assessment_id: str) -> List[Dict[str, Any]]:
        """Query all evidence records for a given assessment."""
        return self.persistence.get_evidence(assessment_id)

    def get_evidence_by_finding(self, finding_id: str) -> List[Dict[str, Any]]:
        """Query all evidence linked to a specific finding."""
        return self.persistence.get_evidence_for_finding(finding_id)

    def close(self):
        """Closes the database connection safely."""
        self.persistence.close()
        self._is_closed = True


__all__ = ["Database"]