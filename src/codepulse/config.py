#!/usr/bin/env python3
"""
Configuration module for CodePulse.
Handles CLI argument parsing and configuration management.
"""

import os
import re
import sys


class Config:
    """Configuration holder for CodePulse scan."""

    def __init__(self):
        self.target_path = '.'
        self.json_output = False
        self.html_output = False
        self.score_only = False
        self.show_help = False
        self.show_version = False
        self.show_rules = False
        self.verbose = False
        self.no_color = False
        self.ignore_patterns = [
            'node_modules', '.git', 'dist', 'build', '.next',
            '.nuxt', '.output', '.svelte-kit', 'coverage',
            '.cache', '.parcel-cache', '.turbo', '.vercel',
            '__pycache__', '.venv', 'venv', '.env', '*.min.js',
            '*.min.css', 'vendor', 'bower_components'
        ]
        self.framework = 'auto'
        self.max_file_size = 1024 * 1024  # 1MB
        self.max_files = 500
        self.score_threshold = 60

    @classmethod
    def from_args(cls, args):
        """Parse command-line arguments into Config."""
        config = cls()
        i = 0
        positional = []

        while i < len(args):
            arg = args[i]

            if arg in ('--help', '-h'):
                config.show_help = True
            elif arg in ('--version', '-V'):
                config.show_version = True
            elif arg in ('--json', '-j'):
                config.json_output = True
            elif arg in ('--html', '-H'):
                config.html_output = True
            elif arg in ('--score', '-s'):
                config.score_only = True
            elif arg in ('--rules', '-r'):
                config.show_rules = True
            elif arg in ('--verbose', '-v'):
                config.verbose = True
            elif arg == '--no-color':
                config.no_color = True
            elif arg == '--ignore':
                i += 1
                if i < len(args):
                    patterns = args[i].split(',')
                    config.ignore_patterns.extend(p.strip() for p in patterns)
            elif arg == '--framework':
                i += 1
                if i < len(args):
                    config.framework = args[i].lower()
            elif not arg.startswith('-'):
                positional.append(arg)

            i += 1

        if positional:
            config.target_path = positional[0]

        # Resolve target path
        config.target_path = os.path.abspath(config.target_path)

        # Detect if terminal supports color
        if not config.no_color:
            config.no_color = not sys.stdout.isatty() if hasattr(sys.stdout, 'isatty') else True

        return config

    def should_ignore(self, filepath):
        """Check if a file should be ignored based on patterns."""
        import fnmatch
        rel_path = os.path.relpath(filepath, self.target_path)

        for pattern in self.ignore_patterns:
            if fnmatch.fnmatch(rel_path, pattern):
                return True
            if fnmatch.fnmatch(os.path.basename(filepath), pattern):
                return True
            # Directory matching
            parts = rel_path.replace('\\', '/').split('/')
            if pattern in parts:
                return True

        return False
