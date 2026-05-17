#!/usr/bin/env python3
"""
Rule registry - manages all diagnostic rules.
"""

import os
import sys

# Import all rule modules
from .base_rule import BaseRule
from .performance_rules import (
    LargeComponentRule, ConsoleLogRule, InlineStyleRule,
    ImageOptimizationRule, BundleSizeHintRule, ReRenderPatternRule,
)
from .security_rules import (
    DangerouslySetInnerHTMLRule, EvalUsageRule, InnerHTMLRule,
    HardcodedSecretRule, NoHttpRule, ScriptInjectionRule,
)
from .accessibility_rules import (
    MissingAltTextRule, MissingLabelRule, AriaAttributeRule,
    KeyboardNavigationRule, ColorContrastHintRule, SemanticHTMLRule,
)
from .best_practice_rules import (
    AnyTypeRule, ConsoleLogReactRule, MissingKeyRule,
    IndexAsKeyRule, UnusedImportRule, LargeFileRule,
    MissingErrorBoundaryRule, PropDrillingHintRule,
    DirectDOMRule, MissingMetaViewportRule,
)
from .code_quality_rules import (
    ComplexFunctionRule, DeepNestingRule, MagicNumberRule,
    DuplicateCodeHintRule, LongLineRule, TooManyPropsRule,
    MissingTypescriptRule, EmptyBlockRule, DeadCodeHintRule,
)


class RuleRegistry:
    """Registry for all diagnostic rules."""

    _rules = {}

    @classmethod
    def register(cls, rule_class):
        """Register a rule class."""
        rule = rule_class()
        cls._rules[rule.id] = rule

    @classmethod
    def get_all(cls):
        """Get all registered rules."""
        return list(cls._rules.values())

    @classmethod
    def get_by_category(cls, category):
        """Get rules by category."""
        return [r for r in cls._rules.values() if r.category == category]

    @classmethod
    def get_by_framework(cls, framework):
        """Get rules applicable to a framework."""
        return [r for r in cls._rules.values()
                if framework in r.frameworks or 'all' in r.frameworks]

    @classmethod
    def get_by_id(cls, rule_id):
        """Get a rule by its ID."""
        return cls._rules.get(rule_id)

    @classmethod
    def print_rules(cls, no_color=False):
        """Print all available rules."""
        from ..utils import CLIHelper

        categories = {}
        for rule in cls._rules.values():
            cat = rule.category
            if cat not in categories:
                categories[cat] = []
            categories[cat].append(rule)

        print(CLIHelper.bold('\n📋 CodePulse Diagnostic Rules\n', no_color))
        print(f"{'Total Rules:':<20} {len(cls._rules)}\n")

        for cat, rules in sorted(categories.items()):
            print(CLIHelper.bold(f'  📂 {cat}', no_color))
            for rule in sorted(rules, key=lambda r: r.id):
                severity_str = CLIHelper.severity_color(rule.severity.value, no_color)
                print(f"    {rule.id:<30} {severity_str:<10} {rule.description}")
            print()

    @classmethod
    def count(cls):
        """Return total number of registered rules."""
        return len(cls._rules)


def auto_register_rules():
    """Auto-register all built-in rules."""
    # Performance rules
    for rule_class in [
        LargeComponentRule, ConsoleLogRule, InlineStyleRule,
        ImageOptimizationRule, BundleSizeHintRule, ReRenderPatternRule,
    ]:
        RuleRegistry.register(rule_class)

    # Security rules
    for rule_class in [
        DangerouslySetInnerHTMLRule, EvalUsageRule, InnerHTMLRule,
        HardcodedSecretRule, NoHttpRule, ScriptInjectionRule,
    ]:
        RuleRegistry.register(rule_class)

    # Accessibility rules
    for rule_class in [
        MissingAltTextRule, MissingLabelRule, AriaAttributeRule,
        KeyboardNavigationRule, ColorContrastHintRule, SemanticHTMLRule,
    ]:
        RuleRegistry.register(rule_class)

    # Best practice rules
    for rule_class in [
        AnyTypeRule, ConsoleLogReactRule, MissingKeyRule,
        IndexAsKeyRule, UnusedImportRule, LargeFileRule,
        MissingErrorBoundaryRule, PropDrillingHintRule,
        DirectDOMRule, MissingMetaViewportRule,
    ]:
        RuleRegistry.register(rule_class)

    # Code quality rules
    for rule_class in [
        ComplexFunctionRule, DeepNestingRule, MagicNumberRule,
        DuplicateCodeHintRule, LongLineRule, TooManyPropsRule,
        MissingTypescriptRule, EmptyBlockRule, DeadCodeHintRule,
    ]:
        RuleRegistry.register(rule_class)


# Auto-register on import
auto_register_rules()
