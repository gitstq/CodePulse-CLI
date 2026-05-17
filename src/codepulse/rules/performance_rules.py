#!/usr/bin/env python3
"""
Performance diagnostic rules.
Detects performance anti-patterns in frontend code.
"""

import re
from .base_rule import BaseRule
from ..models import Severity


class LargeComponentRule(BaseRule):
    """Detect components/files that are too large."""

    id = 'perf-large-component'
    name = 'Large Component'
    description = 'Component or file exceeds recommended size limit (300 lines)'
    severity = Severity.WARNING
    category = 'Performance'
    frameworks = ['all']

    def analyze(self, content, filepath, **kwargs):
        issues = []
        if not content:
            return issues

        lines = content.split('\n')
        line_count = len(lines)

        thresholds = [(300, 'quick'), (500, 'medium'), (800, 'complex')]
        for threshold, effort in thresholds:
            if line_count > threshold:
                issues.append(self.create_issue(
                    message=f'File has {line_count} lines (recommended < {threshold}). '
                            f'Consider splitting into smaller components.',
                    filepath=filepath,
                    line=threshold,
                    fix_suggestion='Extract reusable logic into custom hooks or smaller sub-components.',
                    effort=effort,
                ))
                break

        return issues


class ConsoleLogRule(BaseRule):
    """Detect console.log statements left in code."""

    id = 'perf-console-log'
    name = 'Console Log Statements'
    description = 'Console.log/debug statements found in code'
    severity = Severity.INFO
    category = 'Performance'
    frameworks = ['all']

    def analyze(self, content, filepath, **kwargs):
        issues = []
        if not content:
            return issues

        lines = content.split('\n')
        console_patterns = [
            r'console\s*\.\s*debug\s*\(',
            r'console\s*\.\s*log\s*\(',
            r'console\s*\.\s*info\s*\(',
            r'console\s*\.\s*trace\s*\(',
        ]

        for i, line in enumerate(lines, 1):
            stripped = line.strip()
            # Skip comments
            if stripped.startswith('//') or stripped.startswith('*') or stripped.startswith('/*'):
                continue

            for pattern in console_patterns:
                if re.search(pattern, line):
                    method = re.search(r'console\s*\.\s*(\w+)', line)
                    method_name = method.group(1) if method else 'log'
                    issues.append(self.create_issue(
                        message=f'console.{method_name}() found. Remove before production.',
                        filepath=filepath,
                        line=i,
                        fix_suggestion='Use a proper logging library or remove console statements.',
                        effort='quick',
                    ))
                    break

        return issues


class InlineStyleRule(BaseRule):
    """Detect inline style usage."""

    id = 'perf-inline-style'
    name = 'Inline Styles'
    description = 'Inline style objects detected (use CSS modules or styled-components)'
    severity = Severity.SUGGESTION
    category = 'Performance'
    frameworks = ['react', 'generic']

    def analyze(self, content, filepath, **kwargs):
        issues = []
        if not content:
            return issues

        lines = content.split('\n')
        pattern = r'style\s*=\s*\{\s*\{'

        for i, line in enumerate(lines, 1):
            if re.search(pattern, line):
                issues.append(self.create_issue(
                    message='Inline style object detected. Consider using CSS modules or styled-components.',
                    filepath=filepath,
                    line=i,
                    fix_suggestion='Extract styles to a CSS module or use a styling library.',
                    effort='medium',
                ))

        return issues


class ImageOptimizationRule(BaseRule):
    """Detect unoptimized image usage."""

    id = 'perf-image-opt'
    name = 'Image Optimization'
    description = 'Large or unoptimized image references detected'
    severity = Severity.WARNING
    category = 'Performance'
    frameworks = ['all']

    def analyze(self, content, filepath, **kwargs):
        issues = []
        if not content:
            return issues

        lines = content.split('\n')
        # Detect large image patterns
        img_patterns = [
            r'<img[^>]+src\s*=\s*["\'][^"\']+\.(png|jpg|jpeg|gif|bmp)["\']',
            r'background(?:-image)?\s*:\s*url\(["\']?[^"\')]+\.(png|jpg|jpeg|gif|bmp)',
        ]

        for i, line in enumerate(lines, 1):
            for pattern in img_patterns:
                if re.search(pattern, line, re.IGNORECASE):
                    ext_match = re.search(r'\.(png|jpg|jpeg|gif|bmp)', line, re.IGNORECASE)
                    ext = ext_match.group(1).upper() if ext_match else 'unknown'
                    if ext in ('PNG', 'JPG', 'JPEG', 'BMP'):
                        issues.append(self.create_issue(
                            message=f'Potentially unoptimized image format ({ext}). '
                                    f'Consider using WebP or AVIF for better compression.',
                            filepath=filepath,
                            line=i,
                            fix_suggestion='Convert images to WebP/AVIF format and use responsive srcset.',
                            effort='medium',
                        ))
                    break

        return issues


class BundleSizeHintRule(BaseRule):
    """Detect potential bundle size issues."""

    id = 'perf-bundle-size'
    name = 'Bundle Size Hint'
    description = 'Heavy imports that may increase bundle size'
    severity = Severity.SUGGESTION
    category = 'Performance'
    frameworks = ['all']

    HEAVY_IMPORTS = {
        'moment': 'Use date-fns or dayjs instead (smaller bundle)',
        'lodash': 'Use lodash-es or import specific functions',
        'jquery': 'Consider using native DOM APIs',
        'axios': 'Consider using native fetch API',
        'underscore': 'Use lodash-es or native methods',
    }

    def analyze(self, content, filepath, **kwargs):
        issues = []
        if not content:
            return issues

        lines = content.split('\n')
        for i, line in enumerate(lines, 1):
            for lib, suggestion in self.HEAVY_IMPORTS.items():
                if re.search(r'(?:import|require)\s*.*' + re.escape(lib), line):
                    issues.append(self.create_issue(
                        message=f'Heavy library "{lib}" imported. {suggestion}.',
                        filepath=filepath,
                        line=i,
                        fix_suggestion=suggestion,
                        effort='medium',
                    ))

        return issues


class ReRenderPatternRule(BaseRule):
    """Detect patterns that cause unnecessary re-renders."""

    id = 'perf-rerender'
    name = 'Unnecessary Re-render Pattern'
    description = 'Patterns that may cause unnecessary re-renders'
    severity = Severity.WARNING
    category = 'Performance'
    frameworks = ['react']

    def analyze(self, content, filepath, **kwargs):
        issues = []
        if not content:
            return issues

        lines = content.split('\n')

        # Detect inline object/function creation in JSX
        jsx_inline_pattern = r'<[^>]+\s+(?:style|onClick|onChange|onSubmit|onInput)\s*=\s*\{(?:\(|new\s|\{)'
        for i, line in enumerate(lines, 1):
            if re.search(jsx_inline_pattern, line):
                issues.append(self.create_issue(
                    message='Inline object/function creation in JSX may cause unnecessary re-renders.',
                    filepath=filepath,
                    line=i,
                    fix_suggestion='Use useMemo/useCallback or extract to a stable reference.',
                    effort='quick',
                ))

        # Detect missing React.memo for pure components
        if re.search(r'export\s+default\s+function\s+\w+', content):
            if 'React.memo' not in content and 'memo(' not in content:
                # Only suggest for components that receive props
                if re.search(r'\(\s*\w*(?:props)?\s*\)\s*\{', content):
                    issues.append(self.create_issue(
                        message='Component receives props but is not wrapped in React.memo. '
                                'This may cause unnecessary re-renders.',
                        filepath=filepath,
                        line=1,
                        fix_suggestion='Wrap the component with React.memo() if it renders the same output for the same props.',
                        effort='quick',
                    ))

        return issues
