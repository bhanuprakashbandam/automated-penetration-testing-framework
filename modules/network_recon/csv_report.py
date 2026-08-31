import csv
import os
from typing import List, Dict, Any, Union
from config import Config


class CSVReport:
    """
    Generates CSV reports for network reconnaissance assessments.
    """

    def __init__(self):
        # Create reports folder if it doesn't exist
        os.makedirs(Config.REPORT_FOLDER, exist_ok=True)

    def generate(self, ip: str, results: List[Union[Dict[str, Any], Any]]) -> str:
        """
        Generates and saves a CSV report for scan results on the target IP.
        """
        safe_ip = str(ip).replace(".", "_").replace(":", "_").replace("/", "_")
        filename = f"{Config.REPORT_FOLDER}/scan_{safe_ip}.csv"

        with open(filename, "w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)

            # Header
            writer.writerow([
                "Port",
                "Service",
                "Version",
                "Operating System",
                "Banner"
            ])

            # Data
            for result in results:
                if hasattr(result, "to_dict"):
                    data = result.to_dict()
                else:
                    data = result

                writer.writerow([
                    data.get("port", ""),
                    data.get("service", ""),
                    data.get("version", ""),
                    data.get("operating_system", ""),
                    data.get("banner", "")
                ])

        return filename