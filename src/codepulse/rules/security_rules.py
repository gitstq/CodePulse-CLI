#!/usr/bin/env python3
"""
Security diagnostic rules.
Detects security vulnerabilities in frontend code.
"""

import re
from .base_rule import BaseRule
from ..models import Severity


class DangerouslySetInnerHTMLRule(BaseRule):
    """Detect dangerouslySetInnerHTML usage."""

    id = 'sec-dangerously-set-innerhtml'
    name = 'Dangerously Set InnerHTML'
    description = 'dangerouslySetInnerHTML usage detected (XSS risk)'
    severity = Severity.ERROR
    category = 'Security'
    frameworks = ['react']

    def analyze(self, content, filepath, **kwargs):
        issues = []
        if not content:
            return issues

        lines = content.split('\n')
        pattern = r'dangerouslySetInnerHTML'

        for i, line in enumerate(lines, 1):
            if re.search(pattern, line):
                issues.append(self.create_issue(
                    message='dangerouslySetInnerHTML detected. This is a potential XSS vulnerability.',
                    filepath=filepath,
                    line=i,
                    fix_suggestion='Use a sanitization library like DOMPurify before passing HTML.',
                    effort='quick',
                ))

        return issues


class EvalUsageRule(BaseRule):
    """Detect eval() and similar dangerous functions."""

    id = 'sec-eval-usage'
    name = 'Eval Usage'
    description = 'eval() or similar dangerous function detected'
    severity = Severity.ERROR
    category = 'Security'
    frameworks = ['all']

    DANGEROUS_FUNCTIONS = [
        r'\beval\s*\(',
        r'\bFunction\s*\(',
        r'\bsetTimeout\s*\(\s*["\']',
        r'\bsetInterval\s*\(\s*["\']',
        r'\bnew\s+Function\s*\(',
        r'document\.write\s*\(',
    ]

    def analyze(self, content, filepath, **kwargs):
        issues = []
        if not content:
            return issues

        lines = content.split('\n')
        for i, line in enumerate(lines, 1):
            stripped = line.strip()
            if stripped.startswith('//') or stripped.startswith('*'):
                continue

            for pattern in self.DANGEROUS_FUNCTIONS:
                if re.search(pattern, line):
                    func_name = re.search(r'\b(eval|Function|setTimeout|setInterval|document\.write)', line)
                    name = func_name.group(0) if func_name else 'dangerous function'
                    issues.append(self.create_issue(
                        message=f'{name}() detected. This can lead to code injection attacks.',
                        filepath=filepath,
                        line=i,
                        fix_suggestion='Avoid eval() and similar functions. Use safer alternatives.',
                        effort='medium',
                    ))
                    break

        return issues


class InnerHTMLRule(BaseRule):
    """Detect direct innerHTML assignment."""

    id = 'sec-innerhtml'
    name = 'Direct innerHTML Assignment'
    description = 'Direct innerHTML assignment detected (XSS risk)'
    severity = Severity.ERROR
    category = 'Security'
    frameworks = ['vue', 'html', 'generic']

    def analyze(self, content, filepath, **kwargs):
        issues = []
        if not content:
            return issues

        lines = content.split('\n')
        pattern = r'\.innerHTML\s*='

        for i, line in enumerate(lines, 1):
            if re.search(pattern, line):
                issues.append(self.create_issue(
                    message='Direct innerHTML assignment detected. This is an XSS vulnerability.',
                    filepath=filepath,
                    line=i,
                    fix_suggestion='Use textContent or a sanitization library like DOMPurify.',
                    effort='quick',
                ))

        return issues


class HardcodedSecretRule(BaseRule):
    """Detect hardcoded secrets and API keys."""

    id = 'sec-hardcoded-secret'
    name = 'Hardcoded Secret'
    description = 'Hardcoded API keys, secrets, or passwords detected'
    severity = Severity.ERROR
    category = 'Security'
    frameworks = ['all']

    SECRET_PATTERNS = [
        (r'(?:api[_-]?key|apikey|api[_-]?secret)\s*[:=]\s*["\'][^"\']{8,}["\']', 'API key'),
        (r'(?:password|passwd|pwd)\s*[:=]\s*["\'][^"\']{4,}["\']', 'Password'),
        (r'(?:secret|token|auth[_-]?token)\s*[:=]\s*["\'][^"\']{8,}["\']', 'Secret/Token'),
        (r'(?:Bearer|Basic)\s+["\'][A-Za-z0-9\-_\.]+["\']', 'Auth credential'),
        (r'["\'][A-Za-z0-9]{32,}["\']', 'Potential hardcoded key'),
    ]

    def analyze(self, content, filepath, **kwargs):
        issues = []
        if not content:
            return issues

        lines = content.split('\n')
        for i, line in enumerate(lines, 1):
            stripped = line.strip()
            if stripped.startswith('//') or stripped.startswith('*') or stripped.startswith('#'):
                continue
            # Skip example/placeholder values
            if any(kw in stripped.lower() for kw in ['example', 'placeholder', 'your_', 'xxx', 'todo']):
                continue

            for pattern, label in self.SECRET_PATTERNS:
                if re.search(pattern, line, re.IGNORECASE):
                    issues.append(self.create_issue(
                        message=f'Potential hardcoded {label} detected. Move to environment variables.',
                        filepath=filepath,
                        line=i,
                        fix_suggestion='Use environment variables or a secrets manager.',
                        effort='quick',
                    ))
                    break

        return issues


class NoHttpRule(BaseRule):
    """Detect HTTP (non-HTTPS) URLs."""

    id = 'sec-no-http'
    name = 'Insecure HTTP URL'
    description = 'HTTP (non-HTTPS) URL detected'
    severity = Severity.WARNING
    category = 'Security'
    frameworks = ['all']

    def analyze(self, content, filepath, **kwargs):
        issues = []
        if not content:
            return issues

        lines = content.split('\n')
        # Match http:// but not https:// and not localhost
        pattern = r'["\']http://(?!localhost[:/]|127\.0\.0\.1[:/]|0\.0\.0\.0[:/]|10\.\d+\.\d+\.\d+|192\.168\.\d+\.\d+)'

        for i, line in enumerate(lines, 1):
            if re.search(pattern, line):
                issues.append(self.create_issue(
                    message='Insecure HTTP URL detected. Use HTTPS instead.',
                    filepath=filepath,
                    line=i,
                    fix_suggestion='Replace http:// with https:// for all external URLs.',
                    effort='quick',
                ))

        return issues


class ScriptInjectionRule(BaseRule):
    """Detect potential script injection vectors."""

    id = 'sec-script-injection'
    name = 'Script Injection Risk'
    description = 'Potential script injection vector detected'
    severity = Severity.ERROR
    category = 'Security'
    frameworks = ['html', 'vue', 'generic']

    def analyze(self, content, filepath, **kwargs):
        issues = []
        if not content:
            return issues

        lines = content.split('\n')
        patterns = [
            (r'v-html\s*=\s*', 'v-html directive (Vue) - ensure content is sanitized'),
            (r'\{\{\s*.*(?:innerHTML|outerHTML)\s*.*\}\}', 'Template expression with innerHTML'),
            (r'document\.insertAdjacentHTML', 'insertAdjacentHTML - ensure content is sanitized'),
        ]

        for i, line in enumerate(lines, 1):
            for pattern, message in patterns:
                if re.search(pattern, line):
                    issues.append(self.create_issue(
                        message=message,
                        filepath=filepath,
                        line=i,
                        fix_suggestion='Sanitize HTML content using DOMPurify or similar library.',
                        effort='quick',
                    ))

        return issues
