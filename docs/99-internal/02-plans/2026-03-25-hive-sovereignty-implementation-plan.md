---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# Hive Sovereignty Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 将蜂巢数字生命蓝图拆解为可持续执行的 Program 与 Phase 任务，先完成协议收束、文档治理与现状兼容，再逐步进入对象模型与运行时治理落地。

**Architecture:** 先做文档与协议层收束，再做接口层和元数据层升级，最后才进入运行时编排与治理闭环。避免一开始大规模重构现有器官实现，优先建立统一语言、权威源和阶段门禁。

**Tech Stack:** Markdown、Python、现有 `SOUL/PRD/RFC/ADR/Implementation Track` 文档体系、`nucleus/interfaces`、`organs/D-*`、pytest、ruff

---

### Task 1: 冻结蓝图权威源

**Files:**
- Create: `docs/plans/2026-03-25-hive-sovereignty-blueprint-design.md`
- Create: `docs/archive/root_cleanup_20260428/MEMORY/WORK/20260325-hive-sovereignty-blueprint/README.md`
- Modify: `docs/10-strategy/11-product-requirements.md`

**Step 1: Write the failing test**

定义一个文档一致性检查测试，验证：

- 蓝图文件存在
- 恢复记忆文件存在
- PRD 至少一次引用 “附身模式 / 群体模式 / 驾驶舱模式 / 主权” 中的关键术语

**Step 2: Run test to verify it fails**

Run: `python3 -m pytest tests/unit/test_hive_blueprint_docs.py -q --override-ini="addopts="`

Expected: 因测试文件不存在或文档未落盘而失败

**Step 3: Write minimal implementation**

- 新建蓝图文档
- 新建恢复记忆文档
- 在 PRD 或架构索引中加入蓝图引用

**Step 4: Run test to verify it passes**

Run: `python3 -m pytest tests/unit/test_hive_blueprint_docs.py -q --override-ini="addopts="`

Expected: PASS

**Step 5: Commit**

```bash
git add docs/plans/2026-03-25-hive-sovereignty-blueprint-design.md \
  docs/archive/root_cleanup_20260428/MEMORY/WORK/20260325-hive-sovereignty-blueprint/README.md \
  docs/10-strategy/11-product-requirements.md \
  tests/unit/test_hive_blueprint_docs.py
git commit -m "docs: add hive sovereignty blueprint baseline"
```

### Task 2: 定义 Node Identity Contract

**Files:**
- Create: `docs/20-architecture/protocols/node-identity-contract.md`
- Modify: `nucleus/interfaces/worker_context.py`
- Modify: `nucleus/interfaces/possession.py`
- Test: `tests/unit/nucleus/test_node_identity_contract.py`

**Step 1: Write the failing test**

测试 `WorkerContext` 和 `PossessionSession` 都能映射到统一 identity surface：

- `node_id`
- `role_id`
- `owner_id`
- `session_id`
- `run_mode`
- `risk_tier`

**Step 2: Run test to verify it fails**

Run: `python3 -m pytest tests/unit/nucleus/test_node_identity_contract.py -q --override-ini="addopts="`

Expected: 缺字段或 contract helper 不存在

**Step 3: Write minimal implementation**

- 在接口层先增加兼容字段或 adapter
- 不立即大改所有调用方
- 文档中定义 contract 作为权威源

**Step 4: Run test to verify it passes**

Run: `python3 -m pytest tests/unit/nucleus/test_node_identity_contract.py -q --override-ini="addopts="`

Expected: PASS

**Step 5: Commit**

```bash
git add docs/20-architecture/protocols/node-identity-contract.md \
  nucleus/interfaces/worker_context.py \
  nucleus/interfaces/possession.py \
  tests/unit/nucleus/test_node_identity_contract.py
git commit -m "feat(protocol): add node identity contract"
```

### Task 3: 定义 Sovereignty & Possession Contract v2

**Files:**
- Create: `docs/20-architecture/protocols/sovereignty-possession-contract.md`
- Modify: `organs/D-Gateway/organs/possession_manager.py`
- Test: `tests/unit/organs/D-Gateway/test_possession_manager.py`

**Step 1: Write the failing test**

新增测试覆盖：

- 单宿主附身仍受支持
- 驾驶舱模式元数据存在
- possession context 可包含 `owner_id`、`parent_node_id`、`governance_scope`

**Step 2: Run test to verify it fails**

Run: `python3 -m pytest tests/unit/organs/D-Gateway/test_possession_manager.py -q --override-ini="addopts="`

Expected: 新字段缺失或行为未定义

**Step 3: Write minimal implementation**

- 先补文档
- 再在 `role_context()` 或相关 session metadata 中补齐兼容结构

**Step 4: Run test to verify it passes**

Run: `python3 -m pytest tests/unit/organs/D-Gateway/test_possession_manager.py -q --override-ini="addopts="`

Expected: PASS

**Step 5: Commit**

```bash
git add docs/20-architecture/protocols/sovereignty-possession-contract.md \
  organs/D-Gateway/organs/possession_manager.py \
  tests/unit/organs/D-Gateway/test_possession_manager.py
git commit -m "feat(protocol): add sovereignty possession contract"
```

### Task 4: 定义 Memory Mount Contract

**Files:**
- Create: `docs/20-architecture/protocols/memory-mount-contract.md`
- Modify: `organs/D-Memory/organs/memory_manager.py`
- Modify: `organs/D-Memory/organs/role_memory_manager.py`
- Modify: `organs/D_KnowledgeIntegration/services/context_injector.py`
- Test: `tests/unit/organs/D-Memory/test_memory_mount_contract.py`

**Step 1: Write the failing test**

测试统一 mount schema：

- root/shared/domain/federated/runtime 五类 mount
- 视图模式而不是全量复制
- 注入器支持 mount metadata

**Step 2: Run test to verify it fails**

Run: `python3 -m pytest tests/unit/organs/D-Memory/test_memory_mount_contract.py -q --override-ini="addopts="`

Expected: mount schema 不存在

**Step 3: Write minimal implementation**

- 新增 schema / adapter / helper
- 不重做存储引擎
- 把现有 memory 层映射到 mount contract

**Step 4: Run test to verify it passes**

Run: `python3 -m pytest tests/unit/organs/D-Memory/test_memory_mount_contract.py -q --override-ini="addopts="`

Expected: PASS

**Step 5: Commit**

```bash
git add docs/20-architecture/protocols/memory-mount-contract.md \
  organs/D-Memory/organs/memory_manager.py \
  organs/D-Memory/organs/role_memory_manager.py \
  organs/D_KnowledgeIntegration/services/context_injector.py \
  tests/unit/organs/D-Memory/test_memory_mount_contract.py
git commit -m "feat(memory): add memory mount contract"
```

### Task 5: 定义 Role / Skill / Tool Assembly Contract

**Files:**
- Create: `docs/20-architecture/protocols/assembly-contract.md`
- Modify: `nucleus/interfaces/role_registry.py`
- Modify: `organs/D-Memory/organs/role_profile.py`
- Modify: `config/roles/laowang.yaml`
- Test: `tests/unit/organs/D-Memory/test_role_profile.py`

**Step 1: Write the failing test**

测试角色装配支持：

- identity
- personality
- permissions
- capabilities
- mounts
- governance metadata

**Step 2: Run test to verify it fails**

Run: `python3 -m pytest tests/unit/organs/D-Memory/test_role_profile.py -q --override-ini="addopts="`

Expected: registry/profile 无法统一解析新的 assembly 结构

**Step 3: Write minimal implementation**

- 先补装配 contract
- 为 `RoleRegistry` 增加兼容解析，不破坏旧格式
- 把 `laowang.yaml` 作为第一个数字分身模板样例

**Step 4: Run test to verify it passes**

Run: `python3 -m pytest tests/unit/organs/D-Memory/test_role_profile.py -q --override-ini="addopts="`

Expected: PASS

**Step 5: Commit**

```bash
git add docs/20-architecture/protocols/assembly-contract.md \
  nucleus/interfaces/role_registry.py \
  organs/D-Memory/organs/role_profile.py \
  config/roles/laowang.yaml \
  tests/unit/organs/D-Memory/test_role_profile.py
git commit -m "feat(role): add assembly contract compatibility"
```

### Task 6: 定义 Collective Runtime Contract

**Files:**
- Create: `docs/20-architecture/protocols/collective-runtime-contract.md`
- Modify: `nucleus/interfaces/worker_context.py`
- Modify: `organs/D-Execution/organs/extension_interface.py`
- Modify: `organs/D-Execution/organs/extension_manager.py`
- Modify: `nucleus/Z-Microkernel/organs/domain_capability_catalog.py`
- Test: `tests/unit/organs/D-Execution/test_collective_runtime_contract.py`

**Step 1: Write the failing test**

测试 collective runtime metadata：

- `owner_id`
- `parent_node_id`
- `run_mode`
- `risk_tier`
- `tool_permissions`
- `memory_mounts`

**Step 2: Run test to verify it fails**

Run: `python3 -m pytest tests/unit/organs/D-Execution/test_collective_runtime_contract.py -q --override-ini="addopts="`

Expected: 元数据字段不存在或 catalog 无法表达

**Step 3: Write minimal implementation**

- 扩 worker context
- 扩 extension manifest / record metadata
- 扩 capability catalog 记录能力治理字段

**Step 4: Run test to verify it passes**

Run: `python3 -m pytest tests/unit/organs/D-Execution/test_collective_runtime_contract.py -q --override-ini="addopts="`

Expected: PASS

**Step 5: Commit**

```bash
git add docs/20-architecture/protocols/collective-runtime-contract.md \
  nucleus/interfaces/worker_context.py \
  organs/D-Execution/organs/extension_interface.py \
  organs/D-Execution/organs/extension_manager.py \
  nucleus/Z-Microkernel/organs/domain_capability_catalog.py \
  tests/unit/organs/D-Execution/test_collective_runtime_contract.py
git commit -m "feat(runtime): add collective runtime contract"
```

### Task 7: 建立治理与 phase gate 机制

**Files:**
- Create: `docs/90-internal/governance/rfc/RFC-hive-governance-operating-model.md`
- Create: `docs/25-implementation/active/20260325-hive-sovereignty-program/README.md`
- Create: `docs/25-implementation/active/20260325-hive-sovereignty-program/tasks.md`
- Test: `tests/unit/test_hive_governance_docs.py`

**Step 1: Write the failing test**

测试以下治理文档存在并包含关键章节：

- 职责矩阵
- phase gate
- review cadence
- track ownership

**Step 2: Run test to verify it fails**

Run: `python3 -m pytest tests/unit/test_hive_governance_docs.py -q --override-ini="addopts="`

Expected: 文档不存在

**Step 3: Write minimal implementation**

- 新建 governance operating model
- 新建 active program 入口
- 新建任务清单

**Step 4: Run test to verify it passes**

Run: `python3 -m pytest tests/unit/test_hive_governance_docs.py -q --override-ini="addopts="`

Expected: PASS

**Step 5: Commit**

```bash
git add docs/90-internal/governance/rfc/RFC-hive-governance-operating-model.md \
  docs/25-implementation/active/20260325-hive-sovereignty-program/README.md \
  docs/25-implementation/active/20260325-hive-sovereignty-program/tasks.md \
  tests/unit/test_hive_governance_docs.py
git commit -m "docs(governance): add hive operating model"
```

### Task 8: 做第一轮现状兼容实现

**Files:**
- Modify: `nucleus/interfaces/worker_context.py`
- Modify: `nucleus/interfaces/possession.py`
- Modify: `nucleus/interfaces/role_registry.py`
- Modify: `organs/D-Gateway/organs/possession_manager.py`
- Modify: `organs/D-Memory/organs/role_profile.py`
- Modify: `organs/D-Execution/organs/extension_interface.py`
- Modify: `nucleus/Z-Microkernel/organs/domain_capability_catalog.py`
- Test: 相关单测集合

**Step 1: Write the failing test**

把前面 contract 测试汇总为一个兼容回归集。

**Step 2: Run test to verify it fails**

Run: `python3 -m pytest tests/unit/nucleus/test_node_identity_contract.py tests/unit/organs/D-Gateway/test_possession_manager.py tests/unit/organs/D-Memory/test_memory_mount_contract.py tests/unit/organs/D-Execution/test_collective_runtime_contract.py -q --override-ini="addopts="`

Expected: 至少一项失败

**Step 3: Write minimal implementation**

- 只做兼容性增量
- 禁止一次性重构整条运行链

**Step 4: Run test to verify it passes**

Run: 同上

Expected: PASS

**Step 5: Commit**

```bash
git add nucleus/interfaces/worker_context.py \
  nucleus/interfaces/possession.py \
  nucleus/interfaces/role_registry.py \
  organs/D-Gateway/organs/possession_manager.py \
  organs/D-Memory/organs/role_profile.py \
  organs/D-Execution/organs/extension_interface.py \
  nucleus/Z-Microkernel/organs/domain_capability_catalog.py
git commit -m "feat(hive): add compatibility contracts"
```

### Task 9: 运营与验证基线

**Files:**
- Create: `docs/40-operations/hive-sovereignty-runbook.md`
- Create: `tests/unit/test_hive_runbook_docs.py`
- Modify: `README.md`

**Step 1: Write the failing test**

验证 runbook 包含：

- 启动顺序
- 降级策略
- 冻结/回收策略
- 蓝图入口

**Step 2: Run test to verify it fails**

Run: `python3 -m pytest tests/unit/test_hive_runbook_docs.py -q --override-ini="addopts="`

Expected: 文档不存在

**Step 3: Write minimal implementation**

- 建立运维手册
- README 加蓝图入口

**Step 4: Run test to verify it passes**

Run: `python3 -m pytest tests/unit/test_hive_runbook_docs.py -q --override-ini="addopts="`

Expected: PASS

**Step 5: Commit**

```bash
git add docs/40-operations/hive-sovereignty-runbook.md \
  tests/unit/test_hive_runbook_docs.py \
  README.md
git commit -m "docs(ops): add hive sovereignty runbook"
```

### Task 10: 第一轮 program review

**Files:**
- Create: `docs/90-internal/governance/reports/2026-03-25-hive-program-review.md`
- Modify: `docs/25-implementation/active/20260325-hive-sovereignty-program/tasks.md`

**Step 1: Write the failing test**

这一步可以不写自动化测试，转为 review checklist。

**Step 2: Run review checklist**

检查：

- 蓝图是否与 PRD/架构/active program 一致
- contract 是否已有兼容实现
- 运维文档是否存在
- 角色/附身/worker/extension 是否纳入统一语言

**Step 3: Write minimal implementation**

- 输出第一轮 review 报告
- 更新 program tasks 状态

**Step 4: Run verification**

Run:

```bash
python3 -m pytest tests/unit/ -q --timeout=60 --override-ini="addopts=" --continue-on-collection-errors --tb=no
ruff check . 2>&1 | grep -v E902
python3 bin/metadata_audit.py --strict
```

Expected: 核心检查通过或明确记录剩余风险

**Step 5: Commit**

```bash
git add docs/90-internal/governance/reports/2026-03-25-hive-program-review.md \
  docs/25-implementation/active/20260325-hive-sovereignty-program/tasks.md
git commit -m "docs(review): checkpoint hive sovereignty program"
```

