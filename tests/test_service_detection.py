from modules.network_recon.service_fingerprint import ServiceFingerprint
from modules.network_recon.service_detector import ServiceDetector


def test_service_fingerprint_ports():
    fp = ServiceFingerprint()
    assert fp.identify(80) == "HTTP"
    assert fp.identify(443) == "HTTPS"
    assert fp.identify(22) == "SSH"
    assert fp.identify(21) == "FTP"
    assert fp.identify(3306) == "MYSQL"
    assert fp.identify(65432) == "Unknown"


def test_service_fingerprint_from_banner():
    fp = ServiceFingerprint()
    assert fp.identify_from_banner("SSH-2.0-OpenSSH_8.9p1", 2222) == "SSH"
    assert fp.identify_from_banner("HTTP/1.1 200 OK\r\nServer: Apache/2.4.52", 8080) == "HTTP"
    assert fp.identify_from_banner("220 (vsFTPd 3.0.3)", 2121) == "FTP"
    assert fp.identify_from_banner("220 mail.example.com ESMTP Postfix", 2525) == "SMTP"
    assert fp.identify_from_banner("Not Available", 80) == "HTTP"


def test_service_detector_basic():
    detector = ServiceDetector()
    res80 = detector.detect("127.0.0.1", 80)
    assert res80["port"] == 80
    assert res80["protocol"] == "tcp"
    assert res80["service"] == "HTTP"

    res_banner = detector.detect("127.0.0.1", 8888, banner="SSH-2.0-OpenSSH_8.9p1")
    assert res_banner["service"] == "SSH"

    res_unknown = detector.detect("127.0.0.1", 59999)
    assert res_unknown["service"] in ("unknown", "Unknown")


def test_service_detector_batch():
    detector = ServiceDetector()
    results = detector.detect_services("127.0.0.1", [(80, "HTTP"), (22, "SSH")])
    assert len(results) == 2
    assert results[0]["port"] == 80
    assert results[1]["port"] == 22
