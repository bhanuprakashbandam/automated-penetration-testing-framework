from modules.vulnerability_assessment.cve_matcher import CVEMatcher
from modules.network_recon.network_inventory import NetworkAsset


def test_cve_matcher_verified_match():
    matcher = CVEMatcher()

    match_vsftpd = matcher.match("vsFTPd 2.3.4")
    assert match_vsftpd["found"] is True
    assert match_vsftpd["cve"] == "CVE-2011-2523"
    assert match_vsftpd["severity"] == "Critical"
    assert len(match_vsftpd["references"]) > 0

    match_openssh = matcher.match("OpenSSH_4.7p1")
    assert match_openssh["found"] is True
    assert match_openssh["cve"] == "CVE-2008-4109"

    match_samba = matcher.match("Samba 3.0.20")
    assert match_samba["found"] is True
    assert match_samba["cve"] == "CVE-2007-2447"


def test_cve_matcher_unknown_version_handling():
    matcher = CVEMatcher()

    # Unknown / empty version strings should not match or cause false positives
    res_none = matcher.match(None)
    assert res_none["found"] is False
    assert res_none["reason"] == "insufficient_version_evidence"

    res_unknown = matcher.match("Unknown")
    assert res_unknown["found"] is False
    assert res_unknown["reason"] == "insufficient_version_evidence"

    res_not_avail = matcher.match("Not Available")
    assert res_not_avail["found"] is False
    assert res_not_avail["reason"] == "insufficient_version_evidence"


def test_cve_matcher_unmatched_safe_version():
    matcher = CVEMatcher()

    res_safe = matcher.match("OpenSSH 9.5p1")
    assert res_safe["found"] is False
    assert res_safe["reason"] == "no_known_cve_match"

    res_python = matcher.match("Python/3.11.9 SimpleHTTP")
    assert res_python["found"] is False
    assert res_python["reason"] == "no_known_cve_match"


def test_cve_matcher_network_asset():
    matcher = CVEMatcher()

    asset_vuln = NetworkAsset(
        target="192.168.1.50",
        host="192.168.1.50",
        port=21,
        service="FTP",
        product="vsFTPd",
        version="2.3.4",
        banner="220 (vsFTPd 2.3.4)"
    )
    match_asset = matcher.match_asset(asset_vuln)
    assert match_asset["found"] is True
    assert match_asset["cve"] == "CVE-2011-2523"

    asset_safe = NetworkAsset(
        target="127.0.0.1",
        host="127.0.0.1",
        port=8000,
        service="HTTP",
        product="SimpleHTTP",
        version="0.6",
        banner="SimpleHTTP/0.6 Python/3.11.9"
    )
    match_safe = matcher.match_asset(asset_safe)
    assert match_safe["found"] is False
