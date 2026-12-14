from typing import List, Dict, Any, Union, Optional
from database.connection import DatabaseConnection
from core.repositories.assessment_repository import AssessmentRepository
from core.repositories.asset_repository import AssetRepository
from core.repositories.finding_repository import FindingRepository
from core.repositories.evidence_repository import EvidenceRepository
from core.repositories.remediation_repository import RemediationRepository
from core.repositories.vulnerability_repository import VulnerabilityRepository


class PersistenceManager:
    """
    Central persistence orchestrator for SurakshaNetra.
    Decoupled from individual assessment modules and delegating to dedicated domain repositories.
    """

    def __init__(self, db_file: Optional[str] = None):
        self.conn_mgr = DatabaseConnection(db_file=db_file)
        self.assessments = AssessmentRepository(self.conn_mgr)
        self.assets = AssetRepository(self.conn_mgr)
        self.findings = FindingRepository(self.conn_mgr)
        self.evidence = EvidenceRepository(self.conn_mgr)
        self.remediations = RemediationRepository(self.conn_mgr)
        self.vulnerabilities = VulnerabilityRepository(self.conn_mgr)

    # -------------------------------------------------------------
    # Network Assets & Scan Results (Part 1 Compatibility)
    # -------------------------------------------------------------

    def save_network_result(self, target: str, result: Union[Dict[str, Any], Any], assessment_id: Optional[str] = None):
        """Persist a network reconnaissance asset/result."""
        self.assets.save_legacy_scan_result(target, result, assessment_id=assessment_id)

    def get_network_results(self, target: str) -> List[Dict[str, Any]]:
        """Retrieve stored reconnaissance results for target."""
        return self.assets.get_results_by_target(target)

    def get_all_network_results(self) -> List[Dict[str, Any]]:
        """Retrieve all stored reconnaissance results across all targets."""
        return self.assets.get_all_results()

    # -------------------------------------------------------------
    # Normalized Assets & Services
    # -------------------------------------------------------------

    def save_asset(self, asset: Union[Dict[str, Any], Any], assessment_id: Optional[str] = None) -> str:
        """Persist a discovered Asset entity."""
        return self.assets.save_asset(asset, assessment_id=assessment_id)

    def save_service(self, service: Union[Dict[str, Any], Any], asset_id: str, assessment_id: Optional[str] = None):
        """Persist a service discovered on an asset."""
        self.assets.save_service(service, asset_id=asset_id, assessment_id=assessment_id)

    def get_assets_by_assessment(self, assessment_id: str) -> List[Dict[str, Any]]:
        """Retrieve all assets for an assessment."""
        return self.assets.get_assets_by_assessment(assessment_id)

    def get_services_by_asset(self, asset_id: str) -> List[Dict[str, Any]]:
        """Retrieve all services for an asset."""
        return self.assets.get_services_by_asset(asset_id)

    # -------------------------------------------------------------
    # Vulnerability Findings (Part 2 Compatibility & Standardized)
    # -------------------------------------------------------------

    def save_finding(self, finding: Union[Dict[str, Any], Any]):
        """Persist a vulnerability finding."""
        self.findings.save(finding)

    def save_findings(self, findings: List[Union[Dict[str, Any], Any]]):
        """Batch persist vulnerability findings."""
        self.findings.save_many(findings)

    def get_findings(self, target: str) -> List[Dict[str, Any]]:
        """Retrieve stored vulnerability findings for target."""
        return self.findings.get_by_target(target)

    def get_all_findings(self) -> List[Dict[str, Any]]:
        """Retrieve all stored vulnerability findings."""
        return self.findings.get_all()

    def get_findings_by_assessment(self, assessment_id: str) -> List[Dict[str, Any]]:
        """Retrieve all findings linked to an assessment."""
        return self.findings.get_by_assessment(assessment_id)

    # -------------------------------------------------------------
    # Assessments & Modules (Part 3 Compatibility & Standardized)
    # -------------------------------------------------------------

    def save_assessment(self, assessment: Union[Dict[str, Any], Any]):
        """Persist a complete unified assessment."""
        self.assessments.save(assessment)

    def get_assessment(self, assessment_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve a specific assessment by ID."""
        return self.assessments.get_by_id(assessment_id)

    def get_assessment_history(self, target: Optional[str] = None) -> List[Dict[str, Any]]:
        """Retrieve historical assessments."""
        return self.assessments.get_history(target=target)

    def record_module_execution(
        self,
        assessment_id: str,
        module_name: str,
        status: str,
        started_at: Optional[str] = None,
        completed_at: Optional[str] = None,
        error_message: Optional[str] = None
    ):
        """Record status of an assessment module execution."""
        self.assessments.save_module_execution(
            assessment_id=assessment_id,
            module_name=module_name,
            status=status,
            started_at=started_at,
            completed_at=completed_at,
            error_message=error_message
        )

    def get_module_executions(self, assessment_id: str) -> List[Dict[str, Any]]:
        """Retrieve all module executions for an assessment."""
        return self.assessments.get_module_executions(assessment_id)

    # -------------------------------------------------------------
    # Technical Evidence (Part 3 Compatibility & Standardized)
    # -------------------------------------------------------------

    def save_evidence(self, evidence_item: Union[Dict[str, Any], Any]):
        """Persist a technical evidence record."""
        self.evidence.save(evidence_item)

    def save_evidence_items(self, evidence_items: List[Union[Dict[str, Any], Any]]):
        """Batch persist technical evidence records."""
        self.evidence.save_many(evidence_items)

    def get_evidence(self, assessment_id: str) -> List[Dict[str, Any]]:
        """Retrieve all evidence records for an assessment."""
        return self.evidence.get_by_assessment(assessment_id)

    def get_evidence_for_finding(self, finding_id: str) -> List[Dict[str, Any]]:
        """Retrieve evidence linked to a specific finding."""
        return self.evidence.get_by_finding(finding_id)

    # -------------------------------------------------------------
    # Remediations
    # -------------------------------------------------------------

    def save_remediation(self, remediation: Union[Dict[str, Any], Any]):
        """Persist a defensive remediation action."""
        self.remediations.save(remediation)

    def save_remediations(self, remediations: List[Union[Dict[str, Any], Any]]):
        """Batch persist remediation actions."""
        self.remediations.save_many(remediations)

    def get_remediations(self, assessment_id: str) -> List[Dict[str, Any]]:
        """Retrieve all remediations for an assessment."""
        return self.remediations.get_by_assessment(assessment_id)

    def get_remediations_for_finding(self, finding_id: str) -> List[Dict[str, Any]]:
        """Retrieve remediations linked to a finding."""
        return self.remediations.get_by_finding(finding_id)

    # -------------------------------------------------------------
    # Vulnerability Catalog
    # -------------------------------------------------------------

    def save_vulnerability(self, vuln: Union[Dict[str, Any], Any]):
        """Persist a CVE/vulnerability catalog record."""
        self.vulnerabilities.save(vuln)

    def get_vulnerability(self, cve_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve vulnerability definition by CVE."""
        return self.vulnerabilities.get_by_cve(cve_id)

    # -------------------------------------------------------------
    # Lifecycle
    # -------------------------------------------------------------

    def close(self):
        """Close database connection."""
        self.conn_mgr.close()


__all__ = ["PersistenceManager"]
