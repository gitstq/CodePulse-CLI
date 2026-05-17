<div align="center">

# 💓 CodePulse

**Lightweight Frontend Code Health Diagnosis Engine**
**轻量级前端代码健康诊断引擎**

[![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-success.svg)]()
[![37 Rules](https://img.shields.io/badge/Diagnostic_Rules-37-orange.svg)]()
[![Cross-Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey.svg)]()

[English](#english) · [简体中文](#简体中文) · [繁體中文](#繁體中文)

</div>

---

<a id="english"></a>

## 🎉 About CodePulse

**CodePulse** is a lightweight, zero-dependency CLI tool that scans your frontend codebase and outputs a **0-100 health score** with actionable diagnostic suggestions. Inspired by the growing need for automated code quality detection in the AI coding era.

### 🔥 Why CodePulse?

With AI coding agents (Claude Code, Cursor, Codex, etc.) generating massive amounts of frontend code, **code quality is declining rapidly**. CodePulse provides an instant health check to catch issues early — before they reach production.

### ✨ Key Differentiators

- 🚀 **Zero Dependencies** — Pure Python 3.8+, no npm/pip packages needed
- 🎯 **Multi-Framework** — Supports React, Vue, Svelte, HTML, and generic JS/TS
- 📊 **37 Built-in Rules** — Covering Security, Performance, Accessibility, Best Practices, and Code Quality
- 🎨 **Beautiful Terminal Output** — Color-coded, structured, easy to read
- 📄 **Multiple Output Formats** — Terminal, JSON, and standalone HTML reports
- ⚡ **Fast Scanning** — Efficient file walking with smart ignore patterns
- 🔧 **Framework Auto-Detection** — Automatically detects React/Vue/Svelte projects

---

## ✨ Core Features

| Category | Rules | Description |
|----------|-------|-------------|
| 🔒 **Security** | 6 | XSS detection, eval usage, hardcoded secrets, HTTP URLs |
| ⚡ **Performance** | 6 | Large components, console.log, inline styles, heavy imports |
| ♿ **Accessibility** | 6 | Missing alt text, form labels, ARIA attributes, keyboard nav |
| 📋 **Best Practices** | 10 | TypeScript any, missing keys, unused imports, error boundaries |
| 🧹 **Code Quality** | 9 | Complex functions, deep nesting, magic numbers, dead code |

---

## 🚀 Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/gitstq/CodePulse.git
cd CodePulse

# Install (optional, for global command)
pip install -e .
```

### Basic Usage

```bash
# Scan current directory
codepulse

# Scan a specific directory
codepulse /path/to/your/project

# Output JSON format
codepulse --json /path/to/project

# Generate HTML report
codepulse --html /path/to/project > report.html

# Only show health score
codepulse --score /path/to/project

# Verbose output with file details
codepulse --verbose /path/to/project

# Force framework detection
codepulse --framework react /path/to/project

# List all diagnostic rules
codepulse --rules
```

### Without Installation

```bash
# Run directly from source
cd CodePulse
PYTHONPATH=src python -m codepulse /path/to/project
```

---

## 📖 Detailed Usage Guide

### Command Line Options

| Option | Short | Description |
|--------|-------|-------------|
| `--json` | `-j` | Output results in JSON format |
| `--html` | `-H` | Output results as standalone HTML report |
| `--score` | `-s` | Only output the health score (0-100) |
| `--rules` | `-r` | List all available diagnostic rules |
| `--verbose` | `-v` | Show verbose output with file-level details |
| `--no-color` | | Disable colored terminal output |
| `--ignore` | | Comma-separated glob patterns to ignore |
| `--framework` | | Force framework (react/vue/svelte/html/auto) |
| `--version` | `-V` | Show version info |
| `--help` | `-h` | Show help message |

### CI/CD Integration

```yaml
# GitHub Actions example
- name: Code Health Check
  run: |
    pip install -e .
    codepulse --json src > codepulse-report.json
    SCORE=$(codepulse --score src)
    echo "Health Score: $SCORE"
    # Fail if score below threshold
    if [ "$SCORE" -lt 60 ]; then
      echo "Code health score too low!"
      exit 1
    fi
```

### Pre-commit Hook

```bash
# .git/hooks/pre-commit
#!/bin/bash
SCORE=$(codepulse --score .)
if [ "$SCORE" -lt 60 ]; then
  echo "❌ Code health score is $SCORE (minimum: 60). Fix issues before committing."
  exit 1
fi
echo "✅ Code health score: $SCORE"
```

---

## 💡 Design Philosophy & Roadmap

### Design Principles

1. **Zero Dependencies** — Works out of the box with Python 3.8+, no external packages
2. **Fast & Lightweight** — Efficient scanning with smart file filtering
3. **Actionable Output** — Every issue comes with a fix suggestion
4. **Framework Aware** — Rules adapt based on detected framework

### Roadmap

- [ ] 🔄 **Watch Mode** — Auto-scan on file changes
- [ ] 📊 **Historical Tracking** — Track health score over time
- [ ] 🔌 **Plugin System** — Custom rule support
- [ ] 🌐 **VS Code Extension** — In-editor diagnostics
- [ ] 📱 **GitHub Action** — Official CI/CD integration
- [ ] 🤖 **AI Fix Suggestions** — LLM-powered auto-fix recommendations
- [ ] 📦 **NPM Package** — JavaScript/TypeScript native version

---

## 📦 Build & Installation

### From Source

```bash
git clone https://github.com/gitstq/CodePulse.git
cd CodePulse
pip install -e .
```

### Requirements

- Python 3.8 or higher
- No external dependencies required

### Running Tests

```bash
python tests/test_rules.py
```

---

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. 🍴 Fork the repository
2. 🌿 Create a feature branch (`git checkout -b feature/amazing-rule`)
3. 💻 Add your rule in `src/codepulse/rules/`
4. ✅ Add tests in `tests/`
5. 📝 Update documentation
6. 🚀 Submit a Pull Request

### Adding a Custom Rule

```python
# src/codepulse/rules/my_custom_rule.py
from .base_rule import BaseRule
from ..models import Severity

class MyCustomRule(BaseRule):
    id = 'custom-my-rule'
    name = 'My Custom Rule'
    description = 'Description of what this rule checks'
    severity = Severity.WARNING
    category = 'Code Quality'
    frameworks = ['all']

    def analyze(self, content, filepath, **kwargs):
        issues = []
        # Your analysis logic here
        return issues
```

---

## 📄 License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.

---

<div align="center">

**Made with 💓 by CodePulse Team**

</div>

---

<a id="简体中文"></a>

## 🎉 项目介绍

**CodePulse** 是一款轻量级、零依赖的命令行工具，能够扫描你的前端代码库并输出 **0-100 健康评分** 以及可操作的诊断建议。

### 🔥 为什么需要 CodePulse？

随着 AI 编码代理（Claude Code、Cursor、Codex 等）生成大量前端代码，**代码质量正在急剧下降**。CodePulse 提供即时的健康检查，在问题到达生产环境之前及早发现。

### ✨ 核心亮点

- 🚀 **零依赖** — 纯 Python 3.8+ 实现，无需安装任何第三方包
- 🎯 **多框架支持** — 支持 React、Vue、Svelte、HTML 及通用 JS/TS 项目
- 📊 **37 条内置规则** — 覆盖安全、性能、无障碍、最佳实践、代码质量五大维度
- 🎨 **精美终端输出** — 彩色编码、结构化展示、一目了然
- 📄 **多格式输出** — 终端、JSON、独立 HTML 报告
- ⚡ **快速扫描** — 智能文件过滤，高效遍历
- 🔧 **框架自动检测** — 自动识别 React/Vue/Svelte 项目

---

## ✨ 核心特性

| 分类 | 规则数 | 说明 |
|------|--------|------|
| 🔒 **安全** | 6 | XSS 检测、eval 使用、硬编码密钥、HTTP URL |
| ⚡ **性能** | 6 | 大组件、console.log、内联样式、重型依赖 |
| ♿ **无障碍** | 6 | 缺失 alt 文本、表单标签、ARIA 属性、键盘导航 |
| 📋 **最佳实践** | 10 | TypeScript any、缺失 key、未使用导入、错误边界 |
| 🧹 **代码质量** | 9 | 复杂函数、深层嵌套、魔法数字、死代码 |

---

## 🚀 快速开始

### 安装

```bash
# 克隆仓库
git clone https://github.com/gitstq/CodePulse.git
cd CodePulse

# 安装（可选，用于全局命令）
pip install -e .
```

### 基本用法

```bash
# 扫描当前目录
codepulse

# 扫描指定目录
codepulse /path/to/your/project

# 输出 JSON 格式
codepulse --json /path/to/project

# 生成 HTML 报告
codepulse --html /path/to/project > report.html

# 仅输出健康评分
codepulse --score /path/to/project

# 详细输出（含文件级信息）
codepulse --verbose /path/to/project

# 强制指定框架
codepulse --framework react /path/to/project

# 查看所有诊断规则
codepulse --rules
```

### 免安装运行

```bash
# 直接从源码运行
cd CodePulse
PYTHONPATH=src python -m codepulse /path/to/project
```

---

## 📖 详细使用指南

### 命令行选项

| 选项 | 简写 | 说明 |
|------|------|------|
| `--json` | `-j` | 以 JSON 格式输出结果 |
| `--html` | `-H` | 输出独立 HTML 报告 |
| `--score` | `-s` | 仅输出健康评分（0-100） |
| `--rules` | `-r` | 列出所有可用诊断规则 |
| `--verbose` | `-v` | 显示详细文件级信息 |
| `--no-color` | | 禁用彩色终端输出 |
| `--ignore` | | 逗号分隔的忽略模式 |
| `--framework` | | 强制指定框架（react/vue/svelte/html/auto） |
| `--version` | `-V` | 显示版本信息 |
| `--help` | `-h` | 显示帮助信息 |

### CI/CD 集成

```yaml
# GitHub Actions 示例
- name: 代码健康检查
  run: |
    pip install -e .
    codepulse --json src > codepulse-report.json
    SCORE=$(codepulse --score src)
    echo "健康评分: $SCORE"
    if [ "$SCORE" -lt 60 ]; then
      echo "代码健康评分过低！"
      exit 1
    fi
```

---

## 💡 设计思路与迭代规划

### 设计理念

1. **零依赖** — 开箱即用，仅需 Python 3.8+
2. **快速轻量** — 智能文件过滤，高效扫描
3. **可操作输出** — 每个问题都附带修复建议
4. **框架感知** — 根据检测到的框架自适应规则

### 迭代规划

- [ ] 🔄 **监听模式** — 文件变更时自动扫描
- [ ] 📊 **历史追踪** — 追踪健康评分变化趋势
- [ ] 🔌 **插件系统** — 支持自定义规则
- [ ] 🌐 **VS Code 扩展** — 编辑器内诊断
- [ ] 📱 **GitHub Action** — 官方 CI/CD 集成
- [ ] 🤖 **AI 修复建议** — 基于 LLM 的自动修复推荐

---

## 📦 打包与安装

```bash
git clone https://github.com/gitstq/CodePulse.git
cd CodePulse
pip install -e .
```

### 环境要求

- Python 3.8 或更高版本
- 无需任何外部依赖

### 运行测试

```bash
python tests/test_rules.py
```

---

## 🤝 贡献指南

欢迎贡献！请遵循以下步骤：

1. 🍴 Fork 本仓库
2. 🌿 创建功能分支（`git checkout -b feature/amazing-rule`）
3. 💻 在 `src/codepulse/rules/` 中添加规则
4. ✅ 在 `tests/` 中添加测试
5. 📝 更新文档
6. 🚀 提交 Pull Request

---

## 📄 开源协议

本项目基于 MIT 协议开源。详见 [LICENSE](LICENSE) 文件。

---

<a id="繁體中文"></a>

## 🎉 專案介紹

**CodePulse** 是一款輕量級、零依賴的命令列工具，能夠掃描你的前端程式碼庫並輸出 **0-100 健康評分** 以及可操作的診斷建議。

### 🔥 為什麼需要 CodePulse？

隨著 AI 編碼代理（Claude Code、Cursor、Codex 等）生成大量前端程式碼，**程式碼品質正在急劇下降**。CodePulse 提供即時的健康檢查，在問題到達正式環境之前及早發現。

### ✨ 核心亮點

- 🚀 **零依賴** — 純 Python 3.8+ 實現，無需安裝任何第三方套件
- 🎯 **多框架支援** — 支援 React、Vue、Svelte、HTML 及通用 JS/TS 專案
- 📊 **37 條內建規則** — 涵蓋安全、效能、無障礙、最佳實踐、程式碼品質五大維度
- 🎨 **精美終端輸出** — 彩色編碼、結構化展示、一目了然
- 📄 **多格式輸出** — 終端、JSON、獨立 HTML 報告
- ⚡ **快速掃描** — 智慧檔案過濾，高效遍歷
- 🔧 **框架自動偵測** — 自動識別 React/Vue/Svelte 專案

---

## ✨ 核心特性

| 分類 | 規則數 | 說明 |
|------|--------|------|
| 🔒 **安全** | 6 | XSS 偵測、eval 使用、硬編碼密鑰、HTTP URL |
| ⚡ **效能** | 6 | 大型元件、console.log、內聯樣式、重型依賴 |
| ♿ **無障礙** | 6 | 缺失 alt 文字、表單標籤、ARIA 屬性、鍵盤導航 |
| 📋 **最佳實踐** | 10 | TypeScript any、缺失 key、未使用匯入、錯誤邊界 |
| 🧹 **程式碼品質** | 9 | 複雜函式、深層巢狀、魔法數字、死程式碼 |

---

## 🚀 快速開始

### 安裝

```bash
# 克隆倉庫
git clone https://github.com/gitstq/CodePulse.git
cd CodePulse

# 安裝（可選，用於全域命令）
pip install -e .
```

### 基本用法

```bash
# 掃描當前目錄
codepulse

# 掃描指定目錄
codepulse /path/to/your/project

# 輸出 JSON 格式
codepulse --json /path/to/project

# 生成 HTML 報告
codepulse --html /path/to/project > report.html

# 僅輸出健康評分
codepulse --score /path/to/project

# 詳細輸出（含檔案級資訊）
codepulse --verbose /path/to/project

# 強制指定框架
codepulse --framework react /path/to/project

# 查看所有診斷規則
codepulse --rules
```

### 免安裝運行

```bash
# 直接從原始碼運行
cd CodePulse
PYTHONPATH=src python -m codepulse /path/to/project
```

---

## 📖 詳細使用指南

### 命令列選項

| 選項 | 簡寫 | 說明 |
|------|------|------|
| `--json` | `-j` | 以 JSON 格式輸出結果 |
| `--html` | `-H` | 輸出獨立 HTML 報告 |
| `--score` | `-s` | 僅輸出健康評分（0-100） |
| `--rules` | `-r` | 列出所有可用診斷規則 |
| `--verbose` | `-v` | 顯示詳細檔案級資訊 |
| `--no-color` | | 停用彩色終端輸出 |
| `--ignore` | | 逗號分隔的忽略模式 |
| `--framework` | | 強制指定框架（react/vue/svelte/html/auto） |
| `--version` | `-V` | 顯示版本資訊 |
| `--help` | `-h` | 顯示說明資訊 |

### CI/CD 整合

```yaml
# GitHub Actions 範例
- name: 程式碼健康檢查
  run: |
    pip install -e .
    codepulse --json src > codepulse-report.json
    SCORE=$(codepulse --score src)
    echo "健康評分: $SCORE"
    if [ "$SCORE" -lt 60 ]; then
      echo "程式碼健康評分過低！"
      exit 1
    fi
```

---

## 💡 設計思路與迭代規劃

### 設計理念

1. **零依賴** — 開箱即用，僅需 Python 3.8+
2. **快速輕量** — 智慧檔案過濾，高效掃描
3. **可操作輸出** — 每個問題都附帶修復建議
4. **框架感知** — 根據偵測到的框架自適應規則

### 迭代規劃

- [ ] 🔄 **監聽模式** — 檔案變更時自動掃描
- [ ] 📊 **歷史追蹤** — 追蹤健康評分變化趨勢
- [ ] 🔌 **外掛系統** — 支援自訂規則
- [ ] 🌐 **VS Code 擴充功能** — 編輯器內診斷
- [ ] 📱 **GitHub Action** — 官方 CI/CD 整合
- [ ] 🤖 **AI 修復建議** — 基於 LLM 的自動修復推薦

---

## 📦 打包與安裝

```bash
git clone https://github.com/gitstq/CodePulse.git
cd CodePulse
pip install -e .
```

### 環境需求

- Python 3.8 或更高版本
- 無需任何外部依賴

### 執行測試

```bash
python tests/test_rules.py
```

---

## 🤝 貢獻指南

歡迎貢獻！請遵循以下步驟：

1. 🍴 Fork 此倉庫
2. 🌿 建立功能分支（`git checkout -b feature/amazing-rule`）
3. 💻 在 `src/codepulse/rules/` 中新增規則
4. ✅ 在 `tests/` 中新增測試
5. 📝 更新文件
6. 🚀 提交 Pull Request

---

## 📄 開源協議

本專案基於 MIT 協議開源。詳見 [LICENSE](LICENSE) 檔案。
