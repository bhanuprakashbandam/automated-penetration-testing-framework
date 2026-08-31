import json
import os
from typing import List, Dict, Any, Union
from config import Config


class ReportGenerator:
    """
    Generates JSON reports for network reconnaissance assessments.
    """

    def __init__(self):
        # Create reports folder if it doesn't exist
        os.makedirs(Config.REPORT_FOLDER, exist_ok=True)

    def generate_json(self, ip: str, results: List[Union[Dict[str, Any], Any]]) -> str:
        """
        Generates and saves a JSON report for scan results on the target IP.
        """
        safe_ip = str(ip).replace(".", "_").replace(":", "_").replace("/", "_")
        filename = f"{Config.REPORT_FOLDER}/scan_{safe_ip}.json"

        # Convert NetworkAsset objects to dicts if needed
        serialized_results = []
        for r in results:
            if hasattr(r, "to_dict"):
                serialized_results.append(r.to_dict())
            else:
                serialized_results.append(r)

        report = {
            "target_ip": str(ip),
            "total_open_ports": len(serialized_results),
            "scan_results": serialized_results
        }

        with open(filename, "w", encoding="utf-8") as file:
            json.dump(report, file, indent=4)

        return filename