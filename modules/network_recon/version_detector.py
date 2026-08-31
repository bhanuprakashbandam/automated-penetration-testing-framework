import re
from typing import Dict, Any


class VersionDetector:
    """
    Extracts product and version information strictly from observable banner evidence.
    Never invents or fabricates version numbers without evidence.
    """

    PATTERNS = [
        # OpenSSH (e.g. OpenSSH_8.9p1 Ubuntu-3ubuntu0.1)
        (r"openssh[_-]([0-9a-zA-Z\.\-\+]+)", "OpenSSH"),
        # Apache (e.g. Apache/2.4.52 (Ubuntu))
        (r"apache(?:/([0-9a-zA-Z\.\-]+))?", "Apache"),
        # Nginx (e.g. nginx/1.18.0)
        (r"nginx/([0-9a-zA-Z\.\-]+)", "nginx"),
        # Python SimpleHTTP / http.server (e.g. SimpleHTTP/0.6 Python/3.11.9 or Python/3.11.9)
        (r"simplehttp/([0-9a-zA-Z\.\-]+)", "SimpleHTTP"),
        (r"python/([0-9a-zA-Z\.\-]+)", "Python"),
        (r"werkzeug/([0-9a-zA-Z\.\-]+)", "Werkzeug"),
        # vsFTPd (e.g. vsFTPd 3.0.3)
        (r"vsftpd[\s/]([0-9a-zA-Z\.\-]+)", "vsftpd"),
        # ProFTPD (e.g. ProFTPD 1.3.5)
        (r"proftpd[\s/]([0-9a-zA-Z\.\-]+)", "ProFTPD"),
        # Pure-FTPd
        (r"pure-ftpd", "Pure-FTPd"),
        # Postfix
        (r"postfix", "Postfix"),
        # Exim (e.g. Exim 4.94.2)
        (r"exim[\s/]([0-9a-zA-Z\.\-]+)", "Exim"),
        # Sendmail (e.g. Sendmail 8.15.2)
        (r"sendmail[\s/]([0-9a-zA-Z\.\-]+)", "Sendmail"),
        # Microsoft IIS (e.g. Microsoft-IIS/10.0)
        (r"microsoft-iis/([0-9a-zA-Z\.\-]+)", "Microsoft-IIS"),
        # MySQL / MariaDB (e.g. 5.7.34-log or 10.5.9-MariaDB)
        (r"([0-9]+\.[0-9]+\.[0-9]+-[a-zA-Z0-9_\-]+)", "MySQL/MariaDB"),
        # Generic Server: header pattern (e.g. Server: CustomServer/1.2.3)
        (r"server:\s*([a-zA-Z0-9_\-]+)/([0-9a-zA-Z\.\-]+)", "ServerHeader"),
    ]

    def detect(self, banner: str) -> str:
        """
        Extracts product/version string from banner.
        Returns 'Unknown' if unavailable or unverifiable.
        """
        if not banner or banner in ("Not Available", "Connection Timed Out", "Connection Refused"):
            return "Unknown"

        banner_clean = banner.strip()
        banner_lower = banner_clean.lower()

        # Check explicit patterns
        for pattern, product_name in self.PATTERNS:
            match = re.search(pattern, banner_clean, re.IGNORECASE)
            if match:
                if match.groups() and match.group(1):
                    # Has explicit version capture
                    ver = match.group(1)
                    if product_name == "ServerHeader" and len(match.groups()) > 1:
                        return f"{match.group(1)}/{match.group(2)}"
                    return f"{product_name} {ver}" if " " not in product_name else f"{product_name}/{ver}"
                else:
                    # Product recognized without explicit version capture
                    return product_name

        # Fallback substring check
        if "openssh" in banner_lower:
            start = banner_lower.find("openssh")
            return banner_clean[start:].split()[0]
        elif "apache" in banner_lower:
            start = banner_lower.find("apache")
            return banner_clean[start:].split()[0]
        elif "vsftpd" in banner_lower:
            start = banner_lower.find("vsftpd")
            return banner_clean[start:].split()[0]
        elif "postfix" in banner_lower:
            return "Postfix"

        return "Unknown"

    def detect_details(self, banner: str) -> Dict[str, str]:
        """
        Extracts detailed product and version components.
        """
        if not banner or banner in ("Not Available", "Connection Timed Out", "Connection Refused"):
            return {"product": "unknown", "version": "unknown"}

        detected = self.detect(banner)
        if detected == "Unknown":
            return {"product": "unknown", "version": "unknown"}

        parts = detected.split(None, 1)
        if len(parts) == 2:
            return {"product": parts[0], "version": parts[1]}
        elif "/" in detected:
            sub = detected.split("/", 1)
            return {"product": sub[0], "version": sub[1]}
        else:
            return {"product": detected, "version": "unknown"}