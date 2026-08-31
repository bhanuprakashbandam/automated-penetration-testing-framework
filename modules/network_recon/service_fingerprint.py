class ServiceFingerprint:
    """
    Port and signature-based service fingerprinting.
    """

    def __init__(self):
        self.services = {
            20: "FTP-DATA",
            21: "FTP",
            22: "SSH",
            23: "TELNET",
            25: "SMTP",
            53: "DNS",
            67: "DHCP",
            68: "DHCP",
            69: "TFTP",
            80: "HTTP",
            110: "POP3",
            111: "RPC",
            123: "NTP",
            135: "MSRPC",
            137: "NETBIOS",
            138: "NETBIOS",
            139: "SMB",
            143: "IMAP",
            161: "SNMP",
            389: "LDAP",
            443: "HTTPS",
            445: "SMB",
            465: "SMTPS",
            587: "SMTP-SUBMISSION",
            636: "LDAPS",
            993: "IMAPS",
            995: "POP3S",
            1433: "MSSQL",
            1521: "ORACLE",
            2049: "NFS",
            3306: "MYSQL",
            3389: "RDP",
            5432: "POSTGRESQL",
            5900: "VNC",
            6379: "REDIS",
            8000: "HTTP-ALT",
            8080: "HTTP-ALT",
            8180: "TOMCAT",
            8443: "HTTPS-ALT",
            8888: "HTTP-ALT",
            9200: "ELASTICSEARCH",
            27017: "MONGODB"
        }

    def identify(self, port: int) -> str:
        """
        Identify service name by port number.
        Returns 'Unknown' if not found in known database.
        """
        return self.services.get(int(port), "Unknown")

    def identify_from_banner(self, banner: str, port: int = None) -> str:
        """
        Infer service from banner content or fallback to port lookup.
        """
        if not banner or banner in ("Not Available", "Connection Timed Out", "Connection Refused"):
            return self.identify(port) if port is not None else "Unknown"

        banner_lower = banner.lower()

        if "http/" in banner_lower or "html" in banner_lower or "server:" in banner_lower:
            return "HTTP"
        if "ssh-" in banner_lower or "openssh" in banner_lower:
            return "SSH"
        if "220" in banner_lower and ("ftp" in banner_lower or "vsftpd" in banner_lower or "pure-ftpd" in banner_lower or "filezilla" in banner_lower):
            return "FTP"
        if "220" in banner_lower and ("smtp" in banner_lower or "postfix" in banner_lower or "esmtp" in banner_lower or "sendmail" in banner_lower):
            return "SMTP"
        if "mysql" in banner_lower or "mariadb" in banner_lower:
            return "MYSQL"
        if "redis" in banner_lower:
            return "REDIS"
        if "rfb" in banner_lower:
            return "VNC"

        return self.identify(port) if port is not None else "Unknown"