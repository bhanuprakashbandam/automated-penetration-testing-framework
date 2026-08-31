from modules.password_assessment.password_policy import PasswordPolicy
from modules.password_assessment.password_strength import PasswordStrength
from modules.password_assessment.default_credentials import DefaultCredentials
from modules.password_assessment.report import PasswordAssessmentReport


class PasswordAssessment:
    """
    Main controller for Password Security Assessment.
    """

    def __init__(self):

        self.policy_checker = PasswordPolicy()

        self.strength_checker = PasswordStrength()

        self.default_checker = DefaultCredentials()

        self.report = PasswordAssessmentReport()

    def assess(
        self,
        target,
        policy,
        password,
        service
    ):

        print("\n" + "=" * 70)
        print("PASSWORD SECURITY ASSESSMENT")
        print("=" * 70)

        # Password Policy
        policy_results = self.policy_checker.assess(policy)
        self.policy_checker.print_results(policy_results)

        # Password Strength
        strength_result = self.strength_checker.evaluate(password)
        self.strength_checker.print_results(strength_result)

        # Default Credentials
        credential_result = self.default_checker.check(service)
        self.default_checker.print_results(credential_result)

        # Generate Report
        report_file = self.report.generate(
            target,
            policy_results,
            strength_result,
            credential_result
        )

        self.report.print_report(report_file)

        return {
            "password_policy": policy_results,
            "password_strength": strength_result,
            "default_credentials": credential_result,
            "report": report_file
        }


if __name__ == "__main__":

    target = input("Enter Target IP: ")

    service = input("Enter Service (ftp/ssh/mysql/etc): ")

    password = input("Enter Password to Evaluate: ")

    sample_policy = {

        "minimum_length": 8,
        "uppercase_required": True,
        "lowercase_required": True,
        "numbers_required": True,
        "special_characters_required": False,
        "password_expiration_days": 180,
        "account_lockout_threshold": 10
    }

    scanner = PasswordAssessment()

    scanner.assess(
        target,
        sample_policy,
        password,
        service
    )