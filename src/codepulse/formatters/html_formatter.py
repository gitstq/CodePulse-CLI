#!/usr/bin/env python3
"""
HTML formatter - outputs scan results as a standalone HTML report.
"""

import os
from datetime import datetime


class HtmlFormatter:
    """Formats scan results as a standalone HTML report."""

    @classmethod
    def format(cls, result, stream):
        """Format and write scan results as HTML."""
        html = cls._generate_html(result)
        stream.write(html)

    @classmethod
    def _generate_html(cls, result):
        """Generate complete HTML report."""
        data = result.to_dict()

        # Determine score color
        score = data['health_score']
        if score >= 80:
            score_color = '#22c55e'
            score_bg = '#f0fdf4'
        elif score >= 60:
            score_color = '#eab308'
            score_bg = '#fefce8'
        else:
            score_color = '#ef4444'
            score_bg = '#fef2f2'

        # Severity colors
        sev_colors = {
            'error': '#ef4444',
            'warning': '#f59e0b',
            'info': '#3b82f6',
            'suggestion': '#8b5cf6',
        }

        # Build issues table rows
        issues_rows = ''
        severity_order = {'error': 0, 'warning': 1, 'info': 2, 'suggestion': 3}
        sorted_issues = sorted(data['files'], key=lambda f: f['error_count'] + f['warning_count'], reverse=True)

        all_issues = []
        for fa in data['files']:
            for issue in fa['issues']:
                issue['relative_path'] = fa['file_path']
                all_issues.append(issue)

        all_issues.sort(key=lambda x: severity_order.get(x['severity'], 4))

        for issue in all_issues[:50]:
            sev = issue['severity']
            color = sev_colors.get(sev, '#6b7280')
            issues_rows += f'''
            <tr>
                <td><span style="background:{color};color:white;padding:2px 8px;border-radius:4px;font-size:12px;font-weight:bold;">{sev.upper()}</span></td>
                <td style="font-family:monospace;font-size:13px;">{issue.get('relative_path', '')}:{issue.get('line', '')}</td>
                <td style="font-size:13px;">{issue['message']}</td>
                <td style="font-size:12px;color:#6b7280;">{issue.get('rule_id', '')}</td>
            </tr>'''

        # Build category bars
        category_bars = ''
        for cat in data['categories']:
            pct = cat['percentage']
            if pct >= 80:
                bar_color = '#22c55e'
            elif pct >= 60:
                bar_color = '#eab308'
            else:
                bar_color = '#ef4444'

            category_bars += f'''
            <div style="margin-bottom:12px;">
                <div style="display:flex;justify-content:space-between;margin-bottom:4px;">
                    <span style="font-weight:500;">{cat['name']}</span>
                    <span style="color:#6b7280;">{pct:.0f}% ({cat['issues_count']} issues)</span>
                </div>
                <div style="background:#e5e7eb;border-radius:6px;height:8px;overflow:hidden;">
                    <div style="background:{bar_color};height:100%;width:{pct}%;border-radius:6px;transition:width 0.3s;"></div>
                </div>
            </div>'''

        # Build file list
        file_rows = ''
        for fa in sorted_issues[:30]:
            total = fa['error_count'] + fa['warning_count']
            if total == 0:
                continue
            file_rows += f'''
            <tr>
                <td style="font-family:monospace;font-size:13px;">{fa['file_path']}</td>
                <td>{fa['lines']}</td>
                <td>{fa['error_count']}</td>
                <td>{fa['warning_count']}</td>
                <td>{fa['info_count']}</td>
                <td>{fa['suggestion_count']}</td>
            </tr>'''

        html = f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>CodePulse Report - {data['project']['name']}</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: #f9fafb; color: #111827; line-height: 1.6; }}
        .container {{ max-width: 1000px; margin: 0 auto; padding: 24px; }}
        .header {{ text-align: center; padding: 32px; background: white; border-radius: 12px; margin-bottom: 24px; box-shadow: 0 1px 3px rgba(0,0,0,0.1); }}
        .header h1 {{ font-size: 28px; margin-bottom: 8px; }}
        .header .subtitle {{ color: #6b7280; font-size: 14px; }}
        .score-card {{ text-align: center; padding: 32px; background: {score_bg}; border-radius: 12px; margin-bottom: 24px; border: 2px solid {score_color}; }}
        .score-number {{ font-size: 72px; font-weight: 800; color: {score_color}; }}
        .score-grade {{ font-size: 24px; font-weight: 600; color: {score_color}; margin-top: 8px; }}
        .card {{ background: white; border-radius: 12px; padding: 24px; margin-bottom: 24px; box-shadow: 0 1px 3px rgba(0,0,0,0.1); }}
        .card h2 {{ font-size: 18px; margin-bottom: 16px; padding-bottom: 8px; border-bottom: 2px solid #e5e7eb; }}
        .stats {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 16px; }}
        .stat {{ text-align: center; padding: 16px; background: #f9fafb; border-radius: 8px; }}
        .stat .value {{ font-size: 24px; font-weight: 700; }}
        .stat .label {{ font-size: 12px; color: #6b7280; margin-top: 4px; }}
        table {{ width: 100%; border-collapse: collapse; }}
        th, td {{ padding: 10px 12px; text-align: left; border-bottom: 1px solid #e5e7eb; }}
        th {{ font-size: 12px; font-weight: 600; color: #6b7280; text-transform: uppercase; letter-spacing: 0.05em; }}
        tr:hover {{ background: #f9fafb; }}
        .footer {{ text-align: center; padding: 24px; color: #9ca3af; font-size: 12px; }}
        .badge {{ display: inline-block; padding: 2px 8px; border-radius: 4px; font-size: 12px; font-weight: bold; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>💓 CodePulse Report</h1>
            <p class="subtitle">{data['project']['name']} &middot; {data['project']['framework'].upper()} &middot; Generated {data['scan_timestamp']}</p>
        </div>

        <div class="score-card">
            <div class="score-number">{score}</div>
            <div class="score-grade">Grade: {data['grade']}</div>
            <p style="margin-top:8px;color:#6b7280;">Health Score out of 100</p>
        </div>

        <div class="card">
            <h2>📊 Summary</h2>
            <div class="stats">
                <div class="stat"><div class="value">{data['summary']['total_files']}</div><div class="label">Files Analyzed</div></div>
                <div class="stat"><div class="value">{data['summary']['total_lines']:,}</div><div class="label">Total Lines</div></div>
                <div class="stat"><div class="value" style="color:#ef4444;">{data['summary']['errors']}</div><div class="label">Errors</div></div>
                <div class="stat"><div class="value" style="color:#f59e0b;">{data['summary']['warnings']}</div><div class="label">Warnings</div></div>
                <div class="stat"><div class="value" style="color:#3b82f6;">{data['summary']['info']}</div><div class="label">Info</div></div>
                <div class="stat"><div class="value" style="color:#8b5cf6;">{data['summary']['suggestions']}</div><div class="label">Suggestions</div></div>
            </div>
        </div>

        <div class="card">
            <h2>📈 Category Scores</h2>
            {category_bars}
        </div>

        <div class="card">
            <h2>⚠️ Issues (Top 50)</h2>
            <div style="overflow-x:auto;">
            <table>
                <thead><tr><th>Severity</th><th>Location</th><th>Message</th><th>Rule</th></tr></thead>
                <tbody>{issues_rows}</tbody>
            </table>
            </div>
        </div>

        <div class="card">
            <h2>📄 Files with Issues</h2>
            <div style="overflow-x:auto;">
            <table>
                <thead><tr><th>File</th><th>Lines</th><th>Errors</th><th>Warnings</th><th>Info</th><th>Suggestions</th></tr></thead>
                <tbody>{file_rows}</tbody>
            </table>
            </div>
        </div>

        <div class="footer">
            <p>Generated by CodePulse v1.0.0 &middot; Scan duration: {data['scan_duration']}s</p>
        </div>
    </div>
</body>
</html>'''
        return html
