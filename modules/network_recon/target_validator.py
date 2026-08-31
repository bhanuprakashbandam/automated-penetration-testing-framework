import ipaddress
import re


class TargetValidator:
    """
    Validates target specifications for authorized security testing.
    Supports localhost, IPv4 addresses, IPv4 CIDR ranges, and valid hostnames.
    """

    HOSTNAME_REGEX = re.compile(
        r"^(?=.{1,253}$)(?!-)[A-Za-z0-9-]{1,63}(?<!-)(\.[A-Za-z0-9-]{1,63}(?<!-))*$"
    )

    @classmethod
    def is_valid_ipv4(cls, target: str) -> bool:
        """Check if target is a valid IPv4 address."""
        try:
            ip = ipaddress.IPv4Address(target.strip())
            return True
        except (ipaddress.AddressValueError, ValueError, AttributeError):
            return False

    @classmethod
    def is_valid_cidr(cls, target: str) -> bool:
        """Check if target is a valid IPv4 CIDR network (e.g. 192.168.1.0/24)."""
        try:
            if "/" not in target:
                return False
            network = ipaddress.IPv4Network(target.strip(), strict=False)
            return True
        except (ipaddress.NetmaskValueError, ipaddress.AddressValueError, ValueError, AttributeError):
            return False

    @classmethod
    def is_localhost(cls, target: str) -> bool:
        """Check if target refers to localhost."""
        if not target or not isinstance(target, str):
            return False
        cleaned = target.strip().lower()
        return cleaned in ("localhost", "127.0.0.1", "::1", "0.0.0.0")

    @classmethod
    def is_valid_hostname(cls, target: str) -> bool:
        """Check if target is a valid hostname format."""
        if not target or not isinstance(target, str):
            return False
        cleaned = target.strip().lower()
        if cleaned == "localhost":
            return True
        return bool(cls.HOSTNAME_REGEX.match(cleaned))

    @classmethod
    def validate_target(cls, target: str) -> dict:
        """
        Validates target and returns structured information.
        Raises ValueError on invalid target.
        """
        if not target or not isinstance(target, str):
            raise ValueError("Target cannot be empty or non-string.")

        cleaned = target.strip()
        if not cleaned:
            raise ValueError("Target cannot be empty or whitespace.")

        # Check localhost
        if cls.is_localhost(cleaned):
            return {
                "valid": True,
                "target": "127.0.0.1" if cleaned.lower() in ("localhost", "0.0.0.0") else cleaned,
                "original": cleaned,
                "type": "localhost",
                "is_network": False
            }

        # Check IPv4
        if cls.is_valid_ipv4(cleaned):
            return {
                "valid": True,
                "target": cleaned,
                "original": cleaned,
                "type": "ipv4",
                "is_network": False
            }

        # Check CIDR
        if cls.is_valid_cidr(cleaned):
            net = ipaddress.IPv4Network(cleaned, strict=False)
            return {
                "valid": True,
                "target": str(net),
                "original": cleaned,
                "type": "cidr",
                "is_network": True,
                "num_hosts": net.num_addresses
            }

        # Check Hostname
        if cls.is_valid_hostname(cleaned):
            return {
                "valid": True,
                "target": cleaned,
                "original": cleaned,
                "type": "hostname",
                "is_network": False
            }

        raise ValueError(f"Invalid target specification: '{target}'. Must be a valid IPv4, CIDR, or hostname.")

    @classmethod
    def expand_network(cls, cidr: str, max_hosts: int = 256) -> list:
        """
        Expands a CIDR network into a list of host IP strings.
        Capped to max_hosts to prevent runaway execution in lab environments.
        """
        network = ipaddress.IPv4Network(cidr.strip(), strict=False)
        hosts = [str(ip) for ip in network.hosts()]
        if len(hosts) > max_hosts:
            raise ValueError(
                f"Network {cidr} contains {len(hosts)} hosts, exceeding maximum allowed limit of {max_hosts}."
            )
        return hosts

    @classmethod
    def validate_port_range(cls, start_port: int, end_port: int) -> tuple:
        """
        Validates start and end port numbers.
        Returns (start_port, end_port).
        """
        try:
            start = int(start_port)
            end = int(end_port)
        except (ValueError, TypeError):
            raise ValueError("Ports must be valid integers.")

        if not (1 <= start <= 65535):
            raise ValueError(f"Start port {start} is out of valid range (1-65535).")
        if not (1 <= end <= 65535):
            raise ValueError(f"End port {end} is out of valid range (1-65535).")
        if start > end:
            raise ValueError(f"Start port {start} cannot be greater than end port {end}.")

        return start, end
