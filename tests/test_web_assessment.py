from unittest.mock import patch, MagicMock
from modules.web_assessment.security_headers import SecurityHeaders
from modules.web_assessment.robots_scanner import RobotsScanner
from modules.web_assessment.technology_detector import TechnologyDetector


@patch("requests.get")
def test_security_headers_scan(mock_get):
    mock_resp = MagicMock()
    mock_resp.headers = {
        "Content-Security-Policy": "default-src 'self'",
        "X-Frame-Options": "DENY"
    }
    mock_get.return_value = mock_resp

    scanner = SecurityHeaders()
    results = scanner.scan("127.0.0.1", 80)

    csp_item = next(item for item in results if item["header"] == "Content-Security-Policy")
    assert csp_item["present"] is True

    hsts_item = next(item for item in results if item["header"] == "Strict-Transport-Security")
    assert hsts_item["present"] is False


@patch("requests.get")
def test_robots_scanner(mock_get):
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.text = "User-agent: *\nDisallow: /admin\nDisallow: /secret"
    mock_get.return_value = mock_resp

    scanner = RobotsScanner()
    result = scanner.scan("127.0.0.1", 80)

    assert result["found"] is True
    assert len(result["entries"]) == 3
    assert "Disallow: /admin" in result["entries"]


@patch("requests.get")
def test_technology_detector(mock_get):
    mock_resp = MagicMock()
    mock_resp.headers = {"Server": "Apache/2.4.52", "X-Powered-By": "PHP/8.1"}
    mock_resp.text = "<html><script src='/js/jquery.min.js'></script></html>"
    mock_resp.cookies = {}
    mock_get.return_value = mock_resp

    detector = TechnologyDetector()
    technologies = detector.detect("127.0.0.1", 80)

    types = [t["type"] for t in technologies]
    assert "Server" in types
    assert "Language" in types
    assert "Library" in types
