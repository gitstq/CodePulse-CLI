#!/usr/bin/env python3
"""
Tests for CodePulse diagnostic rules.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src'))

from codepulse.models import Severity
from codepulse.rules.performance_rules import (
    LargeComponentRule, ConsoleLogRule, InlineStyleRule,
    BundleSizeHintRule, ReRenderPatternRule,
)
from codepulse.rules.security_rules import (
    DangerouslySetInnerHTMLRule, EvalUsageRule, InnerHTMLRule,
    HardcodedSecretRule, NoHttpRule,
)
from codepulse.rules.accessibility_rules import (
    MissingAltTextRule, MissingLabelRule, KeyboardNavigationRule,
)
from codepulse.rules.best_practice_rules import (
    AnyTypeRule, MissingKeyRule, IndexAsKeyRule, LargeFileRule,
)
from codepulse.rules.code_quality_rules import (
    DeepNestingRule, LongLineRule, EmptyBlockRule, MagicNumberRule,
)
from codepulse.rules.registry import RuleRegistry


def test_large_component_rule():
    """Test detection of oversized components."""
    rule = LargeComponentRule()
    content = '\n'.join([f'// line {i}' for i in range(350)])
    issues = rule.analyze(content, '/test/LargeComponent.tsx')
    assert len(issues) == 1
    assert issues[0].severity == Severity.WARNING
    assert '350' in issues[0].message
    print('  ✅ LargeComponentRule passed')


def test_console_log_rule():
    """Test detection of console.log statements."""
    rule = ConsoleLogRule()
    content = '''
function test() {
    console.log("hello");
    console.debug("debug");
    // console.log("commented");
}
'''
    issues = rule.analyze(content, '/test/app.js')
    assert len(issues) == 2
    assert issues[0].line_number == 3
    assert issues[1].line_number == 4
    print('  ✅ ConsoleLogRule passed')


def test_dangerously_set_innerhtml():
    """Test detection of dangerouslySetInnerHTML."""
    rule = DangerouslySetInnerHTMLRule()
    content = 'const el = <div dangerouslySetInnerHTML={{ __html: html }} />;'
    issues = rule.analyze(content, '/test/App.tsx')
    assert len(issues) == 1
    assert issues[0].severity == Severity.ERROR
    print('  ✅ DangerouslySetInnerHTMLRule passed')


def test_eval_usage():
    """Test detection of eval() usage."""
    rule = EvalUsageRule()
    content = '''
const x = eval("2 + 2");
// eval("commented");
const fn = new Function("return 1");
'''
    issues = rule.analyze(content, '/test/app.js')
    assert len(issues) == 2
    assert issues[0].severity == Severity.ERROR
    print('  ✅ EvalUsageRule passed')


def test_innerhtml():
    """Test detection of innerHTML assignment."""
    rule = InnerHTMLRule()
    content = 'document.getElementById("app").innerHTML = "<h1>Hello</h1>";'
    issues = rule.analyze(content, '/test/app.js')
    assert len(issues) == 1
    assert issues[0].severity == Severity.ERROR
    print('  ✅ InnerHTMLRule passed')


def test_missing_alt_text():
    """Test detection of images without alt text."""
    rule = MissingAltTextRule()
    content = '<img src="photo.jpg" />\n<img src="logo.png" alt="Company Logo" />'
    issues = rule.analyze(content, '/test/index.html')
    assert len(issues) == 1
    assert issues[0].line_number == 1
    print('  ✅ MissingAltTextRule passed')


def test_missing_key():
    """Test detection of missing key prop in lists."""
    rule = MissingKeyRule()
    content = '{items.map(item => <div>{item.name}</div>)}'
    issues = rule.analyze(content, '/test/List.tsx')
    assert len(issues) == 1
    assert issues[0].severity == Severity.ERROR
    print('  ✅ MissingKeyRule passed')


def test_index_as_key():
    """Test detection of index used as key."""
    rule = IndexAsKeyRule()
    content = '{items.map((item, index) => <div key={index}>{item.name}</div>)}'
    issues = rule.analyze(content, '/test/List.tsx')
    assert len(issues) == 1
    assert issues[0].severity == Severity.WARNING
    print('  ✅ IndexAsKeyRule passed')


def test_any_type():
    """Test detection of 'any' type in TypeScript."""
    rule = AnyTypeRule()
    content = 'const data: any = fetchData();\nconst x = data as any;'
    issues = rule.analyze(content, '/test/types.ts')
    assert len(issues) == 2
    print('  ✅ AnyTypeRule passed')

    # Should not trigger on .js files
    issues_js = rule.analyze(content, '/test/app.js')
    assert len(issues_js) == 0
    print('  ✅ AnyTypeRule (JS skip) passed')


def test_bundle_size_hint():
    """Test detection of heavy imports."""
    rule = BundleSizeHintRule()
    content = """import moment from 'moment';
import _ from 'lodash';
import axios from 'axios';
"""
    issues = rule.analyze(content, '/test/app.js')
    assert len(issues) == 3
    print('  ✅ BundleSizeHintRule passed')


def test_hardcoded_secret():
    """Test detection of hardcoded secrets."""
    rule = HardcodedSecretRule()
    content = '''
const API_KEY = "sk-1234567890abcdef";
const password = "mySecret123";
// password = "example"
'''
    issues = rule.analyze(content, '/test/config.js')
    assert len(issues) == 2
    print('  ✅ HardcodedSecretRule passed')


def test_no_http():
    """Test detection of HTTP URLs."""
    rule = NoHttpRule()
    content = '''
fetch("http://api.example.com/data");
fetch("https://api.example.com/data");
fetch("http://localhost:3000/api");
'''
    issues = rule.analyze(content, '/test/api.js')
    assert len(issues) == 1
    print('  ✅ NoHttpRule passed')


def test_deep_nesting():
    """Test detection of deep nesting."""
    rule = DeepNestingRule()
    lines = [''] * 6
    for i in range(6):
        lines.append('  ' * (i + 1) + f'if (x{i}) {{')
    content = '\n'.join(lines)
    issues = rule.analyze(content, '/test/nested.js')
    assert len(issues) >= 1
    print('  ✅ DeepNestingRule passed')


def test_long_line():
    """Test detection of long lines."""
    rule = LongLineRule()
    content = 'a' * 150 + '\n' + 'b' * 130
    issues = rule.analyze(content, '/test/long.js')
    assert len(issues) >= 1
    print('  ✅ LongLineRule passed')


def test_empty_block():
    """Test detection of empty blocks."""
    rule = EmptyBlockRule()
    content = 'if (false) {}\nfunction test() {}'
    issues = rule.analyze(content, '/test/empty.js')
    assert len(issues) >= 1
    print('  ✅ EmptyBlockRule passed')


def test_magic_number():
    """Test detection of magic numbers."""
    rule = MagicNumberRule()
    content = 'const timeout = 86400;\nconst max = 100;\nconst port = 3000;'
    issues = rule.analyze(content, '/test/config.js')
    assert len(issues) == 1  # 86400 should trigger, 100 and 3000 are exceptions
    print('  ✅ MagicNumberRule passed')


def test_keyboard_navigation():
    """Test detection of missing keyboard support on clickable divs."""
    rule = KeyboardNavigationRule()
    content = '<div className="btn" onClick={handleClick}>Click me</div>'
    issues = rule.analyze(content, '/test/Button.tsx')
    assert len(issues) == 1
    print('  ✅ KeyboardNavigationRule passed')


def test_rule_registry():
    """Test that all rules are registered."""
    total = RuleRegistry.count()
    assert total >= 30, f"Expected at least 30 rules, got {total}"
    print(f'  ✅ RuleRegistry passed ({total} rules registered)')

    # Test category filtering
    perf_rules = RuleRegistry.get_by_category('Performance')
    assert len(perf_rules) >= 5

    sec_rules = RuleRegistry.get_by_category('Security')
    assert len(sec_rules) >= 5

    # Test framework filtering
    react_rules = RuleRegistry.get_by_framework('react')
    assert len(react_rules) >= 10


def run_all_tests():
    """Run all tests."""
    print('\n🧪 Running CodePulse Tests...\n')

    tests = [
        test_large_component_rule,
        test_console_log_rule,
        test_dangerously_set_innerhtml,
        test_eval_usage,
        test_innerhtml,
        test_missing_alt_text,
        test_missing_key,
        test_index_as_key,
        test_any_type,
        test_bundle_size_hint,
        test_hardcoded_secret,
        test_no_http,
        test_deep_nesting,
        test_long_line,
        test_empty_block,
        test_magic_number,
        test_keyboard_navigation,
        test_rule_registry,
    ]

    passed = 0
    failed = 0

    for test in tests:
        try:
            test()
            passed += 1
        except Exception as e:
            print(f'  ❌ {test.__name__} FAILED: {e}')
            failed += 1

    print(f'\n📊 Results: {passed} passed, {failed} failed, {passed + failed} total')
    return failed == 0


if __name__ == '__main__':
    success = run_all_tests()
    sys.exit(0 if success else 1)
