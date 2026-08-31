class OSDetector:
    """
    Infers target operating system strictly from observable banner clues.
    Never assumes or fabricates an operating system without evidence.
    """

    def detect(self, banner: str) -> str:
        """
        Detects OS family from banner text.
        Returns 'Unknown' if no verifiable clues are present.
        """
        if not banner or banner in ("Not Available", "Connection Timed Out", "Connection Refused"):
            return "Unknown"

        banner_lower = banner.lower()

        if "ubuntu" in banner_lower:
            return "Ubuntu Linux"
        elif "debian" in banner_lower:
            return "Debian Linux"
        elif "centos" in banner_lower:
            return "CentOS Linux"
        elif "red hat" in banner_lower or "rhel" in banner_lower:
            return "Red Hat Enterprise Linux"
        elif "fedora" in banner_lower:
            return "Fedora Linux"
        elif "alpine" in banner_lower:
            return "Alpine Linux"
        elif "freebsd" in banner_lower:
            return "FreeBSD"
        elif "windows" in banner_lower or "win32" in banner_lower or "win64" in banner_lower:
            return "Microsoft Windows"
        elif "iis" in banner_lower or "microsoft-iis" in banner_lower:
            return "Windows (IIS)"
        elif "darwin" in banner_lower or "macos" in banner_lower:
            return "macOS"
        elif "linux" in banner_lower:
            return "Linux"
        elif "apache" in banner_lower and ("unix" in banner_lower or "posix" in banner_lower):
            return "Linux/Unix (Apache)"

        return "Unknown"