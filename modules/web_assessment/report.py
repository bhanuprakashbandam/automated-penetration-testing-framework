import json
import os
from datetime import datetime


class WebAssessmentReport:
    """
    Generates a JSON report for Web Application Assessment.
    """

    def __init__(self, report_folder="reports"):

        self.report_folder = report_folder

        os.makedirs(self.report_folder, exist_ok=True)

    def generate(
        self,
        ip,
        technologies,
        security_headers,
        directories,
        login_pages,
        robots
    ):

        report = {

            "report_information": {

                "target": ip,

                "module": "Web Application Assessment",

                "generated_on": datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            },

            "technology_detection": technologies,

            "security_headers": security_headers,

            "directory_scan": directories,

            "login_detection": login_pages,

            "robots_scan": robots

        }

        filename = os.path.join(
            self.report_folder,
            f"web_assessment_{ip.replace('.', '_')}.json"
        )

        with open(filename, "w") as file:

            json.dump(report, file, indent=4)

        return filename

    def print_report(self, filename):

        print("\n" + "=" * 60)
        print("WEB ASSESSMENT REPORT")
        print("=" * 60)
        print(f"Report saved to: {filename}")