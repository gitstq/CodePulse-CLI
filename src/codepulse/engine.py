#!/usr/bin/env python3
"""
Core scan engine for CodePulse.
Orchestrates the entire scan process.
"""

import os
import time
from datetime import datetime

from .config import Config
from .models import ScanResult, FileAnalysis, CategoryScore, Severity, Framework
from .frameworks.detector import FrameworkDetector
from .rules.registry import RuleRegistry
from .utils import read_file_safe, CLIHelper


class CodePulseEngine:
    """Main scan engine that orchestrates the diagnosis process."""

    def __init__(self, config):
        """Initialize the engine with configuration."""
        self.config = config

    def run(self):
        """Execute the full scan and return results."""
        start_time = time.time()

        result = ScanResult()
        result.project_path = self.config.target_path
        result.project_name = os.path.basename(self.config.target_path) or 'project'
        result.scan_timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        # Step 1: Detect framework
        if self.config.framework == 'auto':
            fw = FrameworkDetector.detect(self.config.target_path)
            result.framework = Framework(fw)
        else:
            result.framework = Framework(self.config.framework)

        # Step 2: Get source files
        source_files = FrameworkDetector.get_framework_files(
            self.config.target_path, result.framework.value
        )

        # Step 3: Get applicable rules
        rules = RuleRegistry.get_by_framework(result.framework.value)

        # Step 4: Analyze each file
        all_issues = []
        total_lines = 0
        total_size = 0
        skipped = 0
        errors = 0

        for filepath in source_files[:self.config.max_files]:
            # Check ignore patterns
            if self.config.should_ignore(filepath):
                skipped += 1
                continue

            # Read file
            content, err = read_file_safe(filepath, self.config.max_file_size)
            if err:
                errors += 1
                continue

            if content is None:
                skipped += 1
                continue

            # File metrics
            lines = content.count('\n') + 1
            size = os.path.getsize(filepath)
            total_lines += lines
            total_size += size

            # Analyze with each rule
            file_issues = []
            for rule in rules:
                try:
                    issues = rule.analyze(content, filepath, framework=result.framework.value)
                    file_issues.extend(issues)
                except Exception:
                    pass  # Skip rules that error out

            all_issues.extend(file_issues)

            # Create file analysis
            fa = FileAnalysis(
                file_path=filepath,
                relative_path=os.path.relpath(filepath, self.config.target_path),
                lines=lines,
                size_bytes=size,
                language=os.path.splitext(filepath)[1].lstrip('.'),
                issues=file_issues,
            )
            result.files_analyzed.append(fa)

        # Step 5: Calculate scores
        result.total_issues = all_issues
        result.total_files = len(result.files_analyzed)
        result.total_lines = total_lines
        result.total_size_bytes = total_size
        result.skipped_files = skipped
        result.error_files = errors

        # Calculate category scores
        self._calculate_category_scores(result)

        # Calculate overall health score
        result.health_score = self._calculate_health_score(result)

        # Record duration
        result.scan_duration = time.time() - start_time

        return result

    def _calculate_category_scores(self, result):
        """Calculate scores for each health category."""
        categories = {
            'Security': {'max_deduction': 30, 'description': 'Security vulnerabilities and risks'},
            'Performance': {'max_deduction': 25, 'description': 'Performance anti-patterns and optimizations'},
            'Accessibility': {'max_deduction': 20, 'description': 'Accessibility compliance and best practices'},
            'Best Practices': {'max_deduction': 15, 'description': 'Framework-specific best practices'},
            'Code Quality': {'max_deduction': 10, 'description': 'Code maintainability and quality metrics'},
        }

        for cat_name, cat_info in categories.items():
            cat_issues = [i for i in result.total_issues if i.category == cat_name]

            # Weight deductions by severity
            deduction = 0
            for issue in cat_issues:
                if issue.severity == Severity.ERROR:
                    deduction += 3
                elif issue.severity == Severity.WARNING:
                    deduction += 1.5
                elif issue.severity == Severity.INFO:
                    deduction += 0.5
                elif issue.severity == Severity.SUGGESTION:
                    deduction += 0.25

            # Cap deduction
            deduction = min(deduction, cat_info['max_deduction'])
            score = cat_info['max_deduction'] - deduction

            result.category_scores.append(CategoryScore(
                name=cat_name,
                score=score,
                max_score=cat_info['max_deduction'],
                issues_count=len(cat_issues),
                description=cat_info['description'],
            ))

    def _calculate_health_score(self, result):
        """Calculate the overall health score (0-100)."""
        if not result.category_scores:
            return 100.0

        total_max = sum(c.max_score for c in result.category_scores)
        total_score = sum(c.score for c in result.category_scores)

        if total_max == 0:
            return 100.0

        return min(100.0, max(0.0, (total_score / total_max) * 100))
