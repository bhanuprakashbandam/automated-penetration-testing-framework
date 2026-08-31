import html
import os
from typing import List, Dict, Any, Union
from config import Config


class HTMLReport:
    """
    Generates aesthetic, structured HTML reports for network reconnaissance assessments.
    """

    def __init__(self):
        # Create reports folder if it doesn't exist
        os.makedirs(Config.REPORT_FOLDER, exist_ok=True)

    def generate(self, ip: str, results: List[Union[Dict[str, Any], Any]]) -> str:
        """
        Generates and saves an HTML report for scan results on the target IP.
        """
        safe_ip = str(ip).replace(".", "_").replace(":", "_").replace("/", "_")
        filename = f"{Config.REPORT_FOLDER}/scan_{safe_ip}.html"

        rows_html = []
        for result in results:
            if hasattr(result, "to_dict"):
                data = result.to_dict()
            else:
                data = result

            port = html.escape(str(data.get("port", "")))
            service = html.escape(str(data.get("service", "")))
            version = html.escape(str(data.get("version", "")))
            os_name = html.escape(str(data.get("operating_system", "")))
            banner = html.escape(str(data.get("banner", "")))

            rows_html.append(f"""
            <tr>
                <td><strong>{port}</strong></td>
                <td><span class="badge service">{service}</span></td>
                <td>{version}</td>
                <td>{os_name}</td>
                <td><code>{banner}</code></td>
            </tr>
            """)

        table_body = "\n".join(rows_html)
        if not table_body:
            table_body = "<tr><td colspan='5' style='text-align: center;'>No open ports detected</td></tr>"

        html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Penetration Testing Reconnaissance Report - {html.escape(str(ip))}</title>
    <style>
        :root {{
            --bg: #0f172a;
            --surface: #1e293b;
            --surface-border: #334155;
            --primary: #38bdf8;
            --text: #f8fafc;
            --text-muted: #94a3b8;
            --code-bg: #0b1120;
            --success: #4ade80;
        }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            margin: 0;
            padding: 30px;
            background-color: var(--bg);
            color: var(--text);
            line-height: 1.6;
        }}
        .container {{
            max-width: 1100px;
            margin: 0 auto;
        }}
        .header {{
            background: var(--surface);
            padding: 24px;
            border-radius: 12px;
            border: 1px solid var(--surface-border);
            margin-bottom: 24px;
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.3);
        }}
        h1 {{
            margin: 0 0 12px 0;
            font-size: 24px;
            color: var(--primary);
            display: flex;
            align-items: center;
            gap: 10px;
        }}
        .meta-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 16px;
            margin-top: 16px;
        }}
        .meta-item {{
            background: rgba(255, 255, 255, 0.03);
            padding: 12px 16px;
            border-radius: 8px;
            border: 1px solid rgba(255, 255, 255, 0.05);
        }}
        .meta-label {{
            font-size: 12px;
            color: var(--text-muted);
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }}
        .meta-value {{
            font-size: 16px;
            font-weight: 600;
            margin-top: 4px;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            background: var(--surface);
            border-radius: 12px;
            overflow: hidden;
            border: 1px solid var(--surface-border);
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.3);
        }}
        th {{
            background: #1e293b;
            color: var(--primary);
            padding: 14px 16px;
            text-align: left;
            font-size: 13px;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            border-bottom: 2px solid var(--surface-border);
        }}
        td {{
            border-bottom: 1px solid var(--surface-border);
            padding: 14px 16px;
            font-size: 14px;
            vertical-align: middle;
        }}
        tr:hover {{
            background: rgba(56, 189, 248, 0.04);
        }}
        .badge {{
            display: inline-block;
            padding: 4px 8px;
            border-radius: 6px;
            font-size: 12px;
            font-weight: 600;
        }}
        .badge.service {{
            background: rgba(56, 189, 248, 0.15);
            color: var(--primary);
            border: 1px solid rgba(56, 189, 248, 0.3);
        }}
        code {{
            font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
            background: var(--code-bg);
            padding: 4px 8px;
            border-radius: 4px;
            font-size: 12px;
            color: #cbd5e1;
            display: inline-block;
            max-width: 350px;
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>Automated Reconnaissance Report</h1>
            <div class="meta-grid">
                <div class="meta-item">
                    <div class="meta-label">Target IP / Host</div>
                    <div class="meta-value">{html.escape(str(ip))}</div>
                </div>
                <div class="meta-item">
                    <div class="meta-label">Open Ports Found</div>
                    <div class="meta-value" style="color: var(--success);">{len(results)}</div>
                </div>
                <div class="meta-item">
                    <div class="meta-label">Assessment Scope</div>
                    <div class="meta-value">Network Reconnaissance</div>
                </div>
            </div>
        </div>

        <table>
            <thead>
                <tr>
                    <th>Port</th>
                    <th>Service</th>
                    <th>Version</th>
                    <th>Operating System</th>
                    <th>Banner Evidence</th>
                </tr>
            </thead>
            <tbody>
                {table_body}
            </tbody>
        </table>
    </div>
</body>
</html>
"""

        with open(filename, "w", encoding="utf-8") as file:
            file.write(html_content)

        return filename