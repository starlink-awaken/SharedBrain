---
Type: Documentation
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for path-fix-summary.md'
Tags:
- auto-metadata
Authority: docs/AGENTS.md
---

## 0. 形式化摘要 ≝

```logic
Document(Name) :
    Define(Goal)    : [待补充 - 一句话描述文档目标]
    Define(Scope)   : [待补充 - 适用范围]
□ (Success_Criteria)
Constraint: "[!!]" (关键约束)
```

## 🤖 AI Semantic Context

> **AI 指引**: [待补充 - AI 应如何理解和使用此文档]
>
> **使用时机**:
> 1. [场景 1 - 待补充]
> 2. [场景 2 - 待补充]
>
> **禁止行为**:
> - [禁止事项 1 - 待补充]



# 路径修复总结

## 修复日期
2026-03-02

## 问题描述
代码中使用相对路径时，缺少 `organs/` 或 `nucleus/` 前缀，导致在项目根目录创建了错误的目录结构。

例如：
- 错误路径：`D-Economy/data/ACT-metabolic.db`
- 正确路径：`organs/D-Economy/data/ACT-metabolic.db`

## 修复范围

### 1. 数据库路径修复

#### D-Economy (能量账本)
- `nucleus/Z-Spore/archetypes/organs/energy_ledger.py`
  - 默认路径：`D-Economy/data/ACT-metabolic.db` → `organs/D-Economy/data/ACT-metabolic.db`
- `organs/D-Economy/organs/energy_ledger.py`
  - 默认路径：`D-Economy/data/ACT-metabolic.db` → `organs/D-Economy/data/ACT-metabolic.db`
  - 税率表路径：`D-Economy/data/eu_cost_table.json` → `organs/D-Economy/data/eu_cost_table.json`

#### D-Memory (记忆系统)
- `nucleus/Z-Spore/archetypes/organs/holo_memory.py`
  - 默认路径：`D-Memory/data/ACT-memory.db` → `organs/D-Memory/data/ACT-memory.db`
- `organs/D-Memory/organs/holo_memory.py`
  - 默认路径：`D-Memory/data/ACT-memory.db` → `organs/D-Memory/data/ACT-memory.db`

#### D-Immunity (免疫系统)
- `nucleus/Z-Spore/archetypes/organs/immunity_guard.py`
  - 审计日志：`D-Immunity/data/audit_log.db` → `organs/D-Immunity/data/audit_log.db`
  - 隔离区：`D-Immunity/data/quarantine/` → `organs/D-Immunity/data/quarantine/`
- `organs/D-Immunity/organs/immunity_guard.py`
  - 审计日志：`D-Immunity/data/audit_log.db` → `organs/D-Immunity/data/audit_log.db`
  - 隔离区：`D-Immunity/data/quarantine/` → `organs/D-Immunity/data/quarantine/`
- `nucleus/Z-Spore/init/base_membrane.py`
  - 威胁数据库：`D-Immunity/data/threats.db` → `organs/D-Immunity/data/threats.db`
- `nucleus/Z-Microkernel/organs/base_membrane.py`
  - 威胁数据库：`D-Immunity/data/threats.db` → `organs/D-Immunity/data/threats.db`

#### D-Execution (执行系统)
- `nucleus/Z-Spore/archetypes/organs/execution_scheduler.py`
  - 任务数据库：`D-Execution/data/task_state.db` → `organs/D-Execution/data/task_state.db`
  - 沙盒目录：`D-Execution/data/sandboxes/` → `organs/D-Execution/data/sandboxes/`
- `organs/D-Execution/organs/execution_scheduler.py`
  - 任务数据库：`D-Execution/data/task_state.db` → `organs/D-Execution/data/task_state.db`
  - 沙盒目录：`D-Execution/data/sandboxes/` → `organs/D-Execution/data/sandboxes/`

### 2. 环境变量配置修复

#### nucleus/Z-Core/ACT-env.yaml
修复所有路径，添加正确的前缀：
```yaml
PATHS:
    CORE_GENOME: "nucleus/Z-Core/L0-Genome/rules"
    CORE_INTENT: "nucleus/Z-Core/L1-Intent/rules"
    CORE_LAW: "nucleus/Z-Core/L2-Law/rules"
    KERNEL_ORGANS: "nucleus/Z-Microkernel/organs"
    MEMORY_DB: "organs/D-Memory/data/ACT-memory.db"
    ECONOMY_DB: "organs/D-Economy/data/ACT-metabolic.db"
    INBOX_DIR: "organs/D-Memory/data/ACT-inbox"
```

### 3. sys.path 路径修复

#### D-Economy 相关
- `nucleus/Z-Spore/archetypes/organs/membrane_gateway.py`
- `nucleus/Z-Spore/engine/membrane_gateway.py`
- `nucleus/Z-Microkernel/organs/membrane_gateway.py`
- `nucleus/Z-Spore/engine/a2a_protocol.py`
- `nucleus/Z-Microkernel/organs/a2a_protocol.py`
- `nucleus/Z-Spore/archetypes/organs/immunity_guard.py`
- `organs/D-Immunity/organs/immunity_guard.py`

所有 `D-Economy/organs` → `organs/D-Economy/organs`

#### Z-Microkernel 相关
修复了 30+ 个文件中的 `Z-Microkernel/organs` → `nucleus/Z-Microkernel/organs`

包括：
- `nucleus/Z-Spore/engine/capability_registry.py`
- `nucleus/Z-Spore/engine/a2a_protocol.py`
- `nucleus/Z-Spore/engine/primordial_toolkit.py`
- `nucleus/Z-Spore/archetypes/organs/*.py` (多个文件)
- `nucleus/Z-Microkernel/organs/*.py` (多个文件)
- `organs/D-*/organs/*.py` (多个域的文件)

#### D-Execution 相关
- `nucleus/Z-Microkernel/organs/uri_router.py`
- `organs/D-Execution/tests/unit/*.py` (所有测试文件)
- `organs/D-Execution/organs/execution_coordinator.py`
- `organs/D-Execution/organs/tool_dispatcher.py`

所有 `D-Execution/organs` → `organs/D-Execution/organs`

#### D-Genesis 相关
- `nucleus/Z-Spore/archetypes/life/grand_cycle.py`
- `nucleus/Z-Spore/engine/life_compiler.py`
- `organs/D-*/organs/main_controller.py` (多个域)

所有 `D-Genesis/organs` → `organs/D-Genesis/organs`

### 4. Bootloader 路径修复

#### nucleus/Z-Spore/init/bootloader.py
```python
subsystem_organs = [
    "nucleus/Z-Microkernel/organs",
    "organs/D-Genesis/organs",
    "organs/D-Immunity/organs",
    "organs/D-Memory/organs",
    "organs/D-Economy/organs",
    "organs/D-Execution/organs",
    "organs/D-Excretion/organs"
]
```

#### nucleus/Z-Microkernel/organs/bootloader.py
同上

### 5. 其他路径修复

- `organs/D-Excretion/organs/distiller_daemon.py`
- `nucleus/Z-Microkernel/organs/universal_worker.py`
- 所有 `main_controller.py` 文件中的 `_auto_ignite()` 函数

## 修复统计

- 修复文件总数：50+ 个
- 涉及的域：
  - nucleus/Z-Core (环境配置)
  - nucleus/Z-Microkernel (微内核)
  - nucleus/Z-Spore (孢子引擎)
  - organs/D-Economy (经济系统)
  - organs/D-Memory (记忆系统)
  - organs/D-Immunity (免疫系统)
  - organs/D-Execution (执行系统)
  - organs/D-Genesis (创世系统)
  - organs/D-Excretion (排泄系统)

## 路径规范

### 正确的路径格式

1. **Nucleus 层（核心）**
   - `nucleus/Z-Core/...`
   - `nucleus/Z-Microkernel/...`
   - `nucleus/Z-Spore/...`

2. **Organs 层（器官）**
   - `organs/D-Economy/...`
   - `organs/D-Memory/...`
   - `organs/D-Immunity/...`
   - `organs/D-Execution/...`
   - `organs/D-Genesis/...`
   - `organs/D-Excretion/...`

### 数据目录规范

- 所有数据文件应存放在：`organs/D-*/data/`
- 例如：
  - `organs/D-Economy/data/ACT-metabolic.db`
  - `organs/D-Memory/data/ACT-memory.db`
  - `organs/D-Immunity/data/audit_log.db`
  - `organs/D-Execution/data/task_state.db`

## 后续建议

1. **清理错误目录**
   - 删除项目根目录下错误创建的 `D-Economy/`、`D-Memory/` 等目录
   - 确保所有数据文件都在正确的 `organs/D-*/data/` 目录下

2. **验证修复**
   - 运行系统，确认数据库文件在正确位置创建
   - 检查日志，确认没有路径相关的错误

3. **代码审查**
   - 建议对所有新代码进行路径规范检查
   - 确保使用环境变量 `BOS_ROOT` 作为基准路径
   - 避免硬编码相对路径

4. **文档更新**
   - 更新开发文档，明确路径规范
   - 在代码审查清单中添加路径检查项

## 注意事项

1. 所有路径修复都保持了代码的功能不变
2. 修复后的路径符合项目的分形架构设计
3. 环境变量配置已同步更新
4. 测试文件的路径也已相应修复

## 验证清单

- [ ] 删除错误的根目录下的 D-* 目录
- [ ] 确认 `organs/D-Economy/data/ACT-metabolic.db` 正确创建
- [ ] 确认 `organs/D-Memory/data/ACT-memory.db` 正确创建
- [ ] 确认 `organs/D-Immunity/data/audit_log.db` 正确创建
- [ ] 确认 `organs/D-Execution/data/task_state.db` 正确创建
- [ ] 运行测试套件，确认所有测试通过
- [ ] 检查系统日志，确认无路径错误

---

修复完成时间：2026-03-02
修复人：克里斯 (Chris) - 架构师
