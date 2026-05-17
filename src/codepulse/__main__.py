#!/usr/bin/env python3
"""
CodePulse - Lightweight Frontend Code Health Diagnosis Engine
轻量级前端代码健康诊断引擎

Usage:
    codepulse [path]              Scan current/target directory
    codepulse --json [path]       Output results in JSON format
    codepulse --html [path]       Output results in HTML format
    codepulse --score [path]      Only output health score
    codepulse --rules             List all diagnostic rules
    codepulse --version           Show version info
    codepulse --help              Show help message

Options:
    path        Target directory to scan (default: current directory)
    --json, -j  Output results in JSON format
    --html, -H  Output results in HTML format
    --score, -s Only output the health score (0-100)
    --rules, -r List all available diagnostic rules
    --verbose, -v Show verbose output with file details
    --no-color   Disable colored output
    --ignore PATTERN  Comma-separated glob patterns to ignore
    --framework F     Force framework detection (react/vue/svelte/html/auto)
    --version, -V     Show version info
    --help, -h        Show help message
"""

import sys
import os

# Add src to path for development
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))

from codepulse.engine import CodePulseEngine
from codepulse.config import Config
from codepulse.utils import CLIHelper


def main():
    """Main entry point for CodePulse CLI."""
    args = sys.argv[1:]
    config = Config.from_args(args)

    if config.show_help:
        print(__doc__)
        sys.exit(0)

    if config.show_version:
        from codepulse import __version__
        print(f"CodePulse v{__version__}")
        sys.exit(0)

    if config.show_rules:
        from codepulse.rules.registry import RuleRegistry
        RuleRegistry.print_rules(config.no_color)
        sys.exit(0)

    engine = CodePulseEngine(config)
    result = engine.run()

    if config.json_output:
        from codepulse.formatters.json_formatter import JsonFormatter
        JsonFormatter.format(result, sys.stdout)
    elif config.html_output:
        from codepulse.formatters.html_formatter import HtmlFormatter
        HtmlFormatter.format(result, sys.stdout)
    elif config.score_only:
        print(result.health_score)
    else:
        from codepulse.formatters.terminal_formatter import TerminalFormatter
        TerminalFormatter.format(result, sys.stdout, verbose=config.verbose, no_color=config.no_color)

    # Exit with non-zero if health score is below threshold
    sys.exit(0 if result.health_score >= 60 else 1)


if __name__ == '__main__':
    main()
