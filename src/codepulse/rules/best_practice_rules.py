#!/usr/bin/env python3
"""
Best practice diagnostic rules.
Detects violations of framework-specific best practices.
"""

import re
from .base_rule import BaseRule
from ..models import Severity


class AnyTypeRule(BaseRule):
    """Detect 'any' type usage in TypeScript."""

    id = 'bp-any-type'
    name = 'Any Type Usage'
    description = "Any type usage detected in TypeScript"
    severity = Severity.WARNING
    category = 'Best Practices'
    frameworks = ['all']

    def analyze(self, content, filepath, **kwargs):
        issues = []
        if not content:
            return issues

        if not filepath.endswith(('.ts', '.tsx')):
            return issues

        lines = content.split('\n')
        for i, line in enumerate(lines, 1):
            stripped = line.strip()
            if stripped.startswith('//') or stripped.startswith('*'):
                continue

            if re.search(r':\s*any\b', line) or re.search(r'as\s+any\b', line):
                issues.append(self.create_issue(
                    message="'any' type detected. Use specific types for better type safety.",
                    filepath=filepath,
                    line=i,
                    fix_suggestion='Replace "any" with the appropriate type or "unknown" for truly unknown types.',
                    effort='medium',
                ))

        return issues


class ConsoleLogReactRule(BaseRule):
    """Detect console.log in React components (separate from general console.log)."""

    id = 'bp-console-log-react'
    name = 'Console Log in Component'
    description = 'console.log in React component body'
    severity = Severity.INFO
    category = 'Best Practices'
    frameworks = ['react']

    def analyze(self, content, filepath, **kwargs):
        issues = []
        if not content:
            return issues

        lines = content.split('\n')
        in_component = False
        brace_count = 0

        for i, line in enumerate(lines, 1):
            if re.search(r'(?:function|const)\s+\w+\s*[\(=]', line) or re.search(r'export\s+default', line):
                in_component = True
                brace_count = line.count('{') - line.count('}')

            if in_component:
                brace_count += line.count('{') - line.count('}')
                if re.search(r'console\s*\.\s*debug\s*\(', line):
                    issues.append(self.create_issue(
                        message='console.debug() in component body. Use React DevTools for debugging.',
                        filepath=filepath,
                        line=i,
                        fix_suggestion='Remove console.debug() or use React DevTools Profiler.',
                        effort='quick',
                    ))

                if brace_count <= 0:
                    in_component = False

        return issues


class MissingKeyRule(BaseRule):
    """Detect list rendering without key prop."""

    id = 'bp-missing-key'
    name = 'Missing Key Prop'
    description = 'List rendering without unique key prop'
    severity = Severity.ERROR
    category = 'Best Practices'
    frameworks = ['react']

    def analyze(self, content, filepath, **kwargs):
        issues = []
        if not content:
            return issues

        lines = content.split('\n')
        # Detect .map( without key= in the same or nearby line
        map_pattern = r'\.map\s*\('

        for i, line in enumerate(lines, 1):
            if re.search(map_pattern, line):
                # Check surrounding lines for key prop
                check_range = content.split('\n')[max(0, i-1):min(len(lines), i+5)]
                has_key = any(re.search(r'\bkey\s*=', l) for l in check_range)
                if not has_key:
                    issues.append(self.create_issue(
                        message='List rendering with .map() without key prop detected.',
                        filepath=filepath,
                        line=i,
                        fix_suggestion='Add a unique key prop to list items: key={item.id}',
                        effort='quick',
                    ))

        return issues


class IndexAsKeyRule(BaseRule):
    """Detect array index used as key."""

    id = 'bp-index-as-key'
    name = 'Index as Key'
    description = 'Array index used as key prop (anti-pattern)'
    severity = Severity.WARNING
    category = 'Best Practices'
    frameworks = ['react']

    def analyze(self, content, filepath, **kwargs):
        issues = []
        if not content:
            return issues

        lines = content.split('\n')
        pattern = r'key\s*=\s*\{(?:index|i)\s*\}'

        for i, line in enumerate(lines, 1):
            if re.search(pattern, line):
                issues.append(self.create_issue(
                    message='Array index used as key. This can cause rendering issues when items are reordered.',
                    filepath=filepath,
                    line=i,
                    fix_suggestion='Use a unique identifier from the data (e.g., item.id) as the key.',
                    effort='quick',
                ))

        return issues


class UnusedImportRule(BaseRule):
    """Detect potentially unused imports."""

    id = 'bp-unused-import'
    name = 'Unused Import'
    description = 'Potentially unused import detected'
    severity = Severity.SUGGESTION
    category = 'Best Practices'
    frameworks = ['all']

    def analyze(self, content, filepath, **kwargs):
        issues = []
        if not content:
            return issues

        lines = content.split('\n')
        imports = []

        # Collect imports
        import_pattern = r'import\s+(?:\{([^}]+)\}|(\w+))\s+from\s+["\']([^"\']+)["\']'
        for i, line in enumerate(lines, 1):
            match = re.search(import_pattern, line)
            if match:
                named = match.group(1)
                default = match.group(2)
                source = match.group(3)

                if named:
                    names = [n.strip().split(' as ')[0].strip() for n in named.split(',')]
                    for name in names:
                        if name and not name.startswith('type '):
                            imports.append((name, i, source))
                elif default:
                    imports.append((default, i, source))

        # Check usage (simple heuristic)
        for name, line_num, source in imports:
            # Count occurrences in the rest of the file
            count = len(re.findall(rf'\b{re.escape(name)}\b', content))
            if count <= 1:  # Only the import itself
                # Skip common side-effect imports
                if source in ('react', 'vue', 'svelte'):
                    continue
                issues.append(self.create_issue(
                    message=f'Import "{name}" from "{source}" appears unused.',
                    filepath=filepath,
                    line=line_num,
                    fix_suggestion=f'Remove unused import or verify it is needed.',
                    effort='quick',
                ))

        return issues


class LargeFileRule(BaseRule):
    """Detect files that are too large."""

    id = 'bp-large-file'
    name = 'Large File'
    description = 'File size exceeds recommended limit'
    severity = Severity.WARNING
    category = 'Best Practices'
    frameworks = ['all']

    def analyze(self, content, filepath, **kwargs):
        issues = []
        if not content:
            return issues

        import os
        try:
            size = os.path.getsize(filepath)
        except OSError:
            return issues

        thresholds = [
            (50 * 1024, '50KB', 'quick'),
            (100 * 1024, '100KB', 'medium'),
            (200 * 1024, '200KB', 'complex'),
        ]

        for threshold, label, effort in thresholds:
            if size > threshold:
                issues.append(self.create_issue(
                    message=f'File size is {size // 1024}KB (recommended < {label}).',
                    filepath=filepath,
                    line=1,
                    fix_suggestion='Split large files into smaller, focused modules.',
                    effort=effort,
                ))
                break

        return issues


class MissingErrorBoundaryRule(BaseRule):
    """Detect missing error boundaries in React apps."""

    id = 'bp-missing-error-boundary'
    name = 'Missing Error Boundary'
    description = 'React app without error boundary detected'
    severity = Severity.SUGGESTION
    category = 'Best Practices'
    frameworks = ['react']

    def analyze(self, content, filepath, **kwargs):
        issues = []
        if not content:
            return issues

        # Only check main entry files
        basename = os.path.basename(filepath)
        if basename not in ('index.tsx', 'index.jsx', 'App.tsx', 'App.jsx', 'main.tsx', 'main.jsx'):
            return issues

        if 'ErrorBoundary' not in content and 'componentDidCatch' not in content and 'getDerivedStateFromError' not in content:
            if 'createRoot' in content or 'ReactDOM.render' in content:
                issues.append(self.create_issue(
                    message='App entry point without Error Boundary. Unhandled errors will crash the entire app.',
                    filepath=filepath,
                    line=1,
                    fix_suggestion='Wrap your app with an Error Boundary component to gracefully handle runtime errors.',
                    effort='medium',
                ))

        return issues


class PropDrillingHintRule(BaseRule):
    """Detect potential prop drilling patterns."""

    id = 'bp-prop-drilling'
    name = 'Prop Drilling'
    description = 'Deep prop passing detected (consider Context or state management)'
    severity = Severity.SUGGESTION
    category = 'Best Practices'
    frameworks = ['react']

    def analyze(self, content, filepath, **kwargs):
        issues = []
        if not content:
            return issues

        # Count prop passing depth
        prop_count = len(re.findall(r'prop[s]?\s*=\s*\{', content))
        if prop_count > 10:
            issues.append(self.create_issue(
                message=f'High prop passing detected ({prop_count} props). Consider using Context API or state management.',
                filepath=filepath,
                line=1,
                fix_suggestion='Use React Context, Zustand, or another state management solution to reduce prop drilling.',
                effort='complex',
            ))

        return issues


class DirectDOMRule(BaseRule):
    """Detect direct DOM manipulation in React/Vue."""

    id = 'bp-direct-dom'
    name = 'Direct DOM Manipulation'
    description = 'Direct DOM manipulation in framework component detected'
    severity = Severity.WARNING
    category = 'Best Practices'
    frameworks = ['react', 'vue']

    def analyze(self, content, filepath, **kwargs):
        issues = []
        if not content:
            return issues

        lines = content.split('\n')
        dom_patterns = [
            r'document\.getElementById',
            r'document\.querySelector',
            r'document\.querySelectorAll',
            r'document\.getElementsBy',
            r'document\.createElement',
            r'document\.addEventListener',
        ]

        for i, line in enumerate(lines, 1):
            stripped = line.strip()
            if stripped.startswith('//') or stripped.startswith('*'):
                continue
            # Allow in useEffect/useMounted
            if 'useEffect' in line or 'onMounted' in line:
                continue

            for pattern in dom_patterns:
                if re.search(pattern, line):
                    issues.append(self.create_issue(
                        message=f'Direct DOM manipulation detected. Use framework APIs instead.',
                        filepath=filepath,
                        line=i,
                        fix_suggestion='Use refs (React) or template refs (Vue) for DOM access.',
                        effort='medium',
                    ))
                    break

        return issues


class MissingMetaViewportRule(BaseRule):
    """Detect missing viewport meta tag in HTML."""

    id = 'bp-missing-viewport'
    name = 'Missing Viewport Meta'
    description = 'HTML file missing viewport meta tag'
    severity = Severity.WARNING
    category = 'Best Practices'
    frameworks = ['html']

    def analyze(self, content, filepath, **kwargs):
        issues = []
        if not content:
            return issues

        if not filepath.endswith(('.html', '.htm')):
            return issues

        if 'viewport' not in content:
            issues.append(self.create_issue(
                message='HTML file missing viewport meta tag. This is essential for responsive design.',
                filepath=filepath,
                line=1,
                fix_suggestion='Add <meta name="viewport" content="width=device-width, initial-scale=1.0"> in <head>.',
                effort='quick',
            ))

        return issues
