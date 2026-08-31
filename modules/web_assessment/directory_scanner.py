import requests


class DirectoryScanner:
    """
    Scans common web directories and files.
    """

    def __init__(self, timeout=5):

        self.timeout = timeout

        self.common_paths = [

            "/admin",
            "/login",
            "/administrator",
            "/phpmyadmin",
            "/robots.txt",
            "/uploads",
            "/images",
            "/css",
            "/js",
            "/backup",
            "/config",
            "/api",
            "/dashboard",
            "/register",
            "/assets"

        ]

    def scan(self, ip, port=80):

        results = []

        base_url = f"http://{ip}:{port}"

        try:

            for path in self.common_paths:

                url = base_url + path

                try:

                    response = requests.get(
                        url,
                        timeout=self.timeout,
                        allow_redirects=False,
                        verify=False
                    )

                    if response.status_code in [200, 301, 302, 401, 403]:

                        results.append({

                            "path": path,

                            "status_code": response.status_code,

                            "found": True

                        })

                    else:

                        results.append({

                            "path": path,

                            "status_code": response.status_code,

                            "found": False

                        })

                except requests.RequestException:

                    results.append({

                        "path": path,

                        "status_code": "Connection Failed",

                        "found": False

                    })

            return results

        except Exception as error:

            print(f"Directory Scan Error: {error}")

            return []

    def print_results(self, results):

        print("\n" + "=" * 60)
        print("DIRECTORY ENUMERATION")
        print("=" * 60)

        if not results:

            print("No directories scanned.")
            return

        for result in results:

            if result["found"]:

                print(f"[FOUND] {result['path']} ({result['status_code']})")

            else:

                print(f"[NOT FOUND] {result['path']} ({result['status_code']})")