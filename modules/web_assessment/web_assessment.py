from modules.web_assessment.technology_detector import TechnologyDetector
from modules.web_assessment.security_headers import SecurityHeaders
from modules.web_assessment.directory_scanner import DirectoryScanner
from modules.web_assessment.login_detector import LoginDetector
from modules.web_assessment.robots_scanner import RobotsScanner
from modules.web_assessment.report import WebAssessmentReport


class WebAssessment:
    """
    Main controller for Web Application Assessment.
    """

    def __init__(self):

        self.tech_detector = TechnologyDetector()

        self.security_headers = SecurityHeaders()

        self.directory_scanner = DirectoryScanner()

        self.login_detector = LoginDetector()

        self.robots_scanner = RobotsScanner()

        self.report = WebAssessmentReport()

    def scan(self, ip, port=80):

        print("\n" + "=" * 70)
        print("WEB APPLICATION ASSESSMENT")
        print("=" * 70)

        # Technology Detection
        technologies = self.tech_detector.detect(ip, port)
        self.tech_detector.print_results(technologies)

        # Security Headers
        headers = self.security_headers.scan(ip, port)
        self.security_headers.print_results(headers)

        # Directory Enumeration
        directories = self.directory_scanner.scan(ip, port)
        self.directory_scanner.print_results(directories)

        # Login Page Detection
        login_pages = self.login_detector.scan(ip, port)
        self.login_detector.print_results(login_pages)

        # robots.txt Scan
        robots = self.robots_scanner.scan(ip, port)
        self.robots_scanner.print_results(robots)

        # Generate Report
        report_file = self.report.generate(
            ip,
            technologies,
            headers,
            directories,
            login_pages,
            robots
        )

        self.report.print_report(report_file)

        return {
            "technology_detection": technologies,
            "security_headers": headers,
            "directory_scan": directories,
            "login_detection": login_pages,
            "robots_scan": robots,
            "report": report_file
        }


if __name__ == "__main__":

    target = input("Enter Target IP: ")

    scanner = WebAssessment()

    scanner.scan(target)