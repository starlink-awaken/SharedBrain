---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# Governance Cockpit Demo Site Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 将治理驾驶舱的 snapshot / html / bundle 能力收束成 docs 内置 demo site 和同构 CLI 导出产物。

**Architecture:** 继续复用 `bos governance cockpit` 的现有 snapshot 真值源，不新增第二套 dashboard 协议。通过 CLI 导出层和 docs 消费层对齐信息架构，把 showcase、bundle、runbook、用户指南和测试守门统一起来。

**Tech Stack:** Python 3.13, click/argparse CLI, static HTML, pytest, ruff

---

### Task 1: 固定 showcase 页面入口

**Files:**
- Modify: `/Volumes/Work/Workspace/SharedBrain/docs/30-user-guides/README.md`
- Modify: `/Volumes/Work/Workspace/SharedBrain/docs/30-user-guides/AGENTS.md`
- Modify: `/Volumes/Work/Workspace/SharedBrain/docs/30-user-guides/36-governance-cockpit-demo.md`
- Test: `/Volumes/Work/Workspace/SharedBrain/tests/unit/test_hive_sovereignty_docs.py`

**Step 1: Write the failing test**

在 `test_hive_sovereignty_docs.py` 里增加断言，要求：

- `README.md` 链接 `37-governance-cockpit-demo-showcase.html`
- `docs/30-user-guides/AGENTS.md` 路由该文件
- `36-governance-cockpit-demo.md` 提到 showcase 页面

**Step 2: Run test to verify it fails**

Run:

```bash
python3 -m pytest /Volumes/Work/Workspace/SharedBrain/tests/unit/test_hive_sovereignty_docs.py -q --override-ini="addopts="
```

Expected:

- 新增断言失败

**Step 3: Write minimal implementation**

修改 3 份 docs 文件，把 showcase 页面作为正式入口接入。

**Step 4: Run test to verify it passes**

Run the same pytest command and confirm green.

### Task 2: 固定 showcase 内容守门

**Files:**
- Modify: `/Volumes/Work/Workspace/SharedBrain/tests/unit/test_hive_sovereignty_docs.py`
- Existing asset: `/Volumes/Work/Workspace/SharedBrain/docs/30-user-guides/37-governance-cockpit-demo-showcase.html`

**Step 1: Write the failing test**

新增断言，要求 showcase 页面必须包含：

- 页面标题
- 单 task HTML 示例命令
- bundle 示例命令
- 指向 `36-governance-cockpit-demo.md` 的链接

**Step 2: Run test to verify it fails**

Run:

```bash
python3 -m pytest /Volumes/Work/Workspace/SharedBrain/tests/unit/test_hive_sovereignty_docs.py -q --override-ini="addopts=" -k showcase
```

Expected:

- showcase 断言失败

**Step 3: Write minimal implementation**

若 showcase 页面缺少任一关键块，则最小补齐；若已存在，则只保留测试变更。

**Step 4: Run test to verify it passes**

Re-run the focused pytest command and confirm green.

### Task 3: 固定 snapshot/bundle 使用文档

**Files:**
- Modify: `/Volumes/Work/Workspace/SharedBrain/docs/40-operations/hive-sovereignty-runbook.md`
- Modify: `/Volumes/Work/Workspace/SharedBrain/tests/unit/test_hive_sovereignty_docs.py`

**Step 1: Write the failing test**

增加 runbook 守门，要求 runbook 明确提到：

- `--snapshot`
- `--snapshot --html`
- `--bundle-dir`
- 多 task bundle

**Step 2: Run test to verify it fails**

Run:

```bash
python3 -m pytest /Volumes/Work/Workspace/SharedBrain/tests/unit/test_hive_sovereignty_docs.py -q --override-ini="addopts=" -k runbook
```

Expected:

- 缺失项导致失败

**Step 3: Write minimal implementation**

在 runbook 中补齐 demo site / bundle 的运维演示说明。

**Step 4: Run test to verify it passes**

Re-run the focused runbook test and confirm green.

### Task 4: 固定 bundle 信息架构

**Files:**
- Modify: `/Volumes/Work/Workspace/SharedBrain/bin/bos_cli/governance.py`
- Test: `/Volumes/Work/Workspace/SharedBrain/tests/unit/bin/test_governance_audit_results.py`

**Step 1: Write the failing test**

为 bundle index / snapshot html 渲染补测试，要求：

- 多 task index 按风险分组
- 首页包含 summary header
- task page 保持 hero/signals/actions 结构

**Step 2: Run test to verify it fails**

Run:

```bash
python3 -m pytest /Volumes/Work/Workspace/SharedBrain/tests/unit/bin/test_governance_audit_results.py -q --override-ini="addopts=" -k "bundle or snapshot or cockpit"
```

Expected:

- 新增结构断言失败

**Step 3: Write minimal implementation**

只在现有 `_render_snapshot_cockpit_html` 和 `_render_snapshot_bundle_index` 周围做最小收束，避免另起第二套渲染器。

**Step 4: Run test to verify it passes**

Re-run the focused tests and confirm green.

### Task 5: 固定可分享导出体验

**Files:**
- Modify: `/Volumes/Work/Workspace/SharedBrain/bin/bos_cli/governance.py`
- Test: `/Volumes/Work/Workspace/SharedBrain/tests/unit/bin/test_governance_audit_results.py`

**Step 1: Write the failing test**

增加对下面行为的断言：

- `--snapshot --html --output ...` 落盘后有明确提示
- `--bundle-dir ...` 生成后有明确提示

**Step 2: Run test to verify it fails**

Run the relevant pytest subset and confirm failure.

**Step 3: Write minimal implementation**

最小调整 CLI success message，保持人类可读。

**Step 4: Run test to verify it passes**

Re-run focused tests and confirm green.

### Task 6: 全量验证与收口

**Files:**
- Verify only

**Step 1: Run targeted tests**

```bash
python3 -m pytest /Volumes/Work/Workspace/SharedBrain/tests/unit/test_hive_sovereignty_docs.py /Volumes/Work/Workspace/SharedBrain/tests/unit/bin/test_governance_audit_results.py -q --override-ini="addopts="
```

Expected:

- All pass

**Step 2: Run lint**

```bash
ruff check /Volumes/Work/Workspace/SharedBrain/bin/bos_cli/governance.py /Volumes/Work/Workspace/SharedBrain/tests/unit/bin/test_governance_audit_results.py /Volumes/Work/Workspace/SharedBrain/tests/unit/test_hive_sovereignty_docs.py
```

Expected:

- All checks passed

**Step 3: Validate AGENTS**

```bash
python3 /Volumes/Work/Workspace/SharedBrain/organs/D-Logos/organs/context_compiler.py --validate /Volumes/Work/Workspace/SharedBrain/nucleus/AGENTS.md
```

Expected:

- valid (0 warnings)

**Step 4: Document final usage**

确认以下入口都能互相引导：

- `docs/30-user-guides/README.md`
- `docs/30-user-guides/36-governance-cockpit-demo.md`
- `docs/30-user-guides/37-governance-cockpit-demo-showcase.html`
- `docs/40-operations/hive-sovereignty-runbook.md`

