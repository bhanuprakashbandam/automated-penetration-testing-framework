import json
import os
from datetime import datetime


class PasswordAssessmentReport:
    """
    Generates a JSON report for Password Security Assessment.
    """

    def __init__(self, report_folder="reports"):

        self.report_folder = report_folder

        os.makedirs(self.report_folder, exist_ok=True)

    def generate(
        self,
        target,
        password_policy,
        password_strength,
        default_credentials
    ):

        report = {

            "report_information": {

                "target": target,

                "module": "Password Security Assessment",

                "generated_on": datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            },

            "password_policy": password_policy,

            "password_strength": password_strength,

            "default_credentials": default_credentials

        }

        filename = os.path.join(
            self.report_folder,
            f"password_assessment_{target.replace('.', '_')}.json"
        )

        with open(filename, "w") as file:

            json.dump(report, file, indent=4)

        return filename

    def print_report(self, filename):

        print("\n" + "=" * 60)
        print("PASSWORD ASSESSMENT REPORT")
        print("=" * 60)
        print(f"Report saved to: {filename}")