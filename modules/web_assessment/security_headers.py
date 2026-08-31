import requests


class SecurityHeaders:
    """
    Checks HTTP Security Headers.
    """

    def __init__(self, timeout=5):

        self.timeout = timeout

        self.headers_to_check = [

            "Content-Security-Policy",

            "Strict-Transport-Security",

            "X-Frame-Options",

            "X-Content-Type-Options",

            "Referrer-Policy",

            "Permissions-Policy",

            "X-XSS-Protection"

        ]

    def scan(self, ip, port=80):

        results = []

        try:

            url = f"http://{ip}:{port}"

            response = requests.get(
                url,
                timeout=self.timeout,
                verify=False
            )

            headers = response.headers

            for header in self.headers_to_check:

                if header in headers:

                    results.append({

                        "header": header,

                        "present": True,

                        "value": headers[header]

                    })

                else:

                    results.append({

                        "header": header,

                        "present": False,

                        "value": "Not Present"

                    })

            return results

        except Exception as error:

            print(f"Security Header Scan Error: {error}")

            return []

    def print_results(self, results):

        print("\n" + "=" * 60)
        print("SECURITY HEADERS")
        print("=" * 60)

        if not results:

            print("No results found.")
            return

        for item in results:

            status = "FOUND" if item["present"] else "MISSING"

            print(f"{item['header']}")
            print(f"Status : {status}")
            print(f"Value  : {item['value']}")
            print("-" * 60)