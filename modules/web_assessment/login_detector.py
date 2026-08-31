import requests


class LoginDetector:
    """
    Detects login pages on a web application.
    """

    def __init__(self, timeout=5):

        self.timeout = timeout

        self.login_paths = [

            "/",
            "/login",
            "/signin",
            "/admin",
            "/administrator",
            "/user/login"

        ]

    def scan(self, ip, port=80):

        results = []

        base_url = f"http://{ip}:{port}"

        try:

            for path in self.login_paths:

                url = base_url + path

                try:

                    response = requests.get(
                        url,
                        timeout=self.timeout,
                        verify=False
                    )

                    html = response.text.lower()

                    found = False

                    if "<form" in html:

                        if 'type="password"' in html or "type='password'" in html:

                            found = True

                        elif "login" in html or "signin" in html:

                            found = True

                    results.append({

                        "url": url,

                        "status_code": response.status_code,

                        "login_page": found

                    })

                except requests.RequestException:

                    results.append({

                        "url": url,

                        "status_code": "Connection Failed",

                        "login_page": False

                    })

            return results

        except Exception as error:

            print(f"Login Detection Error: {error}")

            return []

    def print_results(self, results):

        print("\n" + "=" * 60)
        print("LOGIN PAGE DETECTION")
        print("=" * 60)

        if not results:

            print("No results found.")
            return

        for result in results:

            status = "LOGIN PAGE FOUND" if result["login_page"] else "No Login Page"

            print(f"URL        : {result['url']}")
            print(f"HTTP Code  : {result['status_code']}")
            print(f"Status     : {status}")
            print("-" * 60)