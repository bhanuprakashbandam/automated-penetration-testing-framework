import requests


class TechnologyDetector:
    """
    Detects technologies used by a web application.
    """

    def __init__(self, timeout=5):
        self.timeout = timeout

    def detect(self, ip, port=80):

        technologies = []

        try:

            url = f"http://{ip}:{port}"

            response = requests.get(
                url,
                timeout=self.timeout,
                verify=False
            )

            headers = response.headers
            html = response.text.lower()

            # -----------------------------
            # Web Server Detection
            # -----------------------------
            server = headers.get("Server")

            if server:
                technologies.append({
                    "type": "Server",
                    "name": server
                })

            # -----------------------------
            # Programming Language
            # -----------------------------
            powered = headers.get("X-Powered-By")

            if powered:
                technologies.append({
                    "type": "Language",
                    "name": powered
                })

            # -----------------------------
            # Bootstrap
            # -----------------------------
            if "bootstrap" in html:
                technologies.append({
                    "type": "Framework",
                    "name": "Bootstrap"
                })

            # -----------------------------
            # jQuery
            # -----------------------------
            if "jquery" in html:
                technologies.append({
                    "type": "Library",
                    "name": "jQuery"
                })

            # -----------------------------
            # WordPress
            # -----------------------------
            if "wp-content" in html or "wordpress" in html:
                technologies.append({
                    "type": "CMS",
                    "name": "WordPress"
                })

            # -----------------------------
            # Joomla
            # -----------------------------
            if "/media/system/" in html:
                technologies.append({
                    "type": "CMS",
                    "name": "Joomla"
                })

            # -----------------------------
            # Drupal
            # -----------------------------
            if "drupal.settings" in html:
                technologies.append({
                    "type": "CMS",
                    "name": "Drupal"
                })

            # -----------------------------
            # Laravel
            # -----------------------------
            if "laravel_session" in response.cookies:
                technologies.append({
                    "type": "Framework",
                    "name": "Laravel"
                })

            # -----------------------------
            # Django
            # -----------------------------
            if "csrftoken" in response.cookies:
                technologies.append({
                    "type": "Framework",
                    "name": "Django"
                })

            return technologies

        except Exception as error:

            print(f"Technology Detection Error: {error}")

            return []

    def print_results(self, technologies):

        print("\n" + "=" * 60)
        print("TECHNOLOGY DETECTION")
        print("=" * 60)

        if not technologies:

            print("No technologies detected.")
            return

        for tech in technologies:

            print(f"{tech['type']:12}: {tech['name']}")