import time
from datetime import datetime
from typing import Dict, Any, Optional, List, Union
from core.interfaces import BaseAdapter
from core.adapters.network_adapter import NetworkAdapter
from core.adapters.vulnerability_adapter import VulnerabilityAdapter
from core.adapters.web_adapter import WebAdapter
from core.adapters.password_adapter import PasswordAdapter
from core.adapters.wifi_adapter import WiFiAdapter
from core.logger_adapter import LoggerAdapter
from core.persistence import PersistenceManager
from core.assessment import Assessment
from core.evidence import Evidence
from core.finding import Finding
from core.unified_report import UnifiedReportGenerator
from modules.network_recon.network_inventory import NetworkAsset


class AssessmentManager:
    """
    Central orchestrator for the Unified Penetration Testing Framework.
    Coordinates end-to-end security assessments across Part 1 (Reconnaissance),
    Part 2 (Vulnerability Analysis), Part 3 (Evidence, Risk, Remediation & Unified Reporting),
    and Part 4 (Passive Wireless Security Assessment).
    """

    def __init__(self, db_file: str = None):
        self.logger = LoggerAdapter()
        self.persistence = PersistenceManager(db_file=db_file)
        self.report_generator = UnifiedReportGenerator()
        self.adapters: Dict[str, BaseAdapter] = {}

        # Register Domain Adapters
        self.register_adapter(NetworkAdapter(db_file=db_file))
        self.register_adapter(VulnerabilityAdapter(db_file=db_file))
        self.register_adapter(WebAdapter())
        self.register_adapter(PasswordAdapter())
        self.register_adapter(WiFiAdapter(db_file=db_file))

    def register_adapter(self, adapter: BaseAdapter):
        """Register a module adapter."""
        self.adapters[adapter.name()] = adapter
        self.logger.info(f"Registered adapter: {adapter.name()}")

    def get_adapter(self, name: str) -> Optional[BaseAdapter]:
        """Get an adapter by name."""
        return self.adapters.get(name)

    def list_adapters(self) -> List[str]:
        """List all registered adapter names."""
        return list(self.adapters.keys())

    # -------------------------------------------------------------
    # Part 1 Methods (Network Reconnaissance)
    # -------------------------------------------------------------

    def discover_hosts(self, target: str) -> List[str]:
        """Perform host discovery using NetworkAdapter."""
        network_adapter: Optional[NetworkAdapter] = self.adapters.get("network_recon")
        if network_adapter:
            return network_adapter.discover_hosts(target)
        raise RuntimeError("Network reconnaissance adapter is not registered.")

    def run_recon(self, target: str, start_port: int, end_port: int) -> Dict[str, Any]:
        """Run network reconnaissance scan."""
        network_adapter = self.adapters.get("network_recon")
        if network_adapter:
            return network_adapter.execute(target=target, start_port=start_port, end_port=end_port)
        raise RuntimeError("Network reconnaissance adapter is not registered.")

    # -------------------------------------------------------------
    # Part 2 Methods (Vulnerability Assessment)
    # -------------------------------------------------------------

    def run_vulnerability_assessment(self, target: str, scan_results: List[Any]) -> Dict[str, Any]:
        """Run vulnerability assessment on provided reconnaissance assets."""
        vuln_adapter = self.adapters.get("vulnerability_assessment")
        if vuln_adapter:
            return vuln_adapter.execute(target=target, scan_results=scan_results)
        raise RuntimeError("Vulnerability assessment adapter is not registered.")

    def run_full_assessment(self, target: str, start_port: int, end_port: int) -> Dict[str, Any]:
        """
        Executes end-to-end pipeline:
        Target Validation -> Host Discovery -> Port Scan -> Service/OS Detection
        -> NetworkAsset -> Vulnerability Assessment -> CVE & Config Checks
        -> Risk Scoring -> Database -> Comprehensive Reports.
        """
        self.logger.info(f"Starting Full Security Assessment on {target} ({start_port}-{end_port})")

        # 1. Run Reconnaissance (Part 1)
        recon_result = self.run_recon(target=target, start_port=start_port, end_port=end_port)
        if recon_result.get("status") != "success":
            return recon_result

        scan_results = recon_result.get("results", [])

        # 2. Run Vulnerability & Security Assessment (Part 2)
        vuln_result = self.run_vulnerability_assessment(target=target, scan_results=scan_results)

        # Print Consolidated Summary to Console
        vuln_adapter: Optional[VulnerabilityAdapter] = self.adapters.get("vulnerability_assessment")
        if vuln_adapter and vuln_result.get("status") == "success":
            vuln_adapter.scanner.print_results(vuln_result.get("findings", []))

            print("\n" + "=" * 70)
            print("ASSESSMENT REPORTS")
            print("=" * 70)
            recon_reps = recon_result.get("reports", {})
            vuln_reps = vuln_result.get("reports", {})
            print(f"Recon JSON Report         : {recon_reps.get('json')}")
            print(f"Recon CSV Report          : {recon_reps.get('csv')}")
            print(f"Recon HTML Report         : {recon_reps.get('html')}")
            print(f"Vulnerability JSON Report : {vuln_reps.get('json')}")
            print(f"Vulnerability CSV Report  : {vuln_reps.get('csv')}")
            print(f"Vulnerability HTML Report : {vuln_reps.get('html')}")
            print("=" * 70)

        return {
            "status": "success",
            "target": target,
            "reconnaissance": recon_result,
            "vulnerability_assessment": vuln_result
        }

    def run_web_assessment(self, target: str, port: int = 80) -> Dict[str, Any]:
        """Run web application security assessment."""
        web_adapter = self.adapters.get("web_assessment")
        if web_adapter:
            return web_adapter.execute(target=target, port=port)
        raise RuntimeError("Web assessment adapter is not registered.")

    def run_password_assessment(
        self,
        target: str,
        password: str = "",
        service: str = "ssh",
        policy: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Run safe password policy and strength assessment."""
        pwd_adapter = self.adapters.get("password_assessment")
        if pwd_adapter:
            return pwd_adapter.execute(target=target, password=password, service=service, policy=policy)
        raise RuntimeError("Password assessment adapter is not registered.")

    def run_wifi_assessment(
        self,
        interface: Optional[str] = None,
        target: str = "Local Wireless Environment"
    ) -> Dict[str, Any]:
        """Run passive Wi-Fi security and configuration assessment."""
        wifi_adapter = self.adapters.get("wifi_assessment")
        if wifi_adapter:
            return wifi_adapter.execute(interface=interface, target=target)
        raise RuntimeError("Wi-Fi assessment adapter is not registered.")


    # -------------------------------------------------------------
    # Part 3 Methods (Complete End-to-End Network Assessment Lifecycle)
    # -------------------------------------------------------------

    def run_complete_network_assessment(
        self,
        target: str,
        start_port: int = 1,
        end_port: int = 1000
    ) -> Assessment:
        """
        Executes the Unified Complete Network Penetration Testing Workflow:
        1. Initializes Assessment lifecycle object.
        2. Validates target and executes network reconnaissance.
        3. Collects NetworkAssets and extracts open port / banner evidence.
        4. Executes Vulnerability & Security Configuration Assessment.
        5. Correlates Findings with technical Evidence.
        6. Aggregates multi-factor risk summary and prioritizes defensive remediation.
        7. Persists Assessment, Findings, and Evidence into SQLite database.
        8. Generates Unified Reports in JSON, CSV, and responsive HTML.
        9. Gracefully handles partial failures (e.g. recon pass, vuln failure -> status: PARTIAL).
        """
        assessment = Assessment(target=target)
        self.logger.info(f"Starting Complete Network Assessment [{assessment.id}] against {target} ({start_port}-{end_port})")

        recon_success = False
        vuln_success = False

        # Phase 1: Network Reconnaissance
        try:
            recon_adapter: Optional[NetworkAdapter] = self.adapters.get("network_recon")
            if not recon_adapter:
                raise RuntimeError("Network reconnaissance adapter not registered.")

            recon_result = recon_adapter.execute(target=target, start_port=start_port, end_port=end_port)

            if recon_result.get("status") != "success":
                err_msg = recon_result.get("error", "Reconnaissance failed")
                assessment.fail(f"Reconnaissance Phase Failed: {err_msg}")
                self.persistence.save_assessment(assessment)
                return assessment

            recon_success = True
            raw_assets = recon_result.get("results", [])

            # Ingest assets and create baseline technical evidence
            for item in raw_assets:
                asset_obj = NetworkAsset.from_dict(item) if isinstance(item, dict) else item
                assessment.add_asset(asset_obj)

                # Collect port & banner evidence
                evid_port = Evidence(
                    assessment_id=assessment.id,
                    evidence_type="port_open",
                    source="tcp_syn_connect",
                    description=f"Port {asset_obj.port} confirmed open running {asset_obj.service}",
                    data=f"Host: {asset_obj.host}, Port: {asset_obj.port}, Service: {asset_obj.service}",
                    metadata={"port": asset_obj.port, "protocol": asset_obj.protocol}
                )
                assessment.add_evidence(evid_port)

                if asset_obj.banner and asset_obj.banner not in ("Not Available", "Connection Timed Out", "Connection Refused"):
                    evid_banner = Evidence(
                        assessment_id=assessment.id,
                        evidence_type="service_banner",
                        source="banner_grabber",
                        description=f"Observable banner captured on port {asset_obj.port}",
                        data=asset_obj.banner[:250],
                        metadata={"port": asset_obj.port, "service": asset_obj.service}
                    )
                    assessment.add_evidence(evid_banner)

        except Exception as e:
            self.logger.error(f"Error during reconnaissance phase for {target}: {e}")
            assessment.fail(f"Reconnaissance error: {str(e)}")
            self.persistence.save_assessment(assessment)
            return assessment

        # Phase 2: Vulnerability & Configuration Assessment
        try:
            vuln_adapter: Optional[VulnerabilityAdapter] = self.adapters.get("vulnerability_assessment")
            if not vuln_adapter:
                raise RuntimeError("Vulnerability adapter not registered.")

            findings_objs = vuln_adapter.scanner.scan_to_findings(assessment.assets, target_ip=target)
            vuln_success = True

            # Ingest findings and link finding-specific evidence
            for finding in findings_objs:
                assessment.add_finding(finding)

                # Create evidence record for the specific finding
                evid_finding = Evidence(
                    assessment_id=assessment.id,
                    finding_id=finding.id,
                    evidence_type="vulnerability_observation",
                    source=finding.module,
                    description=f"Observable evidence for {finding.title}",
                    data=finding.evidence,
                    metadata={
                        "port": finding.port,
                        "category": finding.category,
                        "cve_id": finding.cve_id,
                        "risk_score": finding.risk_score
                    }
                )
                assessment.add_evidence(evid_finding)

        except Exception as e:
            self.logger.error(f"Error during vulnerability assessment phase for {target}: {e}")
            assessment.summary["vuln_error"] = str(e)

        # Phase 3: Finalize Assessment Lifecycle
        if recon_success and vuln_success:
            assessment.complete(status="COMPLETED")
        elif recon_success and not vuln_success:
            assessment.complete(status="PARTIAL")
        else:
            assessment.fail("Assessment encountered critical stage failures.")

        # Phase 4: Persistence
        try:
            # Save Assessment
            self.persistence.save_assessment(assessment)

            # Save Findings
            for finding in assessment.findings:
                self.persistence.save_finding(finding)

            # Save Evidence Records
            for evid in assessment.evidence:
                self.persistence.save_evidence(evid)

        except Exception as e:
            self.logger.error(f"Error persisting assessment {assessment.id}: {e}")

        # Phase 5: Unified Multi-Format Reporting
        try:
            json_report = self.report_generator.generate_json(assessment)
            csv_report = self.report_generator.generate_csv(assessment)
            html_report = self.report_generator.generate_html(assessment)

            assessment.reports = {
                "json": json_report,
                "csv": csv_report,
                "html": html_report
            }
        except Exception as e:
            self.logger.error(f"Error generating reports for {assessment.id}: {e}")

        self.logger.info(
            f"Assessment [{assessment.id}] finalized. Status: {assessment.status}. "
            f"Assets: {len(assessment.assets)}, Findings: {len(assessment.findings)}, Evidence: {len(assessment.evidence)}"
        )

        return assessment

    def get_assessment_history(self, target: Optional[str] = None) -> List[Dict[str, Any]]:
        """Retrieve historical assessment records."""
        return self.persistence.get_assessment_history(target=target)
