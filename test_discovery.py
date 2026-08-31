from modules.network_recon.host_discovery import HostDiscovery

if __name__ == "__main__":
    hd = HostDiscovery()
    hosts = hd.discover("127.0.0.1")
    print("\nLive Hosts:")
    for host in hosts:
        print(f" [+] {host}")