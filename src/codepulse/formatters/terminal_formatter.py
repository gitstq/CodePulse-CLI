#!/usr/bin/env python3
"""
Terminal formatter - outputs scan results in a beautiful terminal format.
"""

import os
from ..utils import CLIHelper
from ..models import Severity


class TerminalFormatter:
    """Formats scan results for terminal output."""

    @classmethod
    def format(cls, result, stream, verbose=False, no_color=False):
        """Format and write scan results to output stream."""
        w = stream.write

        # Header
        w(CLIHelper.bold('\n╔══════════════════════════════════════════════════════════════╗\n', no_color))
        w(CLIHelper.bold('║', no_color) + CLIHelper.center_text('  💓 CodePulse - Frontend Health Diagnosis  ', 60, no_color) + CLIHelper.bold('║\n', no_color))
        w(CLIHelper.bold('╚══════════════════════════════════════════════════════════════╝\n\n', no_color))

        # Project info
        w(CLIHelper.bold('📁 Project: ', no_color) + f'{result.project_name}\n')
        w(CLIHelper.bold('📂 Path:    ', no_color) + f'{result.project_path}\n')
        w(CLIHelper.bold('🔧 Framework: ', no_color) + f'{result.framework.value.upper()}\n')
        w(CLIHelper.bold('⏱  Duration: ', no_color) + f'{CLIHelper.format_duration(result.scan_duration)}\n\n')

        # Health Score
        score = result.health_score
        grade = result.grade
        score_str = CLIHelper.score_color(score, no_color)

        w(CLIHelper.bold('┌──────────────────────────────────────────────────────────────┐\n', no_color))
        w(CLIHelper.bold('│', no_color))
        w(CLIHelper.bold('  HEALTH SCORE: ', no_color))
        w(CLIHelper.bold(score_str, no_color))
        w(CLIHelper.bold(f' / 100  ', no_color))

        # Grade badge
        if score >= 80:
            grade_str = CLIHelper.green(f'[{grade}]', no_color)
        elif score >= 60:
            grade_str = CLIHelper.yellow(f'[{grade}]', no_color)
        else:
            grade_str = CLIHelper.red(f'[{grade}]', no_color)
        w(CLIHelper.bold(grade_str, no_color))
        w(CLIHelper.bold('                                        │\n', no_color))
        w(CLIHelper.bold('└──────────────────────────────────────────────────────────────┘\n\n', no_color))

        # Summary
        w(CLIHelper.bold('📊 Summary\n', no_color))
        w(f'  Files analyzed:  {result.total_files}\n')
        w(f'  Total lines:     {result.total_lines:,}\n')
        w(f'  Total size:      {CLIHelper.file_size_str(result.total_size_bytes)}\n')
        w(f'  Skipped files:   {result.skipped_files}\n\n')

        # Issue counts
        w(CLIHelper.bold('🔍 Issues Found\n', no_color))
        w(f'  {CLIHelper.red("● Errors:", no_color):<20} {result.total_errors}\n')
        w(f'  {CLIHelper.yellow("● Warnings:", no_color):<20} {result.total_warnings}\n')
        w(f'  {CLIHelper.cyan("● Info:", no_color):<20} {result.total_info}\n')
        w(f'  {CLIHelper.blue("● Suggestions:", no_color):<20} {result.total_suggestions}\n\n')

        # Category Scores
        w(CLIHelper.bold('📈 Category Scores\n', no_color))
        for cat in result.category_scores:
            pct = cat.percentage
            bar_width = 20
            filled = int(bar_width * pct / 100)
            bar = '█' * filled + '░' * (bar_width - filled)

            if pct >= 80:
                bar_colored = CLIHelper.green(bar, no_color)
            elif pct >= 60:
                bar_colored = CLIHelper.yellow(bar, no_color)
            else:
                bar_colored = CLIHelper.red(bar, no_color)

            w(f'  {cat.name:<18} {bar_colored} {pct:.0f}% ({cat.issues_count} issues)\n')
        w('\n')

        # Top Issues
        if result.total_issues:
            w(CLIHelper.bold('⚠️  Top Issues (showing up to 15)\n', no_color))

            # Sort by severity
            severity_order = {Severity.ERROR: 0, Severity.WARNING: 1, Severity.INFO: 2, Severity.SUGGESTION: 3}
            sorted_issues = sorted(result.total_issues, key=lambda x: severity_order.get(x.severity, 4))

            for idx, issue in enumerate(sorted_issues[:15], 1):
                sev_str = CLIHelper.severity_color(issue.severity.value, no_color)
                rel_path = os.path.relpath(issue.file_path, result.project_path)
                w(f'  {idx:>2}. {sev_str:<10} ')
                w(CLIHelper.dim(f'{rel_path}:{issue.line_number}', no_color))
                w(f'\n      {issue.message}\n')
                if issue.fix_suggestion:
                    w(CLIHelper.dim(f'      💡 {issue.fix_suggestion}', no_color) + '\n')
                w('\n')

            if len(sorted_issues) > 15:
                w(CLIHelper.dim(f'  ... and {len(sorted_issues) - 15} more issues', no_color) + '\n\n')

        # File details (verbose mode)
        if verbose and result.files_analyzed:
            w(CLIHelper.bold('\n📄 File Details\n', no_color))
            # Sort by issue count
            sorted_files = sorted(result.files_analyzed, key=lambda f: len(f.issues), reverse=True)

            for fa in sorted_files[:20]:
                issue_count = len(fa.issues)
                if issue_count == 0:
                    continue

                rel_path = os.path.relpath(fa.file_path, result.project_path)
                w(f'  {rel_path}\n')
                w(f'    Lines: {fa.lines} | Size: {CLIHelper.file_size_str(fa.size_bytes)} | '
                  f'Errors: {fa.error_count} Warnings: {fa.warning_count}\n')

            if len(sorted_files) > 20:
                w(CLIHelper.dim(f'\n  ... and {len(sorted_files) - 20} more files with issues', no_color) + '\n')

        # Footer
        w(CLIHelper.bold('\n💡 Quick Fix Tips\n', no_color))
        w(CLIHelper.dim('  • Run with --json for machine-readable output\n', no_color))
        w(CLIHelper.dim('  • Run with --html for a shareable HTML report\n', no_color))
        w(CLIHelper.dim('  • Run with --verbose for detailed file-level analysis\n', no_color))
        w(CLIHelper.dim('  • Run with --rules to see all available diagnostic rules\n', no_color))
        w('\n')
