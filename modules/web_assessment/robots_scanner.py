import requests


class RobotsScanner:
    """
    Scans and analyzes the robots.txt file.
    """

    def __init__(self, timeout=5):

        self.timeout = timeout

    def scan(self, ip, port=80):

        url = f"http://{ip}:{port}/robots.txt"

        result = {
            "url": url,
            "found": False,
            "status_code": None,
            "entries": []
        }

        try:

            response = requests.get(
                url,
                timeout=self.timeout,
                verify=False
            )

            result["status_code"] = response.status_code

            if response.status_code == 200:

                result["found"] = True

                lines = response.text.splitlines()

                for line in lines:

                    line = line.strip()

                    if line and not line.startswith("#"):

                        result["entries"].append(line)

            return result

        except requests.RequestException as error:

            print(f"Robots Scan Error: {error}")

            return result

    def print_results(self, result):

        print("\n" + "=" * 60)
        print("ROBOTS.TXT SCAN")
        print("=" * 60)

        print(f"URL         : {result['url']}")
        print(f"HTTP Status : {result['status_code']}")

        if result["found"]:

            print("robots.txt  : FOUND")
            print("\nEntries:")

            for entry in result["entries"]:

                print(f"  {entry}")

        else:

            print("robots.txt  : NOT FOUND")