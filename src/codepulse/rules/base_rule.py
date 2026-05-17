#!/usr/bin/env python3
"""
Base rule class - all diagnostic rules inherit from this.
"""

from abc import ABC, abstractmethod
from ..models import Issue, Severity


class BaseRule(ABC):
    """Abstract base class for all diagnostic rules."""

    # Rule metadata (override in subclasses)
    id = 'base-rule'
    name = 'Base Rule'
    description = 'Base diagnostic rule'
    severity = Severity.WARNING
    category = 'general'
    frameworks = ['all']  # Which frameworks this rule applies to

    @abstractmethod
    def analyze(self, content, filepath, **kwargs):
        """Analyze file content and return list of issues.

        Args:
            content: String content of the file
            filepath: Path to the file being analyzed
            **kwargs: Additional context (framework, etc.)

        Returns:
            list[Issue]: List of issues found
        """
        return []

    def create_issue(self, message, filepath, line=0, column=0,
                     fix_suggestion='', effort='quick'):
        """Helper to create an Issue instance."""
        return Issue(
            rule_id=self.id,
            rule_name=self.name,
            severity=self.severity,
            message=message,
            file_path=filepath,
            line_number=line,
            column=column,
            fix_suggestion=fix_suggestion,
            category=self.category,
            effort=effort,
        )
