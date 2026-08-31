from modules.network_recon.version_detector import VersionDetector
from modules.network_recon.os_detector import OSDetector


def test_version_detector():
    vd = VersionDetector()

    assert "OpenSSH" in vd.detect("SSH-2.0-OpenSSH_8.9p1 Ubuntu-3ubuntu0.1")
    assert "8.9p1" in vd.detect("SSH-2.0-OpenSSH_8.9p1 Ubuntu-3ubuntu0.1")

    assert "Apache" in vd.detect("HTTP/1.1 200 OK\r\nServer: Apache/2.4.52 (Ubuntu)")
    assert "2.4.52" in vd.detect("HTTP/1.1 200 OK\r\nServer: Apache/2.4.52 (Ubuntu)")

    assert "nginx" in vd.detect("Server: nginx/1.18.0")
    assert "1.18.0" in vd.detect("Server: nginx/1.18.0")

    assert "vsftpd" in vd.detect("220 (vsFTPd 3.0.3)")
    assert "3.0.3" in vd.detect("220 (vsFTPd 3.0.3)")

    assert vd.detect(None) == "Unknown"
    assert vd.detect("Not Available") == "Unknown"
    assert vd.detect("Some random banner without version") == "Unknown"


def test_version_detector_details():
    vd = VersionDetector()
    details = vd.detect_details("Server: Apache/2.4.52 (Ubuntu)")
    assert details["product"].lower() == "apache"
    assert details["version"] == "2.4.52"

    unknown = vd.detect_details("random banner")
    assert unknown["product"] == "unknown"
    assert unknown["version"] == "unknown"


def test_os_detector():
    od = OSDetector()

    assert od.detect("SSH-2.0-OpenSSH_8.9p1 Ubuntu-3ubuntu0.1") == "Ubuntu Linux"
    assert od.detect("Server: Apache/2.4.52 (Debian)") == "Debian Linux"
    assert od.detect("Server: Apache/2.4.37 (CentOS)") == "CentOS Linux"
    assert od.detect("Server: Microsoft-IIS/10.0") == "Windows (IIS)"
    assert od.detect("Server: nginx/1.20 (Windows)") == "Microsoft Windows"
    assert od.detect("Alpine Linux 3.16") == "Alpine Linux"
    assert od.detect("Not Available") == "Unknown"
    assert od.detect("Random text with no OS info") == "Unknown"
