import json
import csv
import html
import os
from datetime import datetime
from typing import List, Dict, Any, Union
from config import Config


class WiFiReport:
    """
    Generates structured Wi-Fi Security Assessment Reports in JSON, CSV, and responsive HTML formats.
    """

    def __init__(self, output_dir: str = None):
        self.output_dir = output_dir if output_dir is not None else Config.REPORT_FOLDER
        os.makedirs(self.output_dir, exist_ok=True)

    def _safe_timestamp(self) -> str:
        return datetime.now().strftime("%Y%m%d_%H%M%S")

    def generate_json(
        self,
        target: str,
        interfaces: List[Union[Dict[str, Any], Any]],
        networks: List[Union[Dict[str, Any], Any]],
        findings: List[Union[Dict[str, Any], Any]],
        evidence: List[Union[Dict[str, Any], Any]],
        summary: Dict[str, Any]
    ) -> str:
        """
        Generates and saves a JSON Wi-Fi assessment report.
        """
        ts = self._safe_timestamp()
        filename = os.path.join(self.output_dir, f"wifi_assessment_{ts}.json")

        iface_dicts = [i.to_dict() if hasattr(i, "to_dict") else i for i in interfaces]
        net_dicts = [n.to_dict() if hasattr(n, "to_dict") else n for n in networks]
        find_dicts = [f.to_dict() if hasattr(f, "to_dict") else f for f in findings]
        evid_dicts = [e.to_dict() if hasattr(e, "to_dict") else e for e in evidence]

        report_payload = {
            "metadata": {
                "report_title": "Passive Wi-Fi Security Assessment Report",
                "target_scope": target,
                "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "assessment_type": "Passive Wireless Security & Configuration Audit",
                "classification": "Confidential / Authorized Assessment"
            },
            "summary": summary,
            "interfaces": iface_dicts,
            "discovered_networks": net_dicts,
            "security_findings": find_dicts,
            "technical_evidence": evid_dicts,
            "methodology_limitations": [
                "Assessment conducted exclusively using passive, OS-supported wireless interfaces.",
                "Zero packet injection, frame modification, or deauthentication attacks were performed.",
                "Results reflect wireless environment visible at the time of scanning."
            ]
        }

        with open(filename, "w", encoding="utf-8") as f:
            json.dump(report_payload, f, indent=4)

        return filename

    def generate_csv(
        self,
        target: str,
        networks: List[Union[Dict[str, Any], Any]],
        findings: List[Union[Dict[str, Any], Any]]
    ) -> str:
        """
        Generates and saves a tabular CSV Wi-Fi assessment report.
        """
        ts = self._safe_timestamp()
        filename = os.path.join(self.output_dir, f"wifi_assessment_{ts}.csv")

        net_dicts = [n.to_dict() if hasattr(n, "to_dict") else n for n in networks]
        find_dicts = [f.to_dict() if hasattr(f, "to_dict") else f for f in findings]

        with open(filename, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)

            # Section 1: Findings Table
            writer.writerow(["=== SECURITY FINDINGS ==="])
            writer.writerow(["Finding ID", "Severity", "Risk Score", "Title", "Category", "BSSID/Host", "Description", "Evidence", "Remediation"])
            for f in find_dicts:
                writer.writerow([
                    f.get("id", ""),
                    f.get("severity", ""),
                    f.get("risk_score", 0.0),
                    f.get("title", ""),
                    f.get("category", ""),
                    f.get("host", ""),
                    f.get("description", ""),
                    f.get("evidence", ""),
                    f.get("remediation", "")
                ])

            writer.writerow([])
            # Section 2: Discovered Networks Table
            writer.writerow(["=== DISCOVERED WIRELESS NETWORKS ==="])
            writer.writerow(["SSID", "BSSID", "Signal %", "Channel", "Band", "Radio Type", "Security Type", "Authentication", "Encryption", "Hidden"])
            for n in net_dicts:
                sec = n.get("security", {})
                writer.writerow([
                    n.get("ssid", ""),
                    n.get("bssid", ""),
                    n.get("signal_percent", 0),
                    n.get("channel", ""),
                    n.get("band", ""),
                    n.get("radio_type", ""),
                    sec.get("security_type", ""),
                    sec.get("authentication", ""),
                    sec.get("encryption", ""),
                    "Yes" if n.get("is_hidden") else "No"
                ])

        return filename

    def generate_html(
        self,
        target: str,
        interfaces: List[Union[Dict[str, Any], Any]],
        networks: List[Union[Dict[str, Any], Any]],
        findings: List[Union[Dict[str, Any], Any]],
        evidence: List[Union[Dict[str, Any], Any]],
        summary: Dict[str, Any]
    ) -> str:
        """
        Generates modern, responsive executive HTML Wi-Fi security report.
        """
        ts = self._safe_timestamp()
        filename = os.path.join(self.output_dir, f"wifi_assessment_{ts}.html")

        iface_dicts = [i.to_dict() if hasattr(i, "to_dict") else i for i in interfaces]
        net_dicts = [n.to_dict() if hasattr(n, "to_dict") else n for n in networks]
        find_dicts = [f.to_dict() if hasattr(f, "to_dict") else f for f in findings]
        evid_dicts = [e.to_dict() if hasattr(e, "to_dict") else e for e in evidence]

        gen_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        overall_risk = html.escape(str(summary.get("overall_risk_level", "CLEAN / INFORMATIONAL")))
        max_score = html.escape(str(summary.get("max_risk_score", 0.0)))
        sev_dist = summary.get("severity_distribution", {})

        # Interfaces Table Rows
        iface_rows = []
        for iface in iface_dicts:
            iname = html.escape(str(iface.get("name", "Unknown")))
            state = html.escape(str(iface.get("state", "disconnected")))
            mac = html.escape(str(iface.get("physical_address", "Unknown")))
            cssid = html.escape(str(iface.get("ssid") or "None"))
            cbssid = html.escape(str(iface.get("bssid") or "N/A"))
            cauth = html.escape(str(iface.get("authentication", "Unknown")))
            csig = html.escape(str(iface.get("signal_percent") or "N/A"))
            desc = html.escape(str(iface.get("description", "")))

            badge_cls = "badge-success" if state == "connected" else "badge-info"
            iface_rows.append(f"""
            <tr>
                <td><strong>{iname}</strong></td>
                <td><span class="badge {badge_cls}">{state}</span></td>
                <td><code>{mac}</code></td>
                <td>{cssid}</td>
                <td><code>{cbssid}</code></td>
                <td>{cauth}</td>
                <td>{csig}%</td>
                <td>{desc}</td>
            </tr>
            """)
        iface_table_html = "\n".join(iface_rows) if iface_rows else "<tr><td colspan='8' style='text-align:center;'>No wireless interfaces detected.</td></tr>"

        # Networks Table Rows
        net_rows = []
        for n in net_dicts:
            ssid = html.escape(str(n.get("ssid", "")))
            bssid = html.escape(str(n.get("bssid", "")))
            sig = html.escape(str(n.get("signal_percent", 0)))
            chan = html.escape(str(n.get("channel") or "N/A"))
            band = html.escape(str(n.get("band", "Unknown")))
            radio = html.escape(str(n.get("radio_type", "Unknown")))
            sec = n.get("security", {})
            stype = html.escape(str(sec.get("security_type", "Unknown")))
            sauth = html.escape(str(sec.get("authentication", "Unknown")))
            senc = html.escape(str(sec.get("encryption", "Unknown")))

            # Color badge for security type
            if sec.get("is_open"):
                sec_badge = '<span class="badge badge-high">Open</span>'
            elif sec.get("is_wep"):
                sec_badge = '<span class="badge badge-critical">WEP</span>'
            elif sec.get("is_wpa_legacy"):
                sec_badge = '<span class="badge badge-medium">WPA1</span>'
            elif sec.get("is_wpa3"):
                sec_badge = '<span class="badge badge-success">WPA3</span>'
            else:
                sec_badge = f'<span class="badge badge-low">{stype}</span>'

            net_rows.append(f"""
            <tr>
                <td><strong>{ssid}</strong></td>
                <td><code>{bssid}</code></td>
                <td>{sec_badge}</td>
                <td>{sauth} / {senc}</td>
                <td>{chan} ({band})</td>
                <td>{radio}</td>
                <td>
                    <div style="display:flex; align-items:center; gap:8px;">
                        <span>{sig}%</span>
                        <div style="flex:1; background:#334155; height:6px; border-radius:3px; overflow:hidden;">
                            <div style="background:#38bdf8; width:{sig}%; height:100%;"></div>
                        </div>
                    </div>
                </td>
            </tr>
            """)
        net_table_html = "\n".join(net_rows) if net_rows else "<tr><td colspan='7' style='text-align:center;'>No wireless networks visible.</td></tr>"

        # Findings HTML
        findings_html_list = []
        for f in find_dicts:
            f_id = html.escape(str(f.get("id", "")))
            sev = html.escape(str(f.get("severity", "Info")))
            score = html.escape(str(f.get("risk_score", 0.0)))
            title = html.escape(str(f.get("title", "")))
            cat = html.escape(str(f.get("category", "General")))
            host = html.escape(str(f.get("host", "")))
            desc = html.escape(str(f.get("description", "")))
            evid = html.escape(str(f.get("evidence", "")))
            remed = html.escape(str(f.get("remediation", "")))
            sev_class = sev.lower()

            findings_html_list.append(f"""
            <div class="card finding-card">
                <div class="finding-header">
                    <div class="finding-title-group">
                        <span class="badge badge-{sev_class}">{sev}</span>
                        <span class="badge badge-score">Score: {score}</span>
                        <span class="finding-title">{title}</span>
                    </div>
                    <span class="finding-meta">Target: {host} | {cat}</span>
                </div>
                <div class="finding-body">
                    <p><strong>Description:</strong> {desc}</p>
                    <div class="evidence-block">
                        <strong>Observed Technical Evidence:</strong>
                        <pre><code>{evid}</code></pre>
                    </div>
                    <div class="remediation-block">
                        <strong>Defensive Remediation:</strong> {remed}
                    </div>
                </div>
            </div>
            """)
        findings_content_html = "\n".join(findings_html_list) if findings_html_list else "<div class='card' style='padding:20px; text-align:center;'><p style='color:var(--text-muted);'>No wireless security vulnerabilities identified.</p></div>"

        # Evidence rows
        evidence_rows = []
        for e in evid_dicts:
            eid = html.escape(str(e.get("id", "")))
            etype = html.escape(str(e.get("evidence_type", "")))
            esrc = html.escape(str(e.get("source", "")))
            etime = html.escape(str(e.get("timestamp", "")))
            edata = html.escape(str(e.get("data", "")))

            evidence_rows.append(f"""
            <tr>
                <td><code>{eid}</code></td>
                <td><span class="badge badge-info">{etype}</span></td>
                <td>{esrc}</td>
                <td>{etime}</td>
                <td><code>{edata}</code></td>
            </tr>
            """)
        evidence_table_html = "\n".join(evidence_rows) if evidence_rows else "<tr><td colspan='5' style='text-align:center;'>No technical evidence items logged.</td></tr>"

        html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Passive Wi-Fi Security Assessment Report</title>
    <style>
        :root {{
            --bg: #0b1120;
            --surface: #1e293b;
            --surface-alt: #0f172a;
            --surface-border: #334155;
            --primary: #38bdf8;
            --text: #f8fafc;
            --text-muted: #94a3b8;
            --code-bg: #020617;
            --critical: #ef4444;
            --high: #f97316;
            --medium: #eab308;
            --low: #3b82f6;
            --info: #64748b;
            --success: #22c55e;
        }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            margin: 0;
            padding: 30px;
            background-color: var(--bg);
            color: var(--text);
            line-height: 1.6;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
        }}
        .header {{
            background: var(--surface);
            padding: 28px;
            border-radius: 12px;
            border: 1px solid var(--surface-border);
            margin-bottom: 24px;
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.3);
        }}
        h1 {{
            margin: 0 0 8px 0;
            font-size: 24px;
            color: var(--primary);
        }}
        h2 {{
            font-size: 18px;
            margin: 32px 0 16px 0;
            padding-bottom: 8px;
            border-bottom: 1px solid var(--surface-border);
            color: var(--text);
        }}
        .meta-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 12px;
            margin-top: 18px;
            background: var(--surface-alt);
            padding: 16px;
            border-radius: 8px;
            border: 1px solid var(--surface-border);
        }}
        .meta-item {{ font-size: 13px; }}
        .meta-label {{
            color: var(--text-muted);
            font-size: 11px;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }}
        .meta-val {{ font-weight: 600; margin-top: 2px; }}
        .summary-cards {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(130px, 1fr));
            gap: 12px;
            margin-top: 18px;
        }}
        .card {{
            background: var(--surface);
            border-radius: 10px;
            border: 1px solid var(--surface-border);
            padding: 16px;
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.2);
        }}
        .stat-card {{
            text-align: center;
            background: var(--surface-alt);
        }}
        .card-num {{ font-size: 26px; font-weight: 700; }}
        .card-label {{
            font-size: 11px;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            color: var(--text-muted);
            margin-top: 4px;
        }}
        .critical {{ color: var(--critical); }}
        .high {{ color: var(--high); }}
        .medium {{ color: var(--medium); }}
        .low {{ color: var(--low); }}
        .info {{ color: var(--info); }}
        .success {{ color: var(--success); }}

        table {{
            width: 100%;
            border-collapse: collapse;
            background: var(--surface);
            border-radius: 8px;
            overflow: hidden;
            border: 1px solid var(--surface-border);
            font-size: 13px;
        }}
        th, td {{
            padding: 12px 14px;
            text-align: left;
            border-bottom: 1px solid var(--surface-border);
        }}
        th {{
            background: var(--surface-alt);
            color: var(--text-muted);
            text-transform: uppercase;
            font-size: 11px;
            letter-spacing: 0.5px;
        }}
        tr:last-child td {{ border-bottom: none; }}

        .finding-card {{
            margin-bottom: 16px;
            padding: 0;
            overflow: hidden;
        }}
        .finding-header {{
            background: var(--surface-alt);
            padding: 14px 18px;
            border-bottom: 1px solid var(--surface-border);
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 10px;
        }}
        .finding-title-group {{
            display: flex;
            align-items: center;
            gap: 10px;
            flex-wrap: wrap;
        }}
        .finding-title {{ font-size: 15px; font-weight: 600; }}
        .finding-meta {{
            font-size: 12px;
            color: var(--text-muted);
            font-family: ui-monospace, SFMono-Regular, monospace;
        }}
        .finding-body {{ padding: 16px 18px; font-size: 14px; }}
        .finding-body p {{ margin: 6px 0; }}
        .evidence-block {{
            background: var(--code-bg);
            padding: 10px 14px;
            border-radius: 6px;
            border: 1px solid var(--surface-border);
            margin: 10px 0;
        }}
        .evidence-block pre {{
            margin: 6px 0 0 0;
            white-space: pre-wrap;
            word-break: break-all;
            font-size: 12px;
            color: #cbd5e1;
        }}
        .remediation-block {{
            color: var(--success);
            background: rgba(34, 197, 94, 0.08);
            padding: 10px 14px;
            border-radius: 6px;
            border-left: 3px solid var(--success);
            margin-top: 10px;
        }}

        .badge {{
            display: inline-block;
            padding: 3px 8px;
            border-radius: 5px;
            font-size: 11px;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }}
        .badge-critical {{ background: rgba(239, 68, 68, 0.2); color: var(--critical); border: 1px solid var(--critical); }}
        .badge-high {{ background: rgba(249, 115, 22, 0.2); color: var(--high); border: 1px solid var(--high); }}
        .badge-medium {{ background: rgba(234, 179, 8, 0.2); color: var(--medium); border: 1px solid var(--medium); }}
        .badge-low {{ background: rgba(59, 130, 246, 0.2); color: var(--low); border: 1px solid var(--low); }}
        .badge-info {{ background: rgba(100, 116, 139, 0.2); color: var(--info); border: 1px solid var(--info); }}
        .badge-success {{ background: rgba(34, 197, 94, 0.2); color: var(--success); border: 1px solid var(--success); }}
        .badge-score {{ background: rgba(255, 255, 255, 0.08); color: var(--text); border: 1px solid var(--surface-border); }}
        code {{ font-family: ui-monospace, SFMono-Regular, monospace; font-size: 12px; }}
    </style>
</head>
<body>
    <div class="container">
        <!-- 1. Executive Summary & Assessment Metadata -->
        <div class="header">
            <h1>Passive Wi-Fi Security Assessment Report</h1>
            <p style="margin: 0; color: var(--text-muted);">Non-Invasive Wireless Interface Inspection & Nearby Network Security Audit</p>

            <div class="meta-grid">
                <div class="meta-item"><div class="meta-label">Scope</div><div class="meta-val">{html.escape(target)}</div></div>
                <div class="meta-item"><div class="meta-label">Generated On</div><div class="meta-val">{gen_time}</div></div>
                <div class="meta-item"><div class="meta-label">Overall Risk Level</div><div class="meta-val" style="color:var(--primary);">{overall_risk}</div></div>
                <div class="meta-item"><div class="meta-label">Max Risk Score</div><div class="meta-val">{max_score} / 10.0</div></div>
            </div>

            <div class="summary-cards">
                <div class="card stat-card"><div class="card-num">{len(iface_dicts)}</div><div class="card-label">Interfaces</div></div>
                <div class="card stat-card"><div class="card-num">{len(net_dicts)}</div><div class="card-label">Networks Visible</div></div>
                <div class="card stat-card"><div class="card-num">{len(find_dicts)}</div><div class="card-label">Total Findings</div></div>
                <div class="card stat-card"><div class="card-num critical">{sev_dist.get('critical', 0)}</div><div class="card-label">Critical</div></div>
                <div class="card stat-card"><div class="card-num high">{sev_dist.get('high', 0)}</div><div class="card-label">High</div></div>
                <div class="card stat-card"><div class="card-num medium">{sev_dist.get('medium', 0)}</div><div class="card-label">Medium</div></div>
                <div class="card stat-card"><div class="card-num low">{sev_dist.get('low', 0)}</div><div class="card-label">Low</div></div>
                <div class="card stat-card"><div class="card-num info">{sev_dist.get('info', 0)}</div><div class="card-label">Info</div></div>
            </div>
        </div>

        <!-- 2. Local Wireless Interfaces -->
        <h2>1. Local Wireless Interfaces & Status</h2>
        <table>
            <thead>
                <tr>
                    <th>Interface</th>
                    <th>State</th>
                    <th>Physical MAC</th>
                    <th>Connected SSID</th>
                    <th>BSSID</th>
                    <th>Authentication</th>
                    <th>Signal</th>
                    <th>Hardware / Driver</th>
                </tr>
            </thead>
            <tbody>
                {iface_table_html}
            </tbody>
        </table>

        <!-- 3. Nearby Wireless Networks -->
        <h2>2. Nearby Visible Wireless Networks ({len(net_dicts)})</h2>
        <table>
            <thead>
                <tr>
                    <th>SSID</th>
                    <th>BSSID</th>
                    <th>Security Level</th>
                    <th>Auth / Cipher</th>
                    <th>Channel & Band</th>
                    <th>Radio Type</th>
                    <th>Signal Strength</th>
                </tr>
            </thead>
            <tbody>
                {net_table_html}
            </tbody>
        </table>

        <!-- 4. Security Findings -->
        <h2>3. Wireless Security Findings ({len(find_dicts)})</h2>
        {findings_content_html}

        <!-- 5. Evidence Appendix -->
        <h2>4. Technical Evidence Appendix</h2>
        <table>
            <thead>
                <tr>
                    <th>Evidence ID</th>
                    <th>Type</th>
                    <th>Source</th>
                    <th>Timestamp</th>
                    <th>Observation Snippet</th>
                </tr>
            </thead>
            <tbody>
                {evidence_table_html}
            </tbody>
        </table>

        <!-- 6. Methodology & Limitations -->
        <h2>5. Methodology & Safety Disclaimers</h2>
        <div class="card" style="font-size: 13px; color: var(--text-muted);">
            <ul style="margin: 0; padding-left: 20px;">
                <li>This assessment was performed strictly in passive / read-only mode using standard OS networking interfaces.</li>
                <li>Zero packet injection, monitor mode, frame manipulation, or deauthentication was utilized.</li>
                <li>No attempts were made to bypass authentication, crack cryptographic handshakes, or establish unauthorized connections.</li>
            </ul>
        </div>
    </div>
</body>
</html>
"""

        with open(filename, "w", encoding="utf-8") as f:
            f.write(html_content)

        return filename
