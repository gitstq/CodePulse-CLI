#!/usr/bin/env python3
"""
Accessibility diagnostic rules.
Detects accessibility issues in frontend code.
"""

import re
from .base_rule import BaseRule
from ..models import Severity


class MissingAltTextRule(BaseRule):
    """Detect images without alt text."""

    id = 'a11y-missing-alt'
    name = 'Missing Alt Text'
    description = 'Image elements without alt attribute detected'
    severity = Severity.ERROR
    category = 'Accessibility'
    frameworks = ['all']

    def analyze(self, content, filepath, **kwargs):
        issues = []
        if not content:
            return issues

        lines = content.split('\n')
        # Match <img> tags without alt attribute
        pattern = r'<img\s+(?!.*?\balt\s*=)[^>]*>'

        for i, line in enumerate(lines, 1):
            if re.search(pattern, line, re.IGNORECASE):
                issues.append(self.create_issue(
                    message='Image element missing alt attribute. All images must have descriptive alt text.',
                    filepath=filepath,
                    line=i,
                    fix_suggestion='Add an alt attribute: <img src="..." alt="description" />',
                    effort='quick',
                ))

        return issues


class MissingLabelRule(BaseRule):
    """Detect form inputs without labels."""

    id = 'a11y-missing-label'
    name = 'Missing Form Label'
    description = 'Form input without associated label detected'
    severity = Severity.WARNING
    category = 'Accessibility'
    frameworks = ['all']

    def analyze(self, content, filepath, **kwargs):
        issues = []
        if not content:
            return issues

        lines = content.split('\n')
        input_pattern = r'<(?:input|textarea|select)\s+(?!.*?(?:aria-label|aria-labelledby|id\s*=\s*["\'][^"\']+["\']))[^>]*(?:type\s*=\s*["\'](?!(?:hidden|submit|reset|button|checkbox|radio)["\']))[^>]*>'

        for i, line in enumerate(lines, 1):
            if re.search(input_pattern, line, re.IGNORECASE):
                issues.append(self.create_issue(
                    message='Form input without associated label or aria-label detected.',
                    filepath=filepath,
                    line=i,
                    fix_suggestion='Add a <label> element or aria-label/aria-labelledby attribute.',
                    effort='quick',
                ))

        return issues


class AriaAttributeRule(BaseRule):
    """Detect incorrect ARIA attribute usage."""

    id = 'a11y-aria-attr'
    name = 'ARIA Attribute Issue'
    description = 'Incorrect or missing ARIA attributes detected'
    severity = Severity.WARNING
    category = 'Accessibility'
    frameworks = ['all']

    def analyze(self, content, filepath, **kwargs):
        issues = []
        if not content:
            return issues

        lines = content.split('\n')

        # Detect role without corresponding attributes
        role_pattern = r'role\s*=\s*["\'](\w+)["\']'
        for i, line in enumerate(lines, 1):
            role_match = re.search(role_pattern, line)
            if role_match:
                role = role_match.group(1).lower()
                # Check for common role/attribute mismatches
                if role == 'button' and not re.search(r'(?:tabIndex|tabindex|onClick|onclick)', line):
                    issues.append(self.create_issue(
                        message=f'role="{role}" used without tabIndex. Interactive roles need keyboard support.',
                        filepath=filepath,
                        line=i,
                        fix_suggestion='Add tabIndex={0} and onKeyDown handler for keyboard accessibility.',
                        effort='quick',
                    ))
                elif role == 'img' and not re.search(r'aria-label|alt\s*=', line):
                    issues.append(self.create_issue(
                        message=f'role="img" used without aria-label or alt text.',
                        filepath=filepath,
                        line=i,
                        fix_suggestion='Add aria-label attribute to describe the image content.',
                        effort='quick',
                    ))

        # Detect aria-hidden on interactive elements
        aria_hidden_interactive = r'aria-hidden\s*=\s*["\']true["\'][^>]*(?:onClick|onSubmit|onKeyDown|href\s*=)'
        for i, line in enumerate(lines, 1):
            if re.search(aria_hidden_interactive, line):
                issues.append(self.create_issue(
                    message='aria-hidden="true" on an interactive element. This makes it inaccessible.',
                    filepath=filepath,
                    line=i,
                    fix_suggestion='Remove aria-hidden from interactive elements or make the element non-interactive.',
                    effort='quick',
                ))

        return issues


class KeyboardNavigationRule(BaseRule):
    """Detect elements that need keyboard navigation support."""

    id = 'a11y-keyboard-nav'
    name = 'Keyboard Navigation'
    description = 'Clickable elements without keyboard support detected'
    severity = Severity.WARNING
    category = 'Accessibility'
    frameworks = ['all']

    def analyze(self, content, filepath, **kwargs):
        issues = []
        if not content:
            return issues

        lines = content.split('\n')
        # Detect div/span with onClick but no keyboard support
        pattern = r'<(?:div|span)\s+[^>]*onClick[^>]*(?!.*?(?:tabIndex|onKeyDown|onKeyPress|role))[^>]*>'

        for i, line in enumerate(lines, 1):
            if re.search(pattern, line):
                issues.append(self.create_issue(
                    message='Clickable div/span without keyboard support (tabIndex, onKeyDown, role).',
                    filepath=filepath,
                    line=i,
                    fix_suggestion='Add role="button", tabIndex={0}, and onKeyDown handler. '
                                  'Consider using a <button> element instead.',
                    effort='quick',
                ))

        return issues


class ColorContrastHintRule(BaseRule):
    """Detect potential color contrast issues."""

    id = 'a11y-color-contrast'
    name = 'Color Contrast'
    description = 'Potential color contrast issues detected'
    severity = Severity.SUGGESTION
    category = 'Accessibility'
    frameworks = ['all']

    def analyze(self, content, filepath, **kwargs):
        issues = []
        if not content:
            return issues

        # Detect very light colors used for text
        light_color_pattern = r'(?:color|Color)\s*:\s*["\']?(#[dDeEfF]{3,6}|rgba?\(\s*2[0-5]\d|rgba?\(\s*[3-9]\d\d)'
        lines = content.split('\n')

        for i, line in enumerate(lines, 1):
            if re.search(light_color_pattern, line):
                issues.append(self.create_issue(
                    message='Very light color detected for text. Verify WCAG AA contrast ratio (4.5:1 minimum).',
                    filepath=filepath,
                    line=i,
                    fix_suggestion='Use a contrast checker tool to verify the color meets WCAG AA standards.',
                    effort='quick',
                ))

        return issues


class SemanticHTMLRule(BaseRule):
    """Detect non-semantic HTML usage."""

    id = 'a11y-semantic-html'
    name = 'Semantic HTML'
    description = 'Non-semantic HTML elements where semantic ones should be used'
    severity = Severity.SUGGESTION
    category = 'Accessibility'
    frameworks = ['html', 'react', 'vue', 'generic']

    def analyze(self, content, filepath, **kwargs):
        issues = []
        if not content:
            return issues

        lines = content.split('\n')

        # Detect div used as a button
        div_button_pattern = r'<div\s+[^>]*className\s*=\s*["\'][^"\']*(?:btn|button|click)[^"\']*["\'][^>]*onClick'
        for i, line in enumerate(lines, 1):
            if re.search(div_button_pattern, line, re.IGNORECASE):
                issues.append(self.create_issue(
                    message='div element used as a button. Use a semantic <button> element instead.',
                    filepath=filepath,
                    line=i,
                    fix_suggestion='Replace <div> with <button> for better accessibility.',
                    effort='quick',
                ))

        return issues
