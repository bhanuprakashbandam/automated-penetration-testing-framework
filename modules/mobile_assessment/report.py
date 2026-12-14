import json
import csv
import html
import os
from datetime import datetime
from typing import List, Dict, Any, Union
from config import Config


class MobileReport:
    """
    Generates comprehensive, professional Mobile Security Assessment Reports
    in JSON, CSV, and responsive HTML formats.
    """

    def __init__(self, output_dir: str = None):
        self.output_dir = output_dir if output_dir is not None else Config.REPORT_FOLDER
        os.makedirs(self.output_dir, exist_ok=True)

    def _safe_timestamp(self) -> str:
        return datetime.now().strftime("%Y%m%d_%H%M%S")

    def generate_json(
        self,
        target: str,
        devices: List[Union[Dict[str, Any], Any]],
        apps: List[Union[Dict[str, Any], Any]],
        findings: List[Union[Dict[str, Any], Any]],
        evidence: List[Union[Dict[str, Any], Any]],
        summary: Dict[str, Any]
    ) -> str:
        """
        Generates and saves a JSON Mobile assessment report.
        """
        ts = self._safe_timestamp()
        filename = os.path.join(self.output_dir, f"mobile_assessment_{ts}.json")

        dev_dicts = [d.to_dict() if hasattr(d, "to_dict") else d for d in devices]
        app_dicts = [a.to_dict() if hasattr(a, "to_dict") else a for a in apps]
        find_dicts = [f.to_dict() if hasattr(f, "to_dict") else f for f in findings]
        evid_dicts = [e.to_dict() if hasattr(e, "to_dict") else e for e in evidence]

        report_payload = {
            "metadata": {
                "report_title": "Android Mobile Security Assessment Report",
                "target_scope": target,
                "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "assessment_type": "Defensive Android Platform & Application Audit",
                "classification": "Confidential / Authorized Assessment"
            },
            "summary": summary,
            "connected_devices": dev_dicts,
            "installed_applications": app_dicts,
            "security_findings": find_dicts,
            "technical_evidence": evid_dicts,
            "methodology_limitations": [
                "Assessment conducted exclusively via non-destructive, read-only ADB system properties and package metadata.",
                "Zero user data (SMS, contacts, photos, files, or messages) was accessed or collected.",
                "No device modifications, privilege escalation, or destructive testing was performed."
            ]
        }

        with open(filename, "w", encoding="utf-8") as f:
            json.dump(report_payload, f, indent=4)

        return filename

    def generate_csv(
        self,
        target: str,
        devices: List[Union[Dict[str, Any], Any]],
        apps: List[Union[Dict[str, Any], Any]],
        findings: List[Union[Dict[str, Any], Any]]
    ) -> str:
        """
        Generates and saves a tabular CSV Mobile assessment report.
        """
        ts = self._safe_timestamp()
        filename = os.path.join(self.output_dir, f"mobile_assessment_{ts}.csv")

        dev_dicts = [d.to_dict() if hasattr(d, "to_dict") else d for d in devices]
        app_dicts = [a.to_dict() if hasattr(a, "to_dict") else a for a in apps]
        find_dicts = [f.to_dict() if hasattr(f, "to_dict") else f for f in findings]

        with open(filename, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)

            # Section 1: Findings Table
            writer.writerow(["=== SECURITY FINDINGS ==="])
            writer.writerow(["Finding ID", "Severity", "Risk Score", "Title", "Category", "Target Device/Package", "Description", "Evidence", "Remediation"])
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
            # Section 2: Devices Table
            writer.writerow(["=== CONNECTED ANDROID DEVICES ==="])
            writer.writerow(["Device ID", "Manufacturer", "Model", "Android Version", "SDK", "Security Patch", "Encryption", "Verified Boot", "SELinux", "State"])
            for d in dev_dicts:
                sec = d.get("security", {})
                writer.writerow([
                    d.get("device_id", ""),
                    d.get("manufacturer", ""),
                    d.get("model", ""),
                    d.get("android_version", ""),
                    d.get("sdk_version", ""),
                    sec.get("security_patch_level", ""),
                    sec.get("storage_encryption", ""),
                    sec.get("verified_boot_state", ""),
                    sec.get("selinux_mode", ""),
                    d.get("state", "")
                ])

            writer.writerow([])
            # Section 3: Applications Sample Table
            writer.writerow(["=== INSTALLED APPLICATIONS (SAMPLE) ==="])
            writer.writerow(["Package Name", "Version", "Target SDK", "System App", "Dangerous Permissions Count", "Dangerous Permissions"])
            for a in app_dicts[:50]:
                writer.writerow([
                    a.get("package_name", ""),
                    a.get("version_name", ""),
                    a.get("target_sdk", ""),
                    "Yes" if a.get("is_system_app") else "No",
                    len(a.get("dangerous_permissions", [])),
                    ", ".join(a.get("dangerous_permissions", []))
                ])

        return filename

    def generate_html(
        self,
        target: str,
        devices: List[Union[Dict[str, Any], Any]],
        apps: List[Union[Dict[str, Any], Any]],
        findings: List[Union[Dict[str, Any], Any]],
        evidence: List[Union[Dict[str, Any], Any]],
        summary: Dict[str, Any]
    ) -> str:
        """
        Generates modern, responsive executive HTML Mobile security report.
        """
        ts = self._safe_timestamp()
        filename = os.path.join(self.output_dir, f"mobile_assessment_{ts}.html")

        dev_dicts = [d.to_dict() if hasattr(d, "to_dict") else d for d in devices]
        app_dicts = [a.to_dict() if hasattr(a, "to_dict") else a for a in apps]
        find_dicts = [f.to_dict() if hasattr(f, "to_dict") else f for f in findings]
        evid_dicts = [e.to_dict() if hasattr(e, "to_dict") else e for e in evidence]

        gen_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        overall_risk = html.escape(str(summary.get("overall_risk_level", "CLEAN / INFORMATIONAL")))
        max_score = html.escape(str(summary.get("max_risk_score", 0.0)))
        sev_dist = summary.get("severity_distribution", {})

        # Devices Table Rows
        dev_rows = []
        for dev in dev_dicts:
            did = html.escape(str(dev.get("device_id", "Unknown")))
            mfg = html.escape(str(dev.get("manufacturer", "Unknown")))
            model = html.escape(str(dev.get("model", "Unknown")))
            os_ver = html.escape(str(dev.get("android_version", "Unknown")))
            sdk = html.escape(str(dev.get("sdk_version") or "N/A"))
            state = html.escape(str(dev.get("state", "disconnected")))
            sec = dev.get("security", {})
            patch = html.escape(str(sec.get("security_patch_level", "Unknown")))
            enc = html.escape(str(sec.get("storage_encryption", "Unknown")))
            vboot = html.escape(str(sec.get("verified_boot_state", "Unknown")))
            selinux = html.escape(str(sec.get("selinux_mode", "Unknown")))

            state_badge = '<span class="badge badge-success">Authorized</span>' if state == "device" else f'<span class="badge badge-high">{state}</span>'

            dev_rows.append(f"""
            <tr>
                <td><code>{did}</code></td>
                <td>{state_badge}</td>
                <td><strong>{mfg} {model}</strong></td>
                <td>Android {os_ver} (SDK {sdk})</td>
                <td><code>{patch}</code></td>
                <td>{enc}</td>
                <td><code>{vboot}</code></td>
                <td>{selinux}</td>
            </tr>
            """)
        dev_table_html = "\n".join(dev_rows) if dev_rows else "<tr><td colspan='8' style='text-align:center;'>No Android devices detected via ADB.</td></tr>"

        # Applications Table Rows (Sample up to 30)
        app_rows = []
        user_apps = [a for a in app_dicts if not a.get("is_system_app")]
        display_apps = user_apps if user_apps else app_dicts
        for a in display_apps[:30]:
            pkg = html.escape(str(a.get("package_name", "")))
            ver = html.escape(str(a.get("version_name", "Unknown")))
            tsdk = html.escape(str(a.get("target_sdk") or "N/A"))
            is_sys = a.get("is_system_app", False)
            dang = a.get("dangerous_permissions", [])

            app_type_badge = '<span class="badge badge-info">System</span>' if is_sys else '<span class="badge badge-score">3rd-Party</span>'
            dang_count_badge = f'<span class="badge badge-high">{len(dang)}</span>' if len(dang) >= 5 else (f'<span class="badge badge-medium">{len(dang)}</span>' if dang else '<span class="badge badge-low">0</span>')

            dang_snippet = html.escape(", ".join(dang[:4])) + ("..." if len(dang) > 4 else "")

            app_rows.append(f"""
            <tr>
                <td><strong>{pkg}</strong></td>
                <td>{ver}</td>
                <td>SDK {tsdk}</td>
                <td>{app_type_badge}</td>
                <td>{dang_count_badge}</td>
                <td><small>{dang_snippet if dang_snippet else 'None'}</small></td>
            </tr>
            """)
        app_table_html = "\n".join(app_rows) if app_rows else "<tr><td colspan='6' style='text-align:center;'>No package inventory data available.</td></tr>"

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
        findings_content_html = "\n".join(findings_html_list) if findings_html_list else "<div class='card' style='padding:20px; text-align:center;'><p style='color:var(--text-muted);'>No mobile security vulnerabilities or configuration weaknesses identified.</p></div>"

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
    <title>Android Mobile Security Assessment Report</title>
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
            <h1>Android Mobile Security Assessment Report</h1>
            <p style="margin: 0; color: var(--text-muted);">Defensive Android Platform, Firmware Hardening & Application Security Audit</p>

            <div class="meta-grid">
                <div class="meta-item"><div class="meta-label">Scope</div><div class="meta-val">{html.escape(target)}</div></div>
                <div class="meta-item"><div class="meta-label">Generated On</div><div class="meta-val">{gen_time}</div></div>
                <div class="meta-item"><div class="meta-label">Overall Risk Level</div><div class="meta-val" style="color:var(--primary);">{overall_risk}</div></div>
                <div class="meta-item"><div class="meta-label">Max Risk Score</div><div class="meta-val">{max_score} / 10.0</div></div>
            </div>

            <div class="summary-cards">
                <div class="card stat-card"><div class="card-num">{len(dev_dicts)}</div><div class="card-label">Devices</div></div>
                <div class="card stat-card"><div class="card-num">{len(app_dicts)}</div><div class="card-label">Packages Audited</div></div>
                <div class="card stat-card"><div class="card-num">{len(find_dicts)}</div><div class="card-label">Total Findings</div></div>
                <div class="card stat-card"><div class="card-num critical">{sev_dist.get('critical', 0)}</div><div class="card-label">Critical</div></div>
                <div class="card stat-card"><div class="card-num high">{sev_dist.get('high', 0)}</div><div class="card-label">High</div></div>
                <div class="card stat-card"><div class="card-num medium">{sev_dist.get('medium', 0)}</div><div class="card-label">Medium</div></div>
                <div class="card stat-card"><div class="card-num low">{sev_dist.get('low', 0)}</div><div class="card-label">Low</div></div>
                <div class="card stat-card"><div class="card-num info">{sev_dist.get('info', 0)}</div><div class="card-label">Info</div></div>
            </div>
        </div>

        <!-- 2. Attached Android Devices -->
        <h2>1. Attached Android Device Profile</h2>
        <table>
            <thead>
                <tr>
                    <th>Serial / ID</th>
                    <th>State</th>
                    <th>Device Hardware</th>
                    <th>OS Version</th>
                    <th>Security Patch</th>
                    <th>Storage Encryption</th>
                    <th>Verified Boot</th>
                    <th>SELinux</th>
                </tr>
            </thead>
            <tbody>
                {dev_table_html}
            </tbody>
        </table>

        <!-- 3. Installed Packages & Permission Audit -->
        <h2>2. Installed Application Audit ({len(app_dicts)} packages)</h2>
        <table>
            <thead>
                <tr>
                    <th>Package Name</th>
                    <th>Version</th>
                    <th>Target API</th>
                    <th>Type</th>
                    <th>Dangerous Perms</th>
                    <th>Key Permissions Sample</th>
                </tr>
            </thead>
            <tbody>
                {app_table_html}
            </tbody>
        </table>

        <!-- 4. Security Findings -->
        <h2>3. Mobile Security Findings ({len(find_dicts)})</h2>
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
        <h2>5. Safety Disclaimers & Methodology Limitations</h2>
        <div class="card" style="font-size: 13px; color: var(--text-muted);">
            <ul style="margin: 0; padding-left: 20px;">
                <li>This assessment was conducted strictly in read-only / defensive posture via legitimate ADB interfaces.</li>
                <li>Zero exploits, rootkits, lock-screen bypasses, or destructive modifications were attempted.</li>
                <li>No private user data (SMS, contacts, photos, call records, messages, or files) was accessed or exported.</li>
            </ul>
        </div>
    </div>
</body>
</html>
"""

        with open(filename, "w", encoding="utf-8") as f:
            f.write(html_content)

        return filename
