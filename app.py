import sys
from core.assessment_manager import AssessmentManager
from utils.cli import CLI
from config import Config


class PenTestFramework:
    """
    Penetration Testing Framework CLI Application.
    Integrates Part 1 (Network Reconnaissance), Part 2 (Vulnerability Assessment),
    and Part 3 (Evidence, Reporting & Complete Network Integration).
    """

    def __init__(self):
        self.manager = AssessmentManager()

    def banner(self):
        print("\n" + "=" * 70)
        print("    AUTOMATED PENETRATION TESTING FRAMEWORK")
        print("    Authorized Security Assessment & Testing Only")
        print("=" * 70)

    def display_assessment_summary(self, assessment):
        """Displays formatted assessment summary to the console."""
        print("\n" + "=" * 70)
        print("ASSESSMENT SUMMARY")
        print("=" * 70)
        print(f"Assessment ID     : {assessment.id}")
        print(f"Target            : {assessment.target}")
        print(f"Status            : {assessment.status}")
        print(f"Overall Risk Level: {assessment.risk_summary.get('overall_risk_level', 'N/A')}")
        print(f"Max Risk Score    : {assessment.risk_summary.get('max_risk_score', 0.0)} / 10.0")
        print(f"Assets Discovered : {len(assessment.assets)}")
        print(f"Findings Found    : {len(assessment.findings)}")
        print(f"Evidence Items    : {len(assessment.evidence)}")
        print(f"Duration          : {assessment.duration_seconds}s")
        print("=" * 70)

        # Severity breakdown
        dist = assessment.risk_summary.get("severity_distribution", {})
        print("\nSeverity Distribution:")
        print(f"  Critical : {dist.get('critical', 0)}")
        print(f"  High     : {dist.get('high', 0)}")
        print(f"  Medium   : {dist.get('medium', 0)}")
        print(f"  Low      : {dist.get('low', 0)}")
        print(f"  Info     : {dist.get('info', 0)}")

        # Reports
        if assessment.reports:
            print("\nGenerated Reports:")
            print(f"  [+] Unified JSON : {assessment.reports.get('json')}")
            print(f"  [+] Unified CSV  : {assessment.reports.get('csv')}")
            print(f"  [+] Unified HTML : {assessment.reports.get('html')}")
        print("=" * 70)

    def view_history(self, target: str = None):
        """Displays previous assessments from database."""
        history = self.manager.get_assessment_history(target=target)
        print("\n" + "=" * 70)
        print("ASSESSMENT HISTORY")
        print("=" * 70)
        if not history:
            print("No previous assessment records found.")
            return

        for h in history:
            print(f"ID: {h['id']} | Target: {h['target']} | Status: {h['status']} | "
                  f"Risk: {h['overall_risk_level']} (Max: {h['max_risk_score']}) | "
                  f"Assets: {h['total_assets']} | Findings: {h['total_findings']} | "
                  f"Started: {h['started_at']}")
        print("=" * 70)

    def menu(self):
        while True:
            self.banner()
            print("1. Host Discovery")
            print("2. Network Reconnaissance (Port Scan & Service Fingerprint)")
            print("3. Complete Network Security Assessment (Recon + Vuln + Evidence + Report)")
            print("4. Vulnerability & Security Assessment (Recon + Vuln Scan)")
            print("5. Web Application Security Assessment")
            print("6. Password Policy & Strength Assessment")
            print("7. Wi-Fi Security Assessment (Passive Interface & Network Scan)")
            print("8. Mobile Security Assessment (Android Device & App Audit)")
            print("9. View Assessment History")
            print("10. Exit")

            try:
                choice = input("\nEnter Choice : ").strip()
            except (KeyboardInterrupt, EOFError):
                print("\n\nExiting Framework. Goodbye!")
                break

            if choice == "1":
                try:
                    target = input("\nEnter Target IP / Subnet (e.g. 192.168.1.0/24 or 127.0.0.1): ").strip()
                    if not target:
                        print("[-] Target cannot be empty.")
                        continue
                    print(f"\n[+] Discovering live hosts on: {target}")
                    hosts = self.manager.discover_hosts(target)
                    print("\nLive Hosts Discovered:")
                    if hosts:
                        for host in hosts:
                            print(f"  [+] {host}")
                    else:
                        print("  [-] No live hosts responded.")
                except Exception as e:
                    print(f"\n[-] Error during Host Discovery: {e}")

            elif choice == "2":
                try:
                    target = input("\nEnter Target IP (e.g. 127.0.0.1): ").strip()
                    if not target:
                        print("[-] Target cannot be empty.")
                        continue

                    start_input = input(f"Enter Start Port (Default {Config.DEFAULT_START_PORT}): ").strip()
                    end_input = input(f"Enter End Port (Default {Config.DEFAULT_END_PORT}): ").strip()

                    start_port = int(start_input) if start_input else Config.DEFAULT_START_PORT
                    end_port = int(end_input) if end_input else Config.DEFAULT_END_PORT

                    self.manager.run_recon(target=target, start_port=start_port, end_port=end_port)

                except ValueError:
                    print("[-] Invalid port number entered. Must be an integer.")
                except Exception as e:
                    print(f"\n[-] Error during Reconnaissance: {e}")

            elif choice == "3":
                try:
                    target = input("\nEnter Target IP (e.g. 127.0.0.1): ").strip()
                    if not target:
                        print("[-] Target cannot be empty.")
                        continue

                    start_input = input(f"Enter Start Port (Default {Config.DEFAULT_START_PORT}): ").strip()
                    end_input = input(f"Enter End Port (Default {Config.DEFAULT_END_PORT}): ").strip()

                    start_port = int(start_input) if start_input else Config.DEFAULT_START_PORT
                    end_port = int(end_input) if end_input else Config.DEFAULT_END_PORT

                    print(f"\n[+] Executing Complete Network Security Assessment against {target} ({start_port}-{end_port})...")
                    assessment = self.manager.run_complete_network_assessment(target=target, start_port=start_port, end_port=end_port)
                    self.display_assessment_summary(assessment)

                except ValueError:
                    print("[-] Invalid port number entered. Must be an integer.")
                except Exception as e:
                    print(f"\n[-] Error during Complete Assessment: {e}")

            elif choice == "4":
                try:
                    target = input("\nEnter Target IP (e.g. 127.0.0.1): ").strip()
                    if not target:
                        print("[-] Target cannot be empty.")
                        continue

                    start_input = input(f"Enter Start Port (Default {Config.DEFAULT_START_PORT}): ").strip()
                    end_input = input(f"Enter End Port (Default {Config.DEFAULT_END_PORT}): ").strip()

                    start_port = int(start_input) if start_input else Config.DEFAULT_START_PORT
                    end_port = int(end_input) if end_input else Config.DEFAULT_END_PORT

                    self.manager.run_full_assessment(target=target, start_port=start_port, end_port=end_port)

                except ValueError:
                    print("[-] Invalid port number entered. Must be an integer.")
                except Exception as e:
                    print(f"\n[-] Error during Vulnerability Assessment: {e}")

            elif choice == "5":
                try:
                    target = input("\nEnter Target Web IP/Host (e.g. 127.0.0.1): ").strip()
                    port_input = input("Enter Web Port (Default 80): ").strip()
                    port = int(port_input) if port_input else 80
                    self.manager.run_web_assessment(target=target, port=port)
                except Exception as e:
                    print(f"\n[-] Error during Web Assessment: {e}")

            elif choice == "6":
                try:
                    password = input("\nEnter Password to Evaluate: ").strip()
                    service = input("Enter Service for Default Credential Check (e.g. ssh, ftp, mysql): ").strip() or "ssh"
                    self.manager.run_password_assessment(target="127.0.0.1", password=password, service=service)
                except Exception as e:
                    print(f"\n[-] Error during Password Assessment: {e}")

            elif choice == "7":
                try:
                    iface_input = input("\nEnter Wireless Interface Name (or press Enter for default): ").strip() or None
                    print(f"\n[+] Executing Passive Wi-Fi Security Assessment...")
                    wifi_adapter = self.manager.get_adapter("wifi_assessment")
                    if wifi_adapter:
                        result = wifi_adapter.execute(interface=iface_input)
                        wifi_adapter.assessment.print_results(result)
                    else:
                        print("[-] Wi-Fi assessment adapter is not registered.")
                except Exception as e:
                    print(f"\n[-] Error during Wi-Fi Assessment: {e}")

            elif choice == "8":
                try:
                    dev_input = input("\nEnter Android Device ID/Serial (or press Enter for auto-detect): ").strip() or None
                    print(f"\n[+] Executing Defensive Mobile Security Assessment...")
                    mobile_adapter = self.manager.get_adapter("mobile_assessment")
                    if mobile_adapter:
                        result = mobile_adapter.execute(device_id=dev_input)
                        mobile_adapter.assessment.print_results(result)
                    else:
                        print("[-] Mobile assessment adapter is not registered.")
                except Exception as e:
                    print(f"\n[-] Error during Mobile Assessment: {e}")

            elif choice == "9":
                try:
                    target_filter = input("\nEnter Target to filter by (or press Enter for all): ").strip() or None
                    self.view_history(target=target_filter)
                except Exception as e:
                    print(f"\n[-] Error querying assessment history: {e}")

            elif choice == "10":
                print("\nExiting Framework. Goodbye!")
                break
            else:
                print("[-] Invalid choice. Please select 1 through 10.")

    def run_cli(self, args):
        """Handle direct command-line execution when arguments are passed."""
        if args.history:
            self.view_history(target=args.target)
            return

        if args.wifi:
            print(f"\n[+] Direct CLI: Running Passive Wi-Fi Security Assessment")
            wifi_adapter = self.manager.get_adapter("wifi_assessment")
            if wifi_adapter:
                result = wifi_adapter.execute(interface=args.wifi_interface)
                wifi_adapter.assessment.print_results(result)
            return

        if args.mobile:
            print(f"\n[+] Direct CLI: Running Defensive Mobile Security Assessment")
            mobile_adapter = self.manager.get_adapter("mobile_assessment")
            if mobile_adapter:
                result = mobile_adapter.execute(device_id=args.mobile_device)
                mobile_adapter.assessment.print_results(result)
            return

        if args.network:
            print(f"\n[+] Direct CLI: Discovering hosts on network {args.network}")
            self.manager.discover_hosts(args.network)
            return

        if args.target:
            start_port = Config.DEFAULT_START_PORT
            end_port = Config.DEFAULT_END_PORT

            if args.ports:
                if "-" in args.ports:
                    parts = args.ports.split("-")
                    start_port = int(parts[0])
                    end_port = int(parts[1])
                else:
                    start_port = int(args.ports)
                    end_port = int(args.ports)

            if args.complete:
                print(f"\n[+] Direct CLI: Running Complete Network Assessment on {args.target} ({start_port}-{end_port})")
                assessment = self.manager.run_complete_network_assessment(target=args.target, start_port=start_port, end_port=end_port)
                self.display_assessment_summary(assessment)
                return

            if args.web:
                print(f"\n[+] Direct CLI: Running Web Security Assessment on {args.target}:{start_port}")
                self.manager.run_web_assessment(target=args.target, port=start_port)
                return

            if args.vuln:
                print(f"\n[+] Direct CLI: Running Full Vulnerability Assessment on {args.target} ({start_port}-{end_port})")
                self.manager.run_full_assessment(target=args.target, start_port=start_port, end_port=end_port)
                return

            print(f"\n[+] Direct CLI: Running Network Reconnaissance on {args.target} ({start_port}-{end_port})")
            self.manager.run_recon(target=args.target, start_port=start_port, end_port=end_port)
            return

        if args.password:
            print(f"\n[+] Direct CLI: Evaluating Password Security")
            self.manager.run_password_assessment(target="127.0.0.1", password=args.password, service=args.service)
            return

        # If no command-line flags provided, launch interactive menu
        self.menu()


if __name__ == "__main__":
    cli = CLI()
    parsed_args = cli.parse() if len(sys.argv) > 1 else None

    framework = PenTestFramework()

    if parsed_args and (parsed_args.target or parsed_args.network or parsed_args.password or parsed_args.vuln or parsed_args.complete or parsed_args.web or parsed_args.history or parsed_args.wifi or parsed_args.mobile):
        framework.run_cli(parsed_args)
    else:
        framework.menu()


