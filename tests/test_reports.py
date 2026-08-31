import os
import json
import csv
from modules.network_recon.report_generator import ReportGenerator
from modules.network_recon.csv_report import CSVReport
from modules.network_recon.html_report import HTMLReport


def test_json_report_generation():
    rg = ReportGenerator()
    results = [
        {"port": 80, "service": "HTTP", "version": "Apache 2.4.52", "operating_system": "Ubuntu", "banner": "Apache"},
        {"port": 22, "service": "SSH", "version": "OpenSSH 8.9p1", "operating_system": "Ubuntu", "banner": "OpenSSH"}
    ]

    filepath = rg.generate_json("127.0.0.1", results)
    assert os.path.exists(filepath)

    with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)

    assert data["target_ip"] == "127.0.0.1"
    assert data["total_open_ports"] == 2
    assert len(data["scan_results"]) == 2


def test_csv_report_generation():
    csv_gen = CSVReport()
    results = [
        {"port": 80, "service": "HTTP", "version": "Apache 2.4.52", "operating_system": "Ubuntu", "banner": "Apache"}
    ]

    filepath = csv_gen.generate("127.0.0.1", results)
    assert os.path.exists(filepath)

    with open(filepath, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        rows = list(reader)

    assert rows[0] == ["Port", "Service", "Version", "Operating System", "Banner"]
    assert rows[1][0] == "80"
    assert rows[1][1] == "HTTP"


def test_html_report_generation():
    html_gen = HTMLReport()
    results = [
        {"port": 80, "service": "HTTP", "version": "Apache 2.4.52", "operating_system": "Ubuntu", "banner": "Apache"}
    ]

    filepath = html_gen.generate("127.0.0.1", results)
    assert os.path.exists(filepath)

    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    assert "<title>Penetration Testing Reconnaissance Report - 127.0.0.1</title>" in content
    assert "HTTP" in content
    assert "80" in content
