import argparse


class CLI:
    """
    Command Line Interface argument parser for Penetration Testing Framework.
    """

    def parse(self):
        parser = argparse.ArgumentParser(
            description="Automated Penetration Testing Framework — Authorized Security Testing Only"
        )

        parser.add_argument(
            "-t",
            "--target",
            help="Target IP Address or Hostname (e.g. 127.0.0.1)"
        )

        parser.add_argument(
            "-p",
            "--ports",
            help="Port Range (e.g. 1-1000 or 7995-8010)"
        )

        parser.add_argument(
            "-n",
            "--network",
            help="Network CIDR Range for Host Discovery (e.g. 192.168.1.0/24)"
        )

        parser.add_argument(
            "-c",
            "--complete",
            action="store_true",
            help="Run Complete End-to-End Network Assessment (Recon + Vuln + Evidence + Unified Report)"
        )

        parser.add_argument(
            "-v",
            "--vuln",
            action="store_true",
            help="Run Vulnerability Assessment (Recon + CVE/Config Checks)"
        )

        parser.add_argument(
            "--web",
            action="store_true",
            help="Run Web Application Security Assessment"
        )

        parser.add_argument(
            "--password",
            help="Evaluate password strength and policy (offline assessment)"
        )

        parser.add_argument(
            "--service",
            default="ssh",
            help="Service type for credential advisory check (e.g. ssh, ftp, mysql)"
        )

        parser.add_argument(
            "--history",
            action="store_true",
            help="Display previous assessment history"
        )

        parser.add_argument(
            "--wifi",
            action="store_true",
            help="Run Passive Wi-Fi Security Assessment (Wireless interfaces & nearby network scan)"
        )

        parser.add_argument(
            "--wifi-interface",
            help="Specific wireless interface name for Wi-Fi assessment (e.g. 'Wi-Fi' or 'wlan0')"
        )


        return parser.parse_args()