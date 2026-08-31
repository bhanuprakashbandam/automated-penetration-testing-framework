from typing import List, Dict, Any, Optional
from .target_validator import TargetValidator
from .host_discovery import HostDiscovery
from .port_scanner import PortScanner
from .banner_grabber import BannerGrabber
from .service_fingerprint import ServiceFingerprint
from .service_detector import ServiceDetector
from .report_generator import ReportGenerator
from .csv_report import CSVReport
from .html_report import HTMLReport
from .logger import Logger
from .os_detector import OSDetector
from .version_detector import VersionDetector
from .database import Database
from .network_inventory import NetworkAsset, NetworkInventory


class ReconManager:
    """
    Orchestrates the end-to-end Network Reconnaissance pipeline.
    Scope: Target Validation -> Host Discovery -> Port Scan -> Service/Banner/Version/OS -> Inventory -> DB -> Reports.
    """

    def __init__(self, db_file: str = None):
        self.validator = TargetValidator()
        self.discovery = HostDiscovery()
        self.scanner = PortScanner()
        self.banner_grabber = BannerGrabber()
        self.fingerprint = ServiceFingerprint()
        self.service_detector = ServiceDetector()
        self.version_detector = VersionDetector()
        self.os_detector = OSDetector()
        self.report = ReportGenerator()
        self.csv = CSVReport()
        self.html = HTMLReport()
        self.logger = Logger()
        self.database = Database(db_file=db_file)
        self.inventory = NetworkInventory()

    def run(self, target: str, start_port: int, end_port: int) -> Dict[str, Any]:
        """
        Executes full network reconnaissance scan against an authorized target.
        """
        self.inventory.clear()
        results = []
        json_report = None
        csv_report = None
        html_report = None

        try:
            # 1. Target Validation
            self.logger.info(f"Initiating reconnaissance on target: {target}")
            print("\n" + "=" * 60)
            print("AUTOMATED NETWORK RECONNAISSANCE")
            print("=" * 60)
            print(f"Target      : {target}")
            print(f"Port Range  : {start_port} - {end_port}")

            try:
                target_info = TargetValidator.validate_target(target)
                start_p, end_p = TargetValidator.validate_port_range(start_port, end_port)
            except ValueError as val_err:
                err_msg = f"Validation Error: {val_err}"
                print(f"\n[-] {err_msg}")
                self.logger.error(err_msg)
                return {
                    "status": "error",
                    "error": str(val_err),
                    "target": target,
                    "results": []
                }

            target_ip = target_info["target"]

            # 2. Host Discovery
            self.logger.info(f"Running host discovery for {target_ip}")
            print("\n[+] Checking host availability...")
            is_alive = self.discovery.ping(target_ip)
            if not is_alive:
                self.logger.warning(f"Host {target_ip} did not respond to ping/probes; proceeding with port scan...")
                print(f"[!] Warning: Host {target_ip} ping did not respond; probing specified ports directly.")

            # 3. Port Scanning
            self.logger.info(f"Scanning ports {start_p}-{end_p} on {target_ip}")
            print(f"\n[+] Scanning TCP ports {start_p} to {end_p} on {target_ip}...")
            open_ports = self.scanner.scan(target_ip, start_p, end_p)

            print("\n" + "=" * 60)
            print("SCAN RESULTS")
            print("=" * 60)

            if not open_ports:
                print("No Open Ports Found")
                self.logger.warning(f"No open ports found on {target_ip}")
                return {
                    "status": "success",
                    "target": target_ip,
                    "total_open_ports": 0,
                    "results": [],
                    "reports": {}
                }

            # 4. Service, Banner, Version, OS Detection & Network Inventory
            for port_entry in open_ports:
                port = port_entry[0]

                # Banner Grabbing
                banner = self.banner_grabber.grab(target_ip, port)
                if not banner:
                    banner = "Not Available"

                # Service Detection
                service_info = self.service_detector.detect(target_ip, port, banner=banner)
                service = service_info.get("service", "unknown")

                # Version Detection
                version_details = self.version_detector.detect_details(banner)
                product = version_details.get("product", "unknown")
                version = version_details.get("version", "unknown")
                version_str = self.version_detector.detect(banner)

                # OS Detection
                os_name = self.os_detector.detect(banner)

                # Output to console
                print(f"\nPort              : {port}")
                print(f"Service           : {service}")
                print(f"Version           : {version_str}")
                print(f"Operating System  : {os_name}")
                print(f"Banner            : {banner}")
                print("-" * 60)

                # Create structured NetworkAsset
                asset = NetworkAsset(
                    target=target_ip,
                    host=target_ip,
                    port=port,
                    protocol="tcp",
                    state="open",
                    service=service,
                    product=product,
                    version=version_str if version_str != "Unknown" else version,
                    operating_system=os_name,
                    banner=banner,
                    discovery_method="tcp_connect"
                )
                self.inventory.add_asset(asset)

                result_dict = asset.to_dict()
                results.append(result_dict)

                # 5. Database Persistence
                self.database.save(target_ip, result_dict)

                self.logger.info(
                    f"{target_ip} | Port {port} | Service: {service} | Version: {version_str} | OS: {os_name}"
                )

            # 6. Report Generation
            json_report = self.report.generate_json(target_ip, results)
            csv_report = self.csv.generate(target_ip, results)
            html_report = self.html.generate(target_ip, results)

            # Display Reports
            print("\n" + "=" * 60)
            print("REPORTS GENERATED")
            print("=" * 60)
            print(f"JSON Report : {json_report}")
            print(f"CSV Report  : {csv_report}")
            print(f"HTML Report : {html_report}")
            print("=" * 60)

            self.logger.info(f"Scan completed successfully on {target_ip}. Found {len(results)} open ports.")
            print("\nScan Completed Successfully.")

            return {
                "status": "success",
                "target": target_ip,
                "total_open_ports": len(results),
                "results": results,
                "reports": {
                    "json": json_report,
                    "csv": csv_report,
                    "html": html_report
                }
            }

        except Exception as error:
            print(f"\n[-] Reconnaissance Error : {error}")
            self.logger.error(f"Reconnaissance error on target {target}: {error}")
            return {
                "status": "error",
                "error": str(error),
                "target": target,
                "results": results
            }

        finally:
            self.database.close()