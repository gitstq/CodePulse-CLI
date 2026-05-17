#!/usr/bin/env python3
"""
Code quality diagnostic rules.
Detects code quality issues and maintainability concerns.
"""

import re
import os
from .base_rule import BaseRule
from ..models import Severity


class ComplexFunctionRule(BaseRule):
    """Detect overly complex functions."""

    id = 'cq-complex-function'
    name = 'Complex Function'
    description = 'Function exceeds recommended complexity (cyclomatic complexity proxy)'
    severity = Severity.WARNING
    category = 'Code Quality'
    frameworks = ['all']

    def analyze(self, content, filepath, **kwargs):
        issues = []
        if not content:
            return issues

        lines = content.split('\n')
        functions = self._extract_functions(content)

        for func_name, start_line, func_body in functions:
            complexity = self._estimate_complexity(func_body)
            if complexity > 15:
                issues.append(self.create_issue(
                    message=f'Function "{func_name}" has estimated complexity of {complexity} (recommended < 10). '
                            f'Consider breaking it into smaller functions.',
                    filepath=filepath,
                    line=start_line,
                    fix_suggestion='Extract logic into smaller, focused helper functions.',
                    effort='complex',
                ))
            elif complexity > 10:
                issues.append(self.create_issue(
                    message=f'Function "{func_name}" has estimated complexity of {complexity}. Consider simplifying.',
                    filepath=filepath,
                    line=start_line,
                    fix_suggestion='Reduce branching and extract helper functions.',
                    effort='medium',
                ))

        return issues

    def _extract_functions(self, content):
        """Extract function definitions with their bodies."""
        functions = []
        lines = content.split('\n')

        pattern = r'(?:function\s+(\w+)|(?:const|let|var)\s+(\w+)\s*=\s*(?:async\s+)?(?:\([^)]*\)|[^=])\s*=>|(?:const|let|var)\s+(\w+)\s*=\s*(?:async\s+)?function)'

        for i, line in enumerate(lines):
            match = re.search(pattern, line)
            if match:
                func_name = match.group(1) or match.group(2) or match.group(3)
                if func_name and not func_name.startswith('_'):
                    # Extract function body (simplified)
                    start = i
                    brace_count = 0
                    body_lines = []
                    found_open = False

                    for j in range(i, min(i + 200, len(lines))):
                        body_lines.append(lines[j])
                        brace_count += lines[j].count('{') - lines[j].count('}')
                        if '{' in lines[j]:
                            found_open = True
                        if found_open and brace_count <= 0:
                            break

                    functions.append((func_name, start + 1, '\n'.join(body_lines)))

        return functions

    def _estimate_complexity(self, func_body):
        """Estimate cyclomatic complexity from function body."""
        decision_points = [
            r'\bif\b', r'\belse\s+if\b', r'\bfor\b', r'\bwhile\b',
            r'\bcase\b', r'\bcatch\b', r'\?\?', r'\?[^.?]',
            r'\&\&', r'\|\|', r'\bswitch\b', r'\.filter\b',
            r'\.map\b', r'\.reduce\b', r'\.forEach\b',
            r'\btry\b', r'\bthrow\b',
        ]
        complexity = 1  # Base complexity
        for pattern in decision_points:
            complexity += len(re.findall(pattern, func_body))
        return complexity


class DeepNestingRule(BaseRule):
    """Detect deeply nested code."""

    id = 'cq-deep-nesting'
    name = 'Deep Nesting'
    description = 'Code nesting depth exceeds recommended limit'
    severity = Severity.WARNING
    category = 'Code Quality'
    frameworks = ['all']

    def analyze(self, content, filepath, **kwargs):
        issues = []
        if not content:
            return issues

        lines = content.split('\n')
        max_depth = 0
        max_depth_line = 0

        for i, line in enumerate(lines, 1):
            if not line.strip() or line.strip().startswith('//') or line.strip().startswith('*'):
                continue

            # Calculate indentation depth
            indent = len(line) - len(line.lstrip())
            depth = indent // (2 if '\t' not in line else 1)  # Assume 2-space indent

            if depth > max_depth:
                max_depth = depth
                max_depth_line = i

        if max_depth > 5:
            issues.append(self.create_issue(
                message=f'Deep nesting detected (depth: {max_depth}) at line {max_depth_line}. '
                        f'Recommended max depth is 4.',
                filepath=filepath,
                line=max_depth_line,
                fix_suggestion='Extract nested logic into separate functions or use early returns.',
                effort='medium',
            ))

        return issues


class MagicNumberRule(BaseRule):
    """Detect magic numbers in code."""

    id = 'cq-magic-number'
    name = 'Magic Number'
    description = 'Magic number detected (use named constants)'
    severity = Severity.SUGGESTION
    category = 'Code Quality'
    frameworks = ['all']

    def analyze(self, content, filepath, **kwargs):
        issues = []
        if not content:
            return issues

        lines = content.split('\n')
        # Common exceptions
        exceptions = {0, 1, -1, 2, 10, 100, 1000, 0.5, 1.0}

        for i, line in enumerate(lines, 1):
            stripped = line.strip()
            if stripped.startswith('//') or stripped.startswith('*') or stripped.startswith('#'):
                continue
            # Skip import/export lines
            if stripped.startswith('import ') or stripped.startswith('export '):
                continue
            # Skip CSS-like values
            if 'px' in stripped or 'em' in stripped or 'rem' in stripped or '%' in stripped:
                continue
            # Skip port numbers
            if 'localhost' in stripped or 'port' in stripped.lower() or ':3000' in stripped or ':8080' in stripped:
                continue
            # Skip version numbers
            if re.search(r'version|Version|VERSION', stripped):
                continue

            # Find standalone numbers
            numbers = re.findall(r'(?<![.\w])(\d+)(?![.\w])', stripped)
            for num_str in numbers:
                try:
                    num = int(num_str)
                except ValueError:
                    continue
                if num not in exceptions and num > 2:
                    issues.append(self.create_issue(
                        message=f'Magic number {num} detected. Use a named constant for clarity.',
                        filepath=filepath,
                        line=i,
                        fix_suggestion=f'Extract {num} into a named constant (e.g., const MAX_RETRIES = {num}).',
                        effort='quick',
                    ))
                    break  # One issue per line

        return issues


class DuplicateCodeHintRule(BaseRule):
    """Detect potential code duplication."""

    id = 'cq-duplicate-code'
    name = 'Duplicate Code'
    description = 'Potential code duplication detected'
    severity = Severity.SUGGESTION
    category = 'Code Quality'
    frameworks = ['all']

    def analyze(self, content, filepath, **kwargs):
        issues = []
        if not content:
            return issues

        lines = content.split('\n')
        # Simple heuristic: find repeated non-trivial lines
        line_counts = {}
        for i, line in enumerate(lines, 1):
            stripped = line.strip()
            if len(stripped) < 20:  # Skip short lines
                continue
            if stripped.startswith('//') or stripped.startswith('*') or stripped.startswith('import'):
                continue

            if stripped not in line_counts:
                line_counts[stripped] = []
            line_counts[stripped].append(i)

        for line_text, occurrences in line_counts.items():
            if len(occurrences) >= 3:
                issues.append(self.create_issue(
                    message=f'Duplicated code detected ({len(occurrences)} occurrences). '
                            f'Consider extracting into a reusable function.',
                    filepath=filepath,
                    line=occurrences[0],
                    fix_suggestion='Extract duplicated logic into a shared utility function.',
                    effort='medium',
                ))
                break  # Only report once per file

        return issues


class LongLineRule(BaseRule):
    """Detect excessively long lines."""

    id = 'cq-long-line'
    name = 'Long Line'
    description = 'Line exceeds recommended length'
    severity = Severity.SUGGESTION
    category = 'Code Quality'
    frameworks = ['all']

    def analyze(self, content, filepath, **kwargs):
        issues = []
        if not content:
            return issues

        lines = content.split('\n')
        max_line_length = 120
        count = 0

        for i, line in enumerate(lines, 1):
            # Skip import lines with long paths
            if line.strip().startswith('import ') and 'from' in line:
                continue

            if len(line) > max_line_length:
                count += 1
                if count <= 3:  # Only report first 3
                    issues.append(self.create_issue(
                        message=f'Line length is {len(line)} chars (recommended < {max_line_length}).',
                        filepath=filepath,
                        line=i,
                        fix_suggestion='Break long lines into multiple lines for readability.',
                        effort='quick',
                    ))

        if count > 3:
            issues.append(self.create_issue(
                message=f'... and {count - 3} more long lines in this file.',
                filepath=filepath,
                line=0,
                effort='quick',
            ))

        return issues


class TooManyPropsRule(BaseRule):
    """Detect components with too many props."""

    id = 'cq-too-many-props'
    name = 'Too Many Props'
    description = 'Component accepts too many props'
    severity = Severity.WARNING
    category = 'Code Quality'
    frameworks = ['react', 'vue']

    def analyze(self, content, filepath, **kwargs):
        issues = []
        if not content:
            return issues

        # Count props in interface/type definitions
        interface_pattern = r'(?:interface|type)\s+\w*(?:Props|Properties)\s*(?:=\s*)?\{'
        matches = list(re.finditer(interface_pattern, content))

        for match in matches:
            # Extract the block content
            start = match.end()
            brace_count = 1
            end = start
            while end < len(content) and brace_count > 0:
                if content[end] == '{':
                    brace_count += 1
                elif content[end] == '}':
                    brace_count -= 1
                end += 1

            block = content[start:end]
            # Count properties
            prop_count = len(re.findall(r'(?:readonly\s+)?\w+\s*(?:\?)?\s*:', block))

            if prop_count > 15:
                issues.append(self.create_issue(
                    message=f'Component has {prop_count} props (recommended < 10). Consider composition.',
                    filepath=filepath,
                    line=content[:match.start()].count('\n') + 1,
                    fix_suggestion='Split into smaller components or use a context/state management solution.',
                    effort='complex',
                ))
            elif prop_count > 10:
                issues.append(self.create_issue(
                    message=f'Component has {prop_count} props. Consider grouping related props.',
                    filepath=filepath,
                    line=content[:match.start()].count('\n') + 1,
                    fix_suggestion='Group related props into sub-objects or use composition pattern.',
                    effort='medium',
                ))

        return issues


class MissingTypescriptRule(BaseRule):
    """Detect JavaScript files that should be TypeScript."""

    id = 'cq-missing-typescript'
    name = 'Missing TypeScript'
    description = 'JavaScript file that may benefit from TypeScript'
    severity = Severity.SUGGESTION
    category = 'Code Quality'
    frameworks = ['all']

    def analyze(self, content, filepath, **kwargs):
        issues = []
        if not content:
            return issues

        # Only check .js/.jsx files
        ext = os.path.splitext(filepath)[1].lower()
        if ext not in ('.js', '.jsx'):
            return issues

        # Check for TypeScript-like patterns that suggest TS would be beneficial
        ts_indicators = [
            r':\s*(?:string|number|boolean|object|array)\b',
            r'@param\s+\{',
            r'@returns\s+\{',
            r'@type\s*\{',
            r'JSDoc',
        ]

        indicator_count = sum(1 for p in ts_indicators if re.search(p, content))

        if indicator_count >= 2:
            issues.append(self.create_issue(
                message='JavaScript file with type annotations detected. Consider migrating to TypeScript.',
                filepath=filepath,
                line=1,
                fix_suggestion='Rename to .ts/.tsx and convert JSDoc types to TypeScript types.',
                effort='complex',
            ))

        return issues


class EmptyBlockRule(BaseRule):
    """Detect empty code blocks."""

    id = 'cq-empty-block'
    name = 'Empty Block'
    description = 'Empty code block detected'
    severity = Severity.WARNING
    category = 'Code Quality'
    frameworks = ['all']

    def analyze(self, content, filepath, **kwargs):
        issues = []
        if not content:
            return issues

        lines = content.split('\n')
        empty_block_pattern = r'(?:if|else|for|while|try|catch|function|class)\s*\([^)]*\)\s*\{\s*\}'

        for i, line in enumerate(lines, 1):
            if re.search(empty_block_pattern, line):
                issues.append(self.create_issue(
                    message='Empty code block detected. Add implementation or a comment explaining why it is empty.',
                    filepath=filepath,
                    line=i,
                    fix_suggestion='Add implementation or a TODO comment.',
                    effort='quick',
                ))

        return issues


class DeadCodeHintRule(BaseRule):
    """Detect potential dead code."""

    id = 'cq-dead-code'
    name = 'Dead Code'
    description = 'Potential dead code detected'
    severity = Severity.SUGGESTION
    category = 'Code Quality'
    frameworks = ['all']

    def analyze(self, content, filepath, **kwargs):
        issues = []
        if not content:
            return issues

        lines = content.split('\n')

        # Detect unreachable code after return
        for i in range(len(lines) - 1):
            if re.search(r'\breturn\b', lines[i]) and not re.search(r'if|else|for|while|try|catch', lines[i]):
                # Check if next non-empty line is code (not closing brace)
                for j in range(i + 1, min(i + 5, len(lines))):
                    next_line = lines[j].strip()
                    if not next_line:
                        continue
                    if next_line == '}' or next_line.startswith('//') or next_line.startswith('*'):
                        continue
                    # This might be unreachable code
                    if re.search(r'(?:const|let|var|function|class|if|for|while)\s', next_line):
                        issues.append(self.create_issue(
                            message='Potential unreachable code after return statement.',
                            filepath=filepath,
                            line=j + 1,
                            fix_suggestion='Remove unreachable code or restructure the logic.',
                            effort='quick',
                        ))
                    break

        # Detect commented-out code blocks (3+ consecutive comment lines with code-like content)
        comment_block = []
        for i, line in enumerate(lines, 1):
            stripped = line.strip()
            if stripped.startswith('//') and len(stripped) > 5:
                # Check if it looks like commented-out code
                code_indicators = ['const ', 'let ', 'var ', 'function ', 'if ', 'for ', 'return ', 'import ']
                if any(ind in stripped for ind in code_indicators):
                    comment_block.append(i)
                else:
                    if len(comment_block) >= 3:
                        issues.append(self.create_issue(
                            message=f'Block of commented-out code detected (lines {comment_block[0]}-{comment_block[-1]}). '
                                    f'Remove dead code.',
                            filepath=filepath,
                            line=comment_block[0],
                            fix_suggestion='Remove commented-out code. Use version control for history.',
                            effort='quick',
                        ))
                    comment_block = []
            else:
                if len(comment_block) >= 3:
                    issues.append(self.create_issue(
                        message=f'Block of commented-out code detected (lines {comment_block[0]}-{comment_block[-1]}).',
                        filepath=filepath,
                        line=comment_block[0],
                        fix_suggestion='Remove commented-out code. Use version control for history.',
                        effort='quick',
                    ))
                comment_block = []

        return issues
