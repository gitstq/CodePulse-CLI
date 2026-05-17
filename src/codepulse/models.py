#!/usr/bin/env python3
"""
Core data models for CodePulse scan results.
"""

import time
import os
from enum import Enum
from dataclasses import dataclass, field


class Severity(Enum):
    """Issue severity levels."""
    ERROR = 'error'
    WARNING = 'warning'
    INFO = 'info'
    SUGGESTION = 'suggestion'


class Framework(Enum):
    """Supported frontend frameworks."""
    REACT = 'react'
    VUE = 'vue'
    SVELTE = 'svelte'
    HTML = 'html'
    GENERIC = 'generic'


@dataclass
class Issue:
    """Represents a single diagnostic issue found in code."""
    rule_id: str
    rule_name: str
    severity: Severity
    message: str
    file_path: str
    line_number: int = 0
    column: int = 0
    fix_suggestion: str = ''
    category: str = ''
    effort: str = ''  # 'quick', 'medium', 'complex'

    def to_dict(self):
        """Convert to dictionary."""
        return {
            'rule_id': self.rule_id,
            'rule_name': self.rule_name,
            'severity': self.severity.value,
            'message': self.message,
            'file_path': self.file_path,
            'line': self.line_number,
            'column': self.column,
            'fix_suggestion': self.fix_suggestion,
            'category': self.category,
            'effort': self.effort,
        }


@dataclass
class FileAnalysis:
    """Analysis results for a single file."""
    file_path: str
    relative_path: str
    lines: int = 0
    size_bytes: int = 0
    language: str = ''
    issues: list = field(default_factory=list)
    metrics: dict = field(default_factory=dict)

    @property
    def error_count(self):
        return sum(1 for i in self.issues if i.severity == Severity.ERROR)

    @property
    def warning_count(self):
        return sum(1 for i in self.issues if i.severity == Severity.WARNING)

    @property
    def info_count(self):
        return sum(1 for i in self.issues if i.severity == Severity.INFO)

    @property
    def suggestion_count(self):
        return sum(1 for i in self.issues if i.severity == Severity.SUGGESTION)

    def to_dict(self):
        return {
            'file_path': self.relative_path,
            'lines': self.lines,
            'size_bytes': self.size_bytes,
            'language': self.language,
            'issues': [i.to_dict() for i in self.issues],
            'error_count': self.error_count,
            'warning_count': self.warning_count,
            'info_count': self.info_count,
            'suggestion_count': self.suggestion_count,
            'metrics': self.metrics,
        }


@dataclass
class CategoryScore:
    """Score for a specific health category."""
    name: str
    score: float
    max_score: float
    issues_count: int
    description: str = ''

    @property
    def percentage(self):
        if self.max_score == 0:
            return 100.0
        return min(100.0, (self.score / self.max_score) * 100)

    def to_dict(self):
        return {
            'name': self.name,
            'score': self.score,
            'max_score': self.max_score,
            'percentage': round(self.percentage, 1),
            'issues_count': self.issues_count,
            'description': self.description,
        }


@dataclass
class ScanResult:
    """Complete scan result for a project."""
    project_path: str = ''
    project_name: str = ''
    framework: Framework = Framework.GENERIC
    health_score: float = 0.0
    files_analyzed: list = field(default_factory=list)
    category_scores: list = field(default_factory=list)
    total_issues: list = field(default_factory=list)
    scan_duration: float = 0.0
    scan_timestamp: str = ''
    total_files: int = 0
    total_lines: int = 0
    total_size_bytes: int = 0
    skipped_files: int = 0
    error_files: int = 0

    @property
    def total_errors(self):
        return sum(1 for i in self.total_issues if i.severity == Severity.ERROR)

    @property
    def total_warnings(self):
        return sum(1 for i in self.total_issues if i.severity == Severity.WARNING)

    @property
    def total_info(self):
        return sum(1 for i in self.total_issues if i.severity == Severity.INFO)

    @property
    def total_suggestions(self):
        return sum(1 for i in self.total_issues if i.severity == Severity.SUGGESTION)

    @property
    def grade(self):
        """Get letter grade based on health score."""
        if self.health_score >= 90:
            return 'A+'
        elif self.health_score >= 80:
            return 'A'
        elif self.health_score >= 70:
            return 'B'
        elif self.health_score >= 60:
            return 'C'
        elif self.health_score >= 40:
            return 'D'
        else:
            return 'F'

    def to_dict(self):
        return {
            'project': {
                'name': self.project_name,
                'path': self.project_path,
                'framework': self.framework.value,
            },
            'health_score': round(self.health_score, 1),
            'grade': self.grade,
            'summary': {
                'total_files': self.total_files,
                'files_analyzed': len(self.files_analyzed),
                'skipped_files': self.skipped_files,
                'error_files': self.error_files,
                'total_lines': self.total_lines,
                'total_size_bytes': self.total_size_bytes,
                'total_issues': len(self.total_issues),
                'errors': self.total_errors,
                'warnings': self.total_warnings,
                'info': self.total_info,
                'suggestions': self.total_suggestions,
            },
            'categories': [c.to_dict() for c in self.category_scores],
            'files': [f.to_dict() for f in self.files_analyzed],
            'scan_duration': round(self.scan_duration, 3),
            'scan_timestamp': self.scan_timestamp,
        }
