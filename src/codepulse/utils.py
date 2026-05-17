#!/usr/bin/env python3
"""
Utility functions for CodePulse.
"""

import os
import sys
import time
import platform


class CLIHelper:
    """Helper class for CLI operations."""

    # ANSI color codes
    COLORS = {
        'reset': '\033[0m',
        'bold': '\033[1m',
        'dim': '\033[2m',
        'red': '\033[91m',
        'green': '\033[92m',
        'yellow': '\033[93m',
        'blue': '\033[94m',
        'magenta': '\033[95m',
        'cyan': '\033[96m',
        'white': '\033[97m',
        'bg_red': '\033[41m',
        'bg_green': '\033[42m',
        'bg_yellow': '\033[43m',
    }

    @staticmethod
    def color(text, color_name, no_color=False):
        """Apply color to text."""
        if no_color:
            return text
        color_code = CLIHelper.COLORS.get(color_name, '')
        reset = CLIHelper.COLORS['reset']
        return f"{color_code}{text}{reset}"

    @staticmethod
    def bold(text, no_color=False):
        """Return bold text."""
        return CLIHelper.color(text, 'bold', no_color)

    @staticmethod
    def red(text, no_color=False):
        """Return red text."""
        return CLIHelper.color(text, 'red', no_color)

    @staticmethod
    def green(text, no_color=False):
        """Return green text."""
        return CLIHelper.color(text, 'green', no_color)

    @staticmethod
    def yellow(text, no_color=False):
        """Return yellow text."""
        return CLIHelper.color(text, 'yellow', no_color)

    @staticmethod
    def blue(text, no_color=False):
        """Return blue text."""
        return CLIHelper.color(text, 'blue', no_color)

    @staticmethod
    def cyan(text, no_color=False):
        """Return cyan text."""
        return CLIHelper.color(text, 'cyan', no_color)

    @staticmethod
    def dim(text, no_color=False):
        """Return dimmed text."""
        return CLIHelper.color(text, 'dim', no_color)

    @staticmethod
    def score_color(score, no_color=False):
        """Get color based on health score."""
        if score >= 80:
            return CLIHelper.green(str(score), no_color)
        elif score >= 60:
            return CLIHelper.yellow(str(score), no_color)
        else:
            return CLIHelper.red(str(score), no_color)

    @staticmethod
    def severity_color(severity, no_color=False):
        """Get color based on issue severity."""
        colors = {
            'error': 'red',
            'warning': 'yellow',
            'info': 'cyan',
            'suggestion': 'blue',
        }
        color_name = colors.get(severity, 'white')
        return CLIHelper.color(severity.upper(), color_name, no_color)

    @staticmethod
    def progress_bar(current, total, width=30, no_color=False):
        """Generate a progress bar string."""
        if total == 0:
            return '[' + ' ' * width + ']'
        filled = int(width * current / total)
        bar = '█' * filled + '░' * (width - filled)
        return CLIHelper.green(f'[{bar}]', no_color)

    @staticmethod
    def file_size_str(size_bytes):
        """Convert bytes to human-readable file size."""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.1f}{unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.1f}TB"

    @staticmethod
    def count_lines(filepath):
        """Count lines in a file."""
        try:
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                return sum(1 for _ in f)
        except (IOError, OSError):
            return 0

    @staticmethod
    def get_system_info():
        """Get system information for reports."""
        return {
            'platform': platform.system(),
            'platform_release': platform.release(),
            'platform_version': platform.version(),
            'architecture': platform.machine(),
            'python_version': platform.python_version(),
        }

    @staticmethod
    def format_duration(seconds):
        """Format duration in seconds to human-readable string."""
        if seconds < 0.001:
            return f"{seconds * 1000000:.0f}μs"
        elif seconds < 1:
            return f"{seconds * 1000:.1f}ms"
        else:
            return f"{seconds:.2f}s"


def read_file_safe(filepath, max_size=1024 * 1024):
    """Safely read file contents with size limit."""
    try:
        size = os.path.getsize(filepath)
        if size > max_size:
            return None, f"File too large ({size} bytes, max {max_size})"
        with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
            return f.read(), None
    except (IOError, OSError) as e:
        return None, str(e)


def count_pattern_in_text(text, pattern):
    """Count occurrences of a regex pattern in text."""
    if not text:
        return 0
    return len(re.findall(pattern, text))


def get_file_extension(filepath):
    """Get lowercase file extension."""
    _, ext = os.path.splitext(filepath)
    return ext.lower()
