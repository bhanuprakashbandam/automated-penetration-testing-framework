from modules.network_recon.recon_manager import ReconManager
from modules.network_recon.host_discovery import HostDiscovery


class PenTestFramework:

    def __init__(self):
        self.recon = ReconManager()
        self.discovery = HostDiscovery()

    def banner(self):
        print("=" * 60)
        print(" AUTOMATED PENETRATION TESTING FRAMEWORK ")
        print("=" * 60)

    def menu(self):

        while True:

            self.banner()

            print("1. Host Discovery")
            print("2. Port Scan")
            print("3. Exit")

            choice = input("\nEnter Choice : ")

            if choice == "1":

                subnet = input("\nEnter Network (Example 192.168.20.0): ")

                hosts = self.discovery.discover(subnet)

                print("\nLive Hosts\n")

                for host in hosts:
                    print(host)

                input("\nPress Enter...")

            elif choice == "2":

                ip = input("Target IP : ")

                start = int(input("Start Port : "))

                end = int(input("End Port : "))

                self.recon.run(ip, start, end)

                input("\nPress Enter...")

            elif choice == "3":

                print("\nThank You")

                break

            else:

                print("\nInvalid Choice\n")


if __name__ == "__main__":

    PenTestFramework().menu()