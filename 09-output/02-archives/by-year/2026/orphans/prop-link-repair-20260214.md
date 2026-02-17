---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 09-output/INDEX.md
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: L4
Constraint: REQUIRED
Author: '@Worker-Trae'
Context: '`08-infrastructure/01-hive/` (INB-Trae-004) / `06-context/01-rfc/active/rfc--synapse--protocol-v1-20260212.md`'
Date: '2026-02-14'
Type: Knowledge
---
## 0. 形式化摘要 ≝

```
Doc ≝ {Intent, Structure, Constraints}
∀d ∈ Doc: consistent(d) ∧ verifiable(d)
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。



# PROP: Broken Link Repair Mechanism (断链修复长效机制)

> **Status**: RFC (Request for Comments)
> **Date**: 2026-02-14
> **Author**: @Worker-Trae
> **Context**: `08-infrastructure/01-hive/` (INB-Trae-004) / `06-context/01-rfc/active/rfc--synapse--protocol-v1-20260212.md`

## 1. 摘要 (Summary)

本提案旨在建立一套**分层防御体系**，以系统性解决 SharedBrain 中日益严重的"断链"（Broken Links）问题（当前断链率高达 44.2%）。

我们将通过 **"事前防御 (Pre-commit)"**、**"事中验证 (CI/CD)"** 和 **"事后修复 (Nightly Patrol)"** 三道防线，实现从"手动救火"到"自动免疫"的转变。

## 2. 问题陈述 (Problem Statement)

- **现状**: RFC Synapse Protocol M-2 数据显示，Phase 0 阶段的断链率高达 **44.2%**。
- **痛点**:
    - 手动检查耗时耗力，且容易遗漏。
    - 随着文档数量增加，熵增不可避免。
    - 缺乏强制约束，新产生的断链无法被及时拦截。

## 3. 解决方案 (Proposed Solution)

建立三层防御机制：

### Layer 1: 本地防御 (Prevention) — Git Pre-commit Hook

在代码提交前拦截明显的死链。

- **工具**: `Scripts/Hooks/pre-commit`
- **机制**:
    - 开发者执行 `git commit` 时触发。
    - 运行 `synapse_scan.py --staged-only` (需开发此功能)。
    - 如果发现 **High Severity** (如文件不存在) 的错误，阻止提交。
    - 允许通过 `--no-verify` 强制绕过（针对紧急情况）。

### Layer 2: 持续验证 (Validation) — CI/CD Pipeline

在代码合并或推送到远程时进行全量检查。

- **工具**: GitHub Actions / GitLab CI
- **机制**:
    - 触发条件: `push` to `main`, `pull_request`。
    - 运行 `synapse_scan.py --all --report-format=json`。
    - 生成健康度报告，并作为构建产物归档。
    - 如果健康度低于阈值 (e.g. 95%)，标记构建失败。

### Layer 3: 自动修复 (Remediation) — Nightly Patrol Agent

利用 Ralph Loop 技术进行异步的深度修复。

- **工具**: `Scripts/Ralph/nightly-patrol.sh` (基于 Ralph Loop)
- **机制**:
    - **时间**: 每日凌晨 (e.g. 02:00)。
    - **流程**:
        1. 运行 `synapse_scan.py` 生成错误报告。
        2. 将错误报告拆分为小任务 (Chunking)。
        3. 启动 **Ralph Loop**，调用 AI Agent (Claude/Trae) 针对每个错误尝试修复（搜索正确路径、修正拼写、更新锚点）。
        4. 自动提交修复 (Commit Message: `fix(docs): auto-repair broken links`).
    - **安全**: 仅限在沙箱环境中运行，限制 Token 消耗上限。

## 4. 实施细节 (Implementation Details)

### 4.1 工具增强 (`synapse_scan.py`)

需要增强现有脚本以支持：
- `--staged-only`: 仅检查 Git 暂存区的文件。
- `--fix`: 尝试自动修复简单错误（如路径大小写不匹配）。
- `--output json`: 输出结构化数据供 CI/CD 使用。

### 4.2 钩子脚本 (`.git/hooks/pre-commit`)

```bash
#!/bin/bash
# SharedBrain Pre-commit Hook
echo "🧠 Synapse Doctor is checking your links..."
python3 Scripts/synapse_scan.py --staged-only
if [ $? -ne 0 ]; then
    echo "❌ Broken links detected! Fix them or use --no-verify."
    exit 1
fi
```

### 4.3 巡逻脚本 (`Scripts/Ralph/nightly-patrol.sh`)

```bash
#!/bin/bash
# Nightly Patrol using Ralph Loop
REPORT="Reports/nightly_broken_links.json"
python3 Scripts/synapse_scan.py --output json > $REPORT

# Ralph Loop logic here...
# cat $REPORT | jq ... | while read error; do ...
```

## 5. 推广计划 (Rollout Plan)

- **Phase 1 (Week 2)**: 开发并部署 `pre-commit` 钩子，增强 `synapse_scan.py`。
- **Phase 2 (Week 3)**: 配置 CI/CD 流水线 (如有远程仓库)。
- **Phase 3 (Month 2)**: 试点 Ralph Loop 自动修复 Agent。

## 6. 预期成果

- **短期**: 阻止新的死链进入主干。
- **中期**: 将断链率从 44.2% 降低至 < 5%。
- **长期**: 实现"零维护"的文档健康管理。
