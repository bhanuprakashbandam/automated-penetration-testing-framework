class DefaultCredentials:
    """
    Checks for well-known default credentials
    associated with common services.
    """

    def __init__(self):

        self.default_credentials = {

            "ftp": [
                ("admin", "admin"),
                ("ftp", "ftp"),
                ("anonymous", "")
            ],

            "ssh": [
                ("root", "root"),
                ("admin", "admin")
            ],

            "telnet": [
                ("admin", "admin"),
                ("root", "root")
            ],

            "mysql": [
                ("root", ""),
                ("root", "root")
            ],

            "apache": [
                ("admin", "admin")
            ],

            "tomcat": [
                ("tomcat", "tomcat"),
                ("admin", "admin")
            ]
        }

    def check(self, service):

        service = service.lower()

        if service in self.default_credentials:

            return {
                "service": service,
                "found": True,
                "credentials": self.default_credentials[service]
            }

        return {
            "service": service,
            "found": False,
            "credentials": []
        }

    def print_results(self, result):

        print("\n" + "=" * 60)
        print("DEFAULT CREDENTIALS CHECK")
        print("=" * 60)

        print(f"Service : {result['service']}")

        if result["found"]:

            print("Known Default Credentials:")

            for username, password in result["credentials"]:

                pwd = password if password else "<empty>"

                print(f"Username : {username}")
                print(f"Password : {pwd}")
                print("-" * 40)

        else:

            print("No default credentials found.")