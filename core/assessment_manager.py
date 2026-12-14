import time
from datetime import datetime
from typing import Dict, Any, Optional, List, Union

from core.interfaces import BaseAdapter
from core.adapters.network_adapter import NetworkAdapter
from core.adapters.vulnerability_adapter import VulnerabilityAdapter
from core.adapters.web_adapter import WebAdapter
from core.adapters.password_adapter import PasswordAdapter
from core.adapters.wifi_adapter import WiFiAdapter
from core.adapters.mobile_adapter import MobileAdapter
from core.logger_adapter import LoggerAdapter
from core.persistence import PersistenceManager
from core.assessment import Assessment
from core.evidence import Evidence
from core.finding import Finding
from core.unified_report import UnifiedReportGenerator
from core.events import AssessmentEvent, get_event_manager
from core.module_registry import ModuleRegistry
from core.module_runner import ModuleRunner

from modules.network_recon.network_inventory import NetworkAsset
from modules.network_recon.target_validator import TargetValidator


class AssessmentManager:
    """
    Central orchestrator for the Unified Security Assessment Framework.

    Coordinates:
    - Network
    - Vulnerability
    - Web
    - Password
    - Wi-Fi
    - Mobile

    Also manages:
    - Assessment lifecycle
    - Persistence
    - Events
    - Evidence
    - Findings
    - Reports
    - Partial failures
    """

    def __init__(self, db_file: Optional[str] = None):
        self.logger = LoggerAdapter()
        self.persistence = PersistenceManager(db_file=db_file)
        self.report_generator = UnifiedReportGenerator()

        self.adapters: Dict[str, BaseAdapter] = {}
        self.assessments: Dict[str, Assessment] = {}

        # Central event manager
        self.event_manager = get_event_manager()

        self.module_registry = ModuleRegistry()
        self.module_runner = ModuleRunner(self.module_registry)


        # Register domain adapters
        self.register_adapter(
            NetworkAdapter(db_file=db_file)
        )
        

        self.register_adapter(
            VulnerabilityAdapter(
                persistence=self.persistence,
                db_file=db_file
            )
        )

        self.register_adapter(
            WebAdapter()
        )

        self.register_adapter(
            PasswordAdapter()
        )

        self.register_adapter(
            WiFiAdapter(
                persistence=self.persistence,
                db_file=db_file
            )
        )

        self.register_adapter(
            MobileAdapter(
                persistence=self.persistence,
                db_file=db_file
            )
        )

    # -------------------------------------------------------------
    # Adapter Management
    # -------------------------------------------------------------

    def register_adapter(self, adapter: BaseAdapter):
        """Register a module adapter."""

        name = adapter.name()

        if not name:
            raise ValueError("Adapter name cannot be empty.")

        self.adapters[name] = adapter

        if not self.module_registry.is_registered(name):
            self.module_registry.register(
                adapter=adapter,
                module_id=name,
                description=f"{name} security assessment module",
                capabilities=["assessment", "evidence", "findings"],
            )

        self.logger.info(
            f"Registered adapter and module: {name}"
        )

    def get_adapter(self, name: str) -> Optional[BaseAdapter]:
        """Get an adapter by name."""

        return self.adapters.get(name)

    def list_adapters(self) -> List[str]:
        """Return all registered adapter names."""

        return list(self.adapters.keys())

    # -------------------------------------------------------------
    # Event Management
    # -------------------------------------------------------------

    def publish_event(
        self,
        event_type: str,
        assessment_id: str,
        module: Optional[str] = None,
        status: Optional[str] = None,
        progress: Optional[int] = None,
        message: Optional[str] = None,
        data: Optional[Dict[str, Any]] = None,
    ) -> None:
        """
        Publish an assessment event.

        Event failures must never interrupt the actual
        security assessment.
        """

        try:
            event = AssessmentEvent(
                event_type=event_type,
                assessment_id=assessment_id,
                module=module,
                status=status,
                progress=progress,
                message=message,
                data=data,
            )

            self.event_manager.publish(event)

        except Exception as event_error:
            print(f"EVENT ERROR: {event_error}")
            self.logger.error(
                f"Event publication failed: {event_error}"
            )

    # -------------------------------------------------------------
    # Assessment Factory
    # -------------------------------------------------------------

    def create_assessment(
        self,
        target: str,
        scope: Optional[Union[List[str], str]] = None
    ) -> Assessment:
        """Create a new assessment in PENDING state."""

        assessment = Assessment(
            target=target,
            scope=scope,
            status="PENDING"
        )

        self.assessments[assessment.id] = assessment

        return assessment

    def get_assessment(
        self,
        assessment_id: str
    ) -> Optional[Assessment]:
        return self.assessments.get(assessment_id)

    # -------------------------------------------------------------
    # Network Reconnaissance
    # -------------------------------------------------------------

    def discover_hosts(
        self,
        target: str
    ) -> List[str]:

        network_adapter = self.adapters.get(
            "network_recon"
        )

        if network_adapter:
            return network_adapter.discover_hosts(target)

        raise RuntimeError(
            "Network reconnaissance adapter is not registered."
        )
    def run_recon(
        self,
        target: str,
        start_port: int,
        end_port: int
    ) -> Dict[str, Any]:

        result = self.module_runner.run(
            module_id="network_recon",
            target=target,
            options={
                "start_port": start_port,
                "end_port": end_port
            }
        )

        if result.status == "FAILED":
            raise RuntimeError(
                result.error or "Network reconnaissance failed."
            )

        normalized = result.result

        results = normalized.get("assets", [])

       

        return {
        "status": "success",
        "target": target,
        "results": results,
        "evidence": normalized.get("evidence", []),
        "findings": normalized.get("findings", []),
        "errors": normalized.get("errors", []),
        "metadata": normalized.get("metadata", {}),
        "reports": normalized.get("metadata", {}).get(
            "reports",
            {}
    ),
           "total_open_ports": len(results)
}  
    # -------------------------------------------------------------
    # Vulnerability Assessment
    # -------------------------------------------------------------

    def run_vulnerability_assessment(
        self,
        target: str,
        scan_results: List[Any]
    ) -> Dict[str, Any]:

        vuln_adapter = self.adapters.get(
            "vulnerability_assessment"
        )

        if vuln_adapter:
            return vuln_adapter.execute(
                target=target,
                scan_results=scan_results
            )

        raise RuntimeError(
            "Vulnerability assessment adapter is not registered."
        )

    # -------------------------------------------------------------
    # Full Legacy Assessment
    # -------------------------------------------------------------

    def run_full_assessment(
        self,
        target: str,
        start_port: int,
        end_port: int
    ) -> Dict[str, Any]:
        """
        Execute the legacy full network + vulnerability pipeline.
        """

        self.logger.info(
            f"Starting Full Security Assessment on "
            f"{target} ({start_port}-{end_port})"
        )

        recon_result = self.run_recon(
            target=target,
            start_port=start_port,
            end_port=end_port
        )

        if recon_result.get("status") != "success":
            return recon_result

        scan_results = recon_result.get(
            "results",
            []
        )

        vuln_result = self.run_vulnerability_assessment(
            target=target,
            scan_results=scan_results
        )

        vuln_adapter = self.adapters.get(
            "vulnerability_assessment"
        )

        if (
            vuln_adapter
            and vuln_result.get("status") == "success"
        ):
            vuln_adapter.scanner.print_results(
                vuln_result.get("findings", [])
            )

        print("\n" + "=" * 70)
        print("ASSESSMENT REPORTS")
        print("=" * 70)

        recon_reports = recon_result.get(
            "reports",
            {}
        )

        vuln_reports = vuln_result.get(
            "reports",
            {}
        )

        print(
            f"Recon JSON Report         : "
            f"{recon_reports.get('json')}"
        )

        print(
            f"Recon CSV Report          : "
            f"{recon_reports.get('csv')}"
        )

        print(
            f"Recon HTML Report         : "
            f"{recon_reports.get('html')}"
        )

        print(
            f"Vulnerability JSON Report : "
            f"{vuln_reports.get('json')}"
        )

        print(
            f"Vulnerability CSV Report  : "
            f"{vuln_reports.get('csv')}"
        )

        print(
            f"Vulnerability HTML Report : "
            f"{vuln_reports.get('html')}"
        )

        print("=" * 70)

        return {
            "status": "success",
            "target": target,
            "reconnaissance": recon_result,
            "vulnerability_assessment": vuln_result
        }

    # -------------------------------------------------------------
    # Web Assessment
    # -------------------------------------------------------------

    def run_web_assessment(
        self,
        target: str,
        port: int = 80
    ) -> Dict[str, Any]:

        web_adapter = self.adapters.get(
            "web_assessment"
        )

        if web_adapter:
            return web_adapter.execute(
                target=target,
                port=port
            )

        raise RuntimeError(
            "Web assessment adapter is not registered."
        )

    # -------------------------------------------------------------
    # Password Assessment
    # -------------------------------------------------------------

    def run_password_assessment(
        self,
        target: str,
        password: str = "",
        service: str = "ssh",
        policy: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:

        password_adapter = self.adapters.get(
            "password_assessment"
        )

        if password_adapter:
            return password_adapter.execute(
                target=target,
                password=password,
                service=service,
                policy=policy
            )

        raise RuntimeError(
            "Password assessment adapter is not registered."
        )

    # -------------------------------------------------------------
    # Wi-Fi Assessment
    # -------------------------------------------------------------

    def run_wifi_assessment(
        self,
        interface: Optional[str] = None,
        target: str = "Local Wireless Environment"
    ) -> Dict[str, Any]:

        wifi_adapter = self.adapters.get(
            "wifi_assessment"
        )

        if wifi_adapter:
            return wifi_adapter.execute(
                interface=interface,
                target=target
            )

        raise RuntimeError(
            "Wi-Fi assessment adapter is not registered."
        )

    # -------------------------------------------------------------
    # Mobile Assessment
    # -------------------------------------------------------------

    def run_mobile_assessment(
        self,
        device_id: Optional[str] = None,
        target: str = "Local Android Device"
    ) -> Dict[str, Any]:

        mobile_adapter = self.adapters.get(
            "mobile_assessment"
        )

        if mobile_adapter:
            return mobile_adapter.execute(
                device_id=device_id,
                target=target
            )

        raise RuntimeError(
            "Mobile assessment adapter is not registered."
        )

    # -------------------------------------------------------------
    # Complete Network Assessment
    # -------------------------------------------------------------

    def run_complete_network_assessment(
    self,
    target: str,
    start_port: int = 1,
    end_port: int = 65535,
    assessment: Optional[Assessment] = None
     ) -> Assessment:
        """
        Complete network assessment lifecycle.

        Pipeline:

        Validation
            ↓
        Assessment Start
            ↓
        Network Recon
            ↓
        Assets + Services
            ↓
        Evidence
            ↓
        Vulnerability Assessment
            ↓
        Findings
            ↓
        Risk
            ↓
        Remediation
            ↓
        Persistence
            ↓
        Reports
            ↓
        Final Event
        """

        if assessment is None:
            assessment = self.create_assessment(
                target=target
            )
        else:
            self.assessments[assessment.id] = assessment

        self.logger.info(
            f"Initializing Complete Network Assessment "
            f"[{assessment.id}] against {target} "
            f"({start_port}-{end_port})"
        )

        # ---------------------------------------------------------
        # Assessment Started
        # ---------------------------------------------------------

        self.publish_event(
            event_type="assessment_started",
            assessment_id=assessment.id,
            status="PENDING",
            progress=0,
            message=f"Assessment initialized for {target}"
        )

        # ---------------------------------------------------------
        # Target Validation
        # ---------------------------------------------------------

        try:

            target_info = TargetValidator.validate_target(
                target
            )

            target = target_info["target"]
            assessment.target = target

            assessment.start()

            self.persistence.save_assessment(
                assessment
            )

            self.publish_event(
                event_type="assessment_started",
                assessment_id=assessment.id,
                status="RUNNING",
                progress=5,
                message=f"Assessment started for {target}"
            )

        except Exception as validation_error:

            self.logger.error(
                f"Target validation failed for "
                f"{target}: {validation_error}"
            )

            assessment.fail(
                f"Reconnaissance Phase Failed: "
                f"Validation Error: {validation_error}"
            )

            self.persistence.save_assessment(
                assessment
            )

            self.publish_event(
                event_type="assessment_failed",
                assessment_id=assessment.id,
                status="FAILED",
                progress=100,
                message=str(validation_error)
            )

            return assessment

        recon_success = False
        vuln_success = False

        # ---------------------------------------------------------
        # Phase 1 - Network Reconnaissance
        # ---------------------------------------------------------

        assessment.add_module(
            "network_recon"
        )

        self.persistence.record_module_execution(
            assessment_id=assessment.id,
            module_name="network_recon",
            status="RUNNING"
        )

        self.publish_event(
            event_type="module_started",
            assessment_id=assessment.id,
            module="network_recon",
            status="RUNNING",
            progress=10,
            message="Network reconnaissance started"
        )

        try:

            recon_adapter = self.adapters.get(
                "network_recon"
            )

            if not recon_adapter:
                raise RuntimeError(
                    "Network reconnaissance adapter "
                    "not registered."
                )

            recon_result = recon_adapter.execute(
                target=target,
                start_port=start_port,
                end_port=end_port
            )

            if recon_result.get("status") != "success":

                error_message = recon_result.get(
                    "error",
                    "Reconnaissance failed"
                )

                self.persistence.record_module_execution(
                    assessment_id=assessment.id,
                    module_name="network_recon",
                    status="FAILED",
                    error_message=error_message
                )

                self.publish_event(
                    event_type="module_failed",
                    assessment_id=assessment.id,
                    module="network_recon",
                    status="FAILED",
                    progress=10,
                    message=error_message
                )

                assessment.fail(
                    f"Reconnaissance Phase Failed: "
                    f"{error_message}"
                )

                self.persistence.save_assessment(
                    assessment
                )

                self.publish_event(
                    event_type="assessment_failed",
                    assessment_id=assessment.id,
                    status="FAILED",
                    progress=100,
                    message=error_message
                )

                return assessment

            recon_success = True

            raw_assets = recon_result.get(
                "results",
                []
            )

            self.persistence.record_module_execution(
                assessment_id=assessment.id,
                module_name="network_recon",
                status="COMPLETED"
            )

            # -----------------------------------------------------
            # Process Network Assets
            # -----------------------------------------------------

            for item in raw_assets:

                asset_obj = (
                    NetworkAsset.from_dict(item)
                    if isinstance(item, dict)
                    else item
                )

                assessment.add_asset(
                    asset_obj
                )

                asset_id = self.persistence.save_asset(
                    {
                        "target": target,
                        "host": (
                            asset_obj.host
                            or target
                        ),
                        "operating_system": (
                            asset_obj.operating_system
                            or "unknown"
                        )
                    },
                    assessment_id=assessment.id
                )

                self.persistence.save_service(
                    {
                        "port": asset_obj.port,
                        "protocol": (
                            asset_obj.protocol
                            or "tcp"
                        ),
                        "service": asset_obj.service,
                        "product": asset_obj.product,
                        "version": asset_obj.version,
                        "banner": asset_obj.banner
                    },
                    asset_id=asset_id,
                    assessment_id=assessment.id
                )

                # Port evidence
                evidence_port = Evidence(
                    assessment_id=assessment.id,
                    asset_id=asset_id,
                    module="network_recon",
                    type="port_open",
                    evidence_type="port_open",
                    source="tcp_syn_connect",
                    description=(
                        f"Port {asset_obj.port} "
                        f"confirmed open running "
                        f"{asset_obj.service}"
                    ),
                    raw_value=(
                        f"Host: {asset_obj.host}, "
                        f"Port: {asset_obj.port}, "
                        f"Service: {asset_obj.service}"
                    ),
                    structured_value={
                        "port": asset_obj.port,
                        "protocol": asset_obj.protocol
                    }
                )

                assessment.add_evidence(
                    evidence_port
                )

                self.publish_event(
                    event_type="evidence_created",
                    assessment_id=assessment.id,
                    module="network_recon",
                    status="RUNNING",
                    message=(
                        f"Port evidence created for "
                        f"{asset_obj.host}:{asset_obj.port}"
                    )
                )

                # Banner evidence
                if (
                    asset_obj.banner
                    and asset_obj.banner not in (
                        "Not Available",
                        "Connection Timed Out",
                        "Connection Refused"
                    )
                ):

                    evidence_banner = Evidence(
                        assessment_id=assessment.id,
                        asset_id=asset_id,
                        module="network_recon",
                        type="service_banner",
                        evidence_type="service_banner",
                        source="banner_grabber",
                        description=(
                            f"Observable banner captured "
                            f"on port {asset_obj.port}"
                        ),
                        raw_value=asset_obj.banner[:250],
                        structured_value={
                            "port": asset_obj.port,
                            "service": asset_obj.service
                        }
                    )

                    assessment.add_evidence(
                        evidence_banner
                    )

                    self.publish_event(
                        event_type="evidence_created",
                        assessment_id=assessment.id,
                        module="network_recon",
                        status="RUNNING",
                        message=(
                            f"Service banner evidence "
                            f"created for port "
                            f"{asset_obj.port}"
                        )
                    )

            self.publish_event(
                event_type="module_completed",
                assessment_id=assessment.id,
                module="network_recon",
                status="COMPLETED",
                progress=45,
                message="Network reconnaissance completed",
                data={
                    "assets": len(
                        assessment.assets
                    ),
                    "evidence": len(
                        assessment.evidence
                    )
                }
            )

        except Exception as error:

            self.logger.error(
                f"Error during reconnaissance "
                f"phase for {target}: {error}"
            )

            self.persistence.record_module_execution(
                assessment_id=assessment.id,
                module_name="network_recon",
                status="FAILED",
                error_message=str(error)
            )

            assessment.fail(
                f"Reconnaissance error: {str(error)}"
            )

            self.persistence.save_assessment(
                assessment
            )

            self.publish_event(
                event_type="module_failed",
                assessment_id=assessment.id,
                module="network_recon",
                status="FAILED",
                progress=10,
                message=str(error)
            )

            self.publish_event(
                event_type="assessment_failed",
                assessment_id=assessment.id,
                status="FAILED",
                progress=100,
                message=str(error)
            )

            return assessment

        # ---------------------------------------------------------
        # Phase 2 - Vulnerability Assessment
        # ---------------------------------------------------------

        assessment.add_module(
            "vulnerability_assessment"
        )

        self.persistence.record_module_execution(
            assessment_id=assessment.id,
            module_name="vulnerability_assessment",
            status="RUNNING"
        )

        self.publish_event(
            event_type="module_started",
            assessment_id=assessment.id,
            module="vulnerability_assessment",
            status="RUNNING",
            progress=50,
            message="Vulnerability assessment started"
        )

        try:

            vuln_adapter = self.adapters.get(
                "vulnerability_assessment"
            )

            if not vuln_adapter:
                raise RuntimeError(
                    "Vulnerability adapter not registered."
                )

            findings_objs = (
                vuln_adapter.scanner.scan_to_findings(
                    assessment.assets,
                    target_ip=target
                )
            )

            vuln_success = True

            self.persistence.record_module_execution(
                assessment_id=assessment.id,
                module_name="vulnerability_assessment",
                status="COMPLETED"
            )

            # -----------------------------------------------------
            # Findings + Evidence
            # -----------------------------------------------------

            for finding in findings_objs:

                finding.assessment_id = (
                    assessment.id
                )

                asset_id = (
                    f"ASSET-"
                    f"{finding.host.replace('.', '_')}"
                )

                finding.asset_id = asset_id

                evidence_finding = Evidence(
                    assessment_id=assessment.id,
                    asset_id=asset_id,
                    finding_id=finding.finding_id,
                    module=finding.module,
                    type="vulnerability_observation",
                    evidence_type="vulnerability_observation",
                    source=finding.module,
                    description=(
                        f"Observable evidence for "
                        f"{finding.title}"
                    ),
                    raw_value=finding.evidence,
                    structured_value={
                        "port": finding.port,
                        "category": finding.category,
                        "cve_id": finding.cve_id,
                        "risk_score": finding.risk_score
                    }
                )

                finding.evidence_ids.append(
                    evidence_finding.evidence_id
                )

                assessment.add_evidence(
                    evidence_finding
                )

                assessment.add_finding(
                    finding
                )

                self.publish_event(
                    event_type="evidence_created",
                    assessment_id=assessment.id,
                    module=finding.module,
                    status="RUNNING",
                    message=(
                        f"Evidence created for "
                        f"{finding.title}"
                    )
                )

                self.publish_event(
                    event_type="finding_created",
                    assessment_id=assessment.id,
                    module=finding.module,
                    status="OPEN",
                    message=(
                        f"Finding created: "
                        f"{finding.title}"
                    ),
                    data={
                        "finding_id": finding.finding_id,
                        "severity": getattr(
                            finding,
                            "severity",
                            None
                        ),
                        "risk_score": getattr(
                            finding,
                            "risk_score",
                            None
                        )
                    }
                )

            self.publish_event(
                event_type="module_completed",
                assessment_id=assessment.id,
                module="vulnerability_assessment",
                status="COMPLETED",
                progress=85,
                message="Vulnerability assessment completed",
                data={
                    "findings": len(
                        assessment.findings
                    ),
                    "evidence": len(
                        assessment.evidence
                    )
                }
            )

        except Exception as error:

            self.logger.error(
                f"Error during vulnerability "
                f"assessment phase for "
                f"{target}: {error}"
            )

            self.persistence.record_module_execution(
                assessment_id=assessment.id,
                module_name="vulnerability_assessment",
                status="FAILED",
                error_message=str(error)
            )

            assessment.summary[
                "vuln_error"
            ] = str(error)

            self.publish_event(
                event_type="module_failed",
                assessment_id=assessment.id,
                module="vulnerability_assessment",
                status="FAILED",
                progress=50,
                message=str(error)
            )

        # ---------------------------------------------------------
        # Phase 3 - Final Assessment Status
        # ---------------------------------------------------------

        if recon_success and vuln_success:

            assessment.complete(
                status="COMPLETED"
            )

            final_event = "assessment_completed"
            final_message = (
                "Assessment completed successfully"
            )

        elif recon_success and not vuln_success:

            assessment.complete(
                status="PARTIAL"
            )

            final_event = "partial_completed"
            final_message = (
                "Assessment completed with "
                "partial module failure"
            )

        else:

            assessment.fail(
                "Assessment encountered "
                "critical stage failures."
            )

            final_event = "assessment_failed"
            final_message = (
                "Assessment failed"
            )

        # ---------------------------------------------------------
        # Risk Update Event
        # ---------------------------------------------------------

        self.publish_event(
            event_type="risk_updated",
            assessment_id=assessment.id,
            status=assessment.status,
            progress=90,
            message="Risk and finding summary updated",
            data={
                "findings": len(
                    assessment.findings
                )
            }
        )

        # ---------------------------------------------------------
        # Phase 4 - Persistence
        # ---------------------------------------------------------

        try:

            self.persistence.save_assessment(
                assessment
            )

            self.persistence.save_findings(
                assessment.findings
            )

            self.persistence.save_evidence_items(
                assessment.evidence
            )

            self.persistence.save_remediations(
                assessment.recommendations
            )

            self.publish_event(
                event_type="remediation_created",
                assessment_id=assessment.id,
                status=assessment.status,
                progress=95,
                message="Remediation data persisted",
                data={
                    "remediations": len(
                        assessment.recommendations
                    )
                }
            )

        except Exception as persistence_error:

            self.logger.error(
                f"Error persisting assessment "
                f"{assessment.id}: "
                f"{persistence_error}"
            )

        # ---------------------------------------------------------
        # Phase 5 - Unified Reports
        # ---------------------------------------------------------

        try:

            json_report = (
                self.report_generator.generate_json(
                    assessment
                )
            )

            csv_report = (
                self.report_generator.generate_csv(
                    assessment
                )
            )

            html_report = (
                self.report_generator.generate_html(
                    assessment
                )
            )

            assessment.reports = {
                "json": json_report,
                "csv": csv_report,
                "html": html_report
            }

        except Exception as report_error:

            self.logger.error(
                f"Error generating reports "
                f"for {assessment.id}: "
                f"{report_error}"
            )

        # ---------------------------------------------------------
        # Final Event
        # ---------------------------------------------------------

        self.publish_event(
            event_type=final_event,
            assessment_id=assessment.id,
            status=assessment.status,
            progress=100,
            message=final_message,
            data={
                "assets": len(
                    assessment.assets
                ),
                "findings": len(
                    assessment.findings
                ),
                "evidence": len(
                    assessment.evidence
                ),
                "remediations": len(
                    assessment.recommendations
                )
            }
        )

        self.logger.info(
            f"Assessment [{assessment.id}] finalized. "
            f"Status: {assessment.status}. "
            f"Assets: {len(assessment.assets)}, "
            f"Findings: {len(assessment.findings)}, "
            f"Evidence: {len(assessment.evidence)}"
        )

        return assessment

    # -------------------------------------------------------------
    # Assessment History
    # -------------------------------------------------------------

    def get_assessment_history(
        self,
        target: Optional[str] = None
    ) -> List[Dict[str, Any]]:

        return self.persistence.get_assessment_history(
            target=target
        )


__all__ = [
    "AssessmentManager"
]