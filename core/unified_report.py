import json
import csv
import html
import os
from datetime import datetime
from typing import Dict, Any, Union
from config import Config


class UnifiedReportGenerator:
    """
    Generates comprehensive, professional Unified Network Security Assessment Reports
    in JSON, CSV, and responsive HTML formats.
    """

    def __init__(self, output_dir: str = None):
        self.output_dir = output_dir if output_dir is not None else Config.REPORT_FOLDER
        os.makedirs(self.output_dir, exist_ok=True)

    def _safe_filename(self, target: str, assessment_id: str, extension: str) -> str:
        safe_target = str(target).replace(".", "_").replace(":", "_").replace("/", "_")
        safe_id = str(assessment_id).replace("-", "_")
        return os.path.join(self.output_dir, f"unified_assessment_{safe_target}_{safe_id}.{extension}")

    def generate_json(self, assessment: Union[Dict[str, Any], Any]) -> str:
        """
        Generates comprehensive JSON assessment report.
        """
        data = assessment.to_dict() if hasattr(assessment, "to_dict") else assessment
        target = data.get("target", "127.0.0.1")
        asm_id = data.get("id", "ASM-UNKNOWN")
        filename = self._safe_filename(target, asm_id, "json")

        report_payload = {
            "metadata": {
                "report_title": "Unified Network Penetration Testing & Vulnerability Assessment Report",
                "assessment_id": asm_id,
                "target": target,
                "status": data.get("status", "COMPLETED"),
                "started_at": data.get("started_at"),
                "completed_at": data.get("completed_at"),
                "duration_seconds": data.get("duration_seconds", 0.0),
                "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "classification": "Confidential / Authorized Assessment"
            },
            "executive_summary": {
                "overall_risk_level": data.get("risk_summary", {}).get("overall_risk_level", "CLEAN / INFORMATIONAL"),
                "max_risk_score": data.get("risk_summary", {}).get("max_risk_score", 0.0),
                "average_risk_score": data.get("risk_summary", {}).get("average_risk_score", 0.0),
                "total_assets_discovered": len(data.get("assets", [])),
                "total_findings_identified": len(data.get("findings", [])),
                "total_evidence_records": len(data.get("evidence", [])),
                "severity_distribution": data.get("risk_summary", {}).get("severity_distribution", {})
            },
            "network_assets": data.get("assets", []),
            "vulnerability_findings": data.get("findings", []),
            "technical_evidence": data.get("evidence", []),
            "prioritized_recommendations": data.get("recommendations", []),
            "limitations": [
                "Assessment conducted exclusively against authorized targets and specified port ranges.",
                "Non-destructive testing methodology was strictly observed.",
                "Results reflect security posture at the precise time of assessment execution."
            ]
        }

        with open(filename, "w", encoding="utf-8") as f:
            json.dump(report_payload, f, indent=4)

        return filename

    def generate_csv(self, assessment: Union[Dict[str, Any], Any]) -> str:
        """
        Generates tabular CSV assessment report focusing on findings, assets, and evidence links.
        """
        data = assessment.to_dict() if hasattr(assessment, "to_dict") else assessment
        target = data.get("target", "127.0.0.1")
        asm_id = data.get("id", "ASM-UNKNOWN")
        filename = self._safe_filename(target, asm_id, "csv")

        findings = data.get("findings", [])

        with open(filename, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)

            # Header
            writer.writerow([
                "Assessment ID",
                "Target",
                "Finding ID",
                "Port",
                "Protocol",
                "Severity",
                "Risk Score",
                "Category",
                "Title",
                "CVE ID",
                "Description",
                "Linked Evidence",
                "Remediation Advice",
                "Timestamp"
            ])

            for item in findings:
                writer.writerow([
                    asm_id,
                    target,
                    item.get("id", ""),
                    item.get("port", ""),
                    item.get("protocol", "tcp"),
                    item.get("severity", "Info"),
                    item.get("risk_score", 0.0),
                    item.get("category", "General"),
                    item.get("title", ""),
                    item.get("cve_id", "") or "N/A",
                    item.get("description", ""),
                    item.get("evidence", ""),
                    item.get("remediation", ""),
                    item.get("timestamp", "")
                ])

        return filename

    def generate_html(self, assessment: Union[Dict[str, Any], Any]) -> str:
        """
        Generates modern, responsive executive HTML assessment report.
        """
        data = assessment.to_dict() if hasattr(assessment, "to_dict") else assessment
        target = html.escape(str(data.get("target", "127.0.0.1")))
        asm_id = html.escape(str(data.get("id", "ASM-UNKNOWN")))
        status = html.escape(str(data.get("status", "COMPLETED")))
        started_at = html.escape(str(data.get("started_at", "N/A")))
        completed_at = html.escape(str(data.get("completed_at", "N/A")))
        duration = data.get("duration_seconds", 0.0)

        risk_sum = data.get("risk_summary", {})
        overall_risk = html.escape(str(risk_sum.get("overall_risk_level", "CLEAN / INFORMATIONAL")))
        max_score = html.escape(str(risk_sum.get("max_risk_score", 0.0)))
        sev_dist = risk_sum.get("severity_distribution", {})

        assets = data.get("assets", [])
        findings = data.get("findings", [])
        evidence = data.get("evidence", [])
        recs = data.get("recommendations", [])

        # Assets Rows HTML
        assets_rows = []
        for a in assets:
            port = html.escape(str(a.get("port", "")))
            proto = html.escape(str(a.get("protocol", "tcp")).upper())
            srv = html.escape(str(a.get("service", "unknown")))
            prod = html.escape(str(a.get("product", "unknown")))
            ver = html.escape(str(a.get("version", "unknown")))
            os_name = html.escape(str(a.get("operating_system", "unknown")))
            banner = html.escape(str(a.get("banner", "")[:80]))

            assets_rows.append(f"""
            <tr>
                <td><strong>{port}/{proto}</strong></td>
                <td><span class="badge badge-info">{srv}</span></td>
                <td>{prod} {ver}</td>
                <td>{os_name}</td>
                <td><code>{banner if banner else 'N/A'}</code></td>
            </tr>
            """)
        assets_table_html = "\n".join(assets_rows) if assets_rows else "<tr><td colspan='5' style='text-align:center;'>No open ports/assets discovered.</td></tr>"

        # Findings HTML
        findings_html_list = []
        for f in findings:
            f_id = html.escape(str(f.get("id", "")))
            port = html.escape(str(f.get("port", "")))
            sev = html.escape(str(f.get("severity", "Info")))
            score = html.escape(str(f.get("risk_score", 0.0)))
            title = html.escape(str(f.get("title", "")))
            cat = html.escape(str(f.get("category", "General")))
            cve = html.escape(str(f.get("cve_id") or "N/A"))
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
                    <span class="finding-meta">Port {port} | {cve} | {cat}</span>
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
        findings_content_html = "\n".join(findings_html_list) if findings_html_list else "<div class='card' style='padding:20px; text-align:center;'><p style='color:var(--text-muted);'>No known vulnerabilities or security misconfigurations identified.</p></div>"

        # Recommendations HTML
        recs_rows = []
        for r in recs:
            prio = html.escape(str(r.get("priority", "P3")))
            ftitle = html.escape(str(r.get("finding_title", "")))
            rport = html.escape(str(r.get("affected_port", 0)))
            rsev = html.escape(str(r.get("severity", "")))
            rem = html.escape(str(r.get("remediation", "")))
            prio_class = "p1" if "P1" in prio else ("p2" if "P2" in prio else "p3")

            recs_rows.append(f"""
            <div class="rec-card rec-{prio_class}">
                <div class="rec-header">
                    <span class="badge badge-{prio_class}">{prio}</span>
                    <strong>{ftitle} (Port {rport})</strong>
                </div>
                <div class="rec-body">
                    {rem}
                </div>
            </div>
            """)
        recs_html = "\n".join(recs_rows) if recs_rows else "<p style='color:var(--text-muted);'>No outstanding remediation actions required.</p>"

        # Evidence Appendix HTML
        evidence_rows = []
        for e in evidence:
            eid = html.escape(str(e.get("id", "")))
            etype = html.escape(str(e.get("evidence_type", "")))
            esrc = html.escape(str(e.get("source", "")))
            etime = html.escape(str(e.get("timestamp", "")))
            edata = html.escape(str(e.get("data", "")[:120]))

            evidence_rows.append(f"""
            <tr>
                <td><code>{eid}</code></td>
                <td><span class="badge badge-info">{etype}</span></td>
                <td>{esrc}</td>
                <td>{etime}</td>
                <td><code>{edata}</code></td>
            </tr>
            """)
        evidence_table_html = "\n".join(evidence_rows) if evidence_rows else "<tr><td colspan='5' style='text-align:center;'>No raw evidence logged.</td></tr>"

        filename = self._safe_filename(data.get("target", "127.0.0.1"), data.get("id", "ASM-UNKNOWN"), "html")

        html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Unified Security Assessment Report - {target}</title>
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
            max-width: 1180px;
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
        .meta-item {{
            font-size: 13px;
        }}
        .meta-label {{
            color: var(--text-muted);
            font-size: 11px;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }}
        .meta-val {{
            font-weight: 600;
            margin-top: 2px;
        }}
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
        .card-num {{
            font-size: 26px;
            font-weight: 700;
        }}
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
        tr:last-child td {{
            border-bottom: none;
        }}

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
        .finding-title {{
            font-size: 15px;
            font-weight: 600;
        }}
        .finding-meta {{
            font-size: 12px;
            color: var(--text-muted);
            font-family: ui-monospace, SFMono-Regular, monospace;
        }}
        .finding-body {{
            padding: 16px 18px;
            font-size: 14px;
        }}
        .finding-body p {{
            margin: 6px 0;
        }}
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

        .rec-card {{
            background: var(--surface);
            border: 1px solid var(--surface-border);
            border-radius: 8px;
            padding: 14px;
            margin-bottom: 10px;
        }}
        .rec-p1 {{ border-left: 4px solid var(--critical); }}
        .rec-p2 {{ border-left: 4px solid var(--high); }}
        .rec-p3 {{ border-left: 4px solid var(--low); }}
        .rec-header {{
            display: flex;
            align-items: center;
            gap: 10px;
            margin-bottom: 6px;
        }}
        .rec-body {{
            font-size: 13px;
            color: #cbd5e1;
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
        .badge-critical, .badge-p1 {{ background: rgba(239, 68, 68, 0.2); color: var(--critical); border: 1px solid var(--critical); }}
        .badge-high, .badge-p2 {{ background: rgba(249, 115, 22, 0.2); color: var(--high); border: 1px solid var(--high); }}
        .badge-medium {{ background: rgba(234, 179, 8, 0.2); color: var(--medium); border: 1px solid var(--medium); }}
        .badge-low, .badge-p3 {{ background: rgba(59, 130, 246, 0.2); color: var(--low); border: 1px solid var(--low); }}
        .badge-info {{ background: rgba(100, 116, 139, 0.2); color: var(--info); border: 1px solid var(--info); }}
        .badge-score {{ background: rgba(255, 255, 255, 0.08); color: var(--text); border: 1px solid var(--surface-border); }}
        code {{
            font-family: ui-monospace, SFMono-Regular, monospace;
            font-size: 12px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <!-- 1. Executive Summary & Assessment Metadata -->
        <div class="header">
            <h1>Unified Network Penetration Testing Report</h1>
            <p style="margin: 0; color: var(--text-muted);">Comprehensive Reconnaissance, Vulnerability Assessment & Technical Evidence</p>

            <div class="meta-grid">
                <div class="meta-item"><div class="meta-label">Assessment ID</div><div class="meta-val">{asm_id}</div></div>
                <div class="meta-item"><div class="meta-label">Target Scope</div><div class="meta-val">{target}</div></div>
                <div class="meta-item"><div class="meta-label">Execution Status</div><div class="meta-val">{status}</div></div>
                <div class="meta-item"><div class="meta-label">Overall Risk Level</div><div class="meta-val" style="color:var(--primary);">{overall_risk}</div></div>
                <div class="meta-item"><div class="meta-label">Max Risk Score</div><div class="meta-val">{max_score} / 10.0</div></div>
                <div class="meta-item"><div class="meta-label">Duration</div><div class="meta-val">{duration}s</div></div>
                <div class="meta-item"><div class="meta-label">Started</div><div class="meta-val">{started_at}</div></div>
                <div class="meta-item"><div class="meta-label">Completed</div><div class="meta-val">{completed_at}</div></div>
            </div>

            <div class="summary-cards">
                <div class="card stat-card"><div class="card-num">{len(assets)}</div><div class="card-label">Assets Discovered</div></div>
                <div class="card stat-card"><div class="card-num">{len(findings)}</div><div class="card-label">Total Findings</div></div>
                <div class="card stat-card"><div class="card-num critical">{sev_dist.get('critical', 0)}</div><div class="card-label">Critical</div></div>
                <div class="card stat-card"><div class="card-num high">{sev_dist.get('high', 0)}</div><div class="card-label">High</div></div>
                <div class="card stat-card"><div class="card-num medium">{sev_dist.get('medium', 0)}</div><div class="card-label">Medium</div></div>
                <div class="card stat-card"><div class="card-num low">{sev_dist.get('low', 0)}</div><div class="card-label">Low</div></div>
                <div class="card stat-card"><div class="card-num info">{sev_dist.get('info', 0)}</div><div class="card-label">Info</div></div>
            </div>
        </div>

        <!-- 2. Discovered Network Assets -->
        <h2>1. Discovered Network Assets</h2>
        <table>
            <thead>
                <tr>
                    <th>Port / Proto</th>
                    <th>Service</th>
                    <th>Product & Version</th>
                    <th>Operating System</th>
                    <th>Observed Banner</th>
                </tr>
            </thead>
            <tbody>
                {assets_table_html}
            </tbody>
        </table>

        <!-- 3. Detailed Security Findings -->
        <h2>2. Vulnerability & Security Findings</h2>
        {findings_content_html}

        <!-- 4. Prioritized Actionable Recommendations -->
        <h2>3. Prioritized Remediation Recommendations</h2>
        {recs_html}

        <!-- 5. Technical Evidence Appendix -->
        <h2>4. Technical Evidence Appendix</h2>
        <table>
            <thead>
                <tr>
                    <th>Evidence ID</th>
                    <th>Type</th>
                    <th>Source Probe</th>
                    <th>Timestamp</th>
                    <th>Raw Observable Snippet</th>
                </tr>
            </thead>
            <tbody>
                {evidence_table_html}
            </tbody>
        </table>

        <!-- 6. Scope & Methodology Limitations -->
        <h2>5. Scope & Methodology Limitations</h2>
        <div class="card" style="font-size: 13px; color: var(--text-muted);">
            <ul style="margin: 0; padding-left: 20px;">
                <li>This assessment was conducted exclusively within authorized target parameters and specified TCP port scopes.</li>
                <li>Methodology adhered strictly to non-destructive testing, passive banner analysis, and defensive configuration evaluation.</li>
                <li>No exploitation payloads, brute-force credential stuffing, or intrusive denial-of-service tests were executed.</li>
                <li>Findings represent the security posture observed during the active assessment timeframe.</li>
            </ul>
        </div>
    </div>
</body>
</html>
"""

        with open(filename, "w", encoding="utf-8") as f:
            f.write(html_content)

        return filename
