---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# SharedBrain P0 Layer Isolation Violations 修复计划

> **生成时间**: 2026-03-26
> **优先级**: P0 (Critical)
> **预计工作量**: 2-3天
> **用户决策**: Facade模式 + 全部修复

---

## Context

**问题**: SharedBrain存在14项P0级别的层隔离违规，违反7-Chakra微内核架构的层级依赖规则：
```
organs/D-* (L2) → Z-Microkernel (L1) → Z-Core (L0) → Z-Spore (SSOT)
```

**修复策略**: Facade模式 — 在Z-Microkernel层创建interfaces/目录，重新导出nucleus.interfaces的类型，保持层级边界清晰。

**目标**: 修复所有14项违规 + BaseMembrane重复 + 添加CI防护

---

## 问题清单汇总

| 层级 | 违规数 | 描述 |
|------|--------|------|
| L0 (Z-Spore) | 1 | 从 nucleus.interfaces 导入 _TRACE_CONTEXT 和 IOrgan |
| L1 (Z-Microkernel) | 11 | 11个文件导入 IOrgan/AgentCard/MessageEnvelope 等 |
| L2 (Organs) | 2 | D-Immunity, D-Memory 直接导入 nucleus.interfaces |
| **合计** | **14** | |

**BaseMembrane重复**: 3处 (interfaces/ 别名, Z-Spore/ 实体, demo/ 演示)

---

## 执行计划

### Phase 1: Day 1 — 基础设施搭建

| 任务 | 描述 | 文件 |
|------|------|------|
| 1.1 | 创建 `nucleus/Z-Microkernel/interfaces/` 目录 | 新建 |
| 1.2 | 创建 `i_organ.py` facade模块 | `nucleus/Z-Microkernel/interfaces/i_organ.py` |
| 1.3 | 创建 `i_security.py` facade模块 | `nucleus/Z-Microkernel/interfaces/i_security.py` |
| 1.4 | 创建 `synapse_types.py` facade模块 | `nucleus/Z-Microkernel/interfaces/synapse_types.py` |
| 1.5 | 创建 `__init__.py` 入口 | `nucleus/Z-Microkernel/interfaces/__init__.py` |
| 1.6 | 移动 `_TRACE_CONTEXT` 到Z-Spore | `nucleus/Z-Spore/membrane/context.py` |

### Phase 2: Day 2 — Z-Microkernel层修复 (11项)

| 任务 | 文件 | 变更 |
|------|------|------|
| 2.1 | `utilities/output_reshaper.py` | `from nucleus.interfaces` → `from nucleus.Z_Microkernel.interfaces` |
| 2.2 | `syscall/security_manager.py` | 同上 |
| 2.3 | `orchestrator/lifecycle/health_monitor.py` | 同上 |
| 2.4 | `gateways/uri_router.py` | 同上 |
| 2.5 | `syscall/sovereign_shield.py` | 同上 |
| 2.6 | `infrastructure/config/config_loader.py` | 同上 |
| 2.7 | `infrastructure/monitoring/metabolic_monitor.py` | 同上 |
| 2.8 | `infrastructure/monitoring/system_logger.py` | 同上 |
| 2.9 | `mesh/bus/domain_bus_client.py` | 同上 |
| 2.10 | `infrastructure/monitoring/metrics_collector.py` | 同上 |
| 2.11 | `organs/meta_protocol/worker.py` | 同上 (synapse_types) |

### Phase 3: Day 3 — Z-Spore + Organs层修复 + CI

| 任务 | 描述 | 文件 |
|------|------|------|
| 3.1 | 修复 Z-Spore 导入 | `nucleus/Z-Spore/init/base_membrane.py` |
| 3.2 | 修复 D-Immunity 导入 | `organs/D-Immunity/organs/immunity_guard.py` |
| 3.3 | 修复 D-Memory 导入 | `organs/D-Memory/organs/output_reshaper.py` |
| 3.4 | BaseMembrane统一 | 清理 interfaces/ 别名定义 |
| 3.5 | 添加 import-linter CI | `.github/workflows/import-lint.yml` |
| 3.6 | 添加 pre-commit hook | `.pre-commit-config.yaml` |

---

## 关键文件清单

### 需要新建 (7个)

```
nucleus/Z-Microkernel/interfaces/
├── __init__.py
├── i_organ.py          # re-export IOrgan from nucleus.interfaces
├── i_security.py       # re-export ISecurity from nucleus.interfaces
└── synapse_types.py    # re-export AgentCard, MessageEnvelope, etc.

nucleus/Z-Spore/
├── interfaces/         # 新目录
│   └── __init__.py
└── membrane/
    └── context.py     # _TRACE_CONTEXT 移至此
```

### 需要修改 (16个)

```
nucleus/Z-Spore/init/base_membrane.py           # 修复导入
nucleus/Z-Microkernel/utilities/output_reshaper.py
nucleus/Z-Microkernel/syscall/security_manager.py
nucleus/Z-Microkernel/orchestrator/lifecycle/health_monitor.py
nucleus/Z-Microkernel/gateways/uri_router.py
nucleus/Z-Microkernel/syscall/sovereign_shield.py
nucleus/Z-Microkernel/infrastructure/config/config_loader.py
nucleus/Z-Microkernel/infrastructure/monitoring/metabolic_monitor.py
nucleus/Z-Microkernel/infrastructure/monitoring/system_logger.py
nucleus/Z-Microkernel/mesh/bus/domain_bus_client.py
nucleus/Z-Microkernel/infrastructure/monitoring/metrics_collector.py
nucleus/Z-Microkernel/organs/meta_protocol/worker.py
organs/D-Immunity/organs/immunity_guard.py
organs/D-Memory/organs/output_reshaper.py
nucleus/interfaces/base_membrane.py             # 标记deprecated
.github/workflows/import-lint.yml              # 新建CI
.pre-commit-config.yaml                        # 新建hook
```

---

## 验证方案

### Step 1: 导入检查
```bash
# 检查是否还有直接导入
rg "from nucleus\.interfaces import" nucleus/Z-Spore/ nucleus/Z-Microkernel/ organs/
```

### Step 2: Layer隔离检查
```bash
# 安装并运行 import-linter
pip install import-linter
importlinter
```

### Step 3: 单元测试
```bash
python -m pytest tests/unit/ -v --tb=short -x
```

### Step 4: 类型检查
```bash
python -m mypy nucleus/ organs/ --strict
```

### Step 5: 集成测试
```bash
python -m pytest tests/integration/ -v --tb=short
```

---

## 风险与缓解

| 风险 | 影响 | 缓解 |
|------|------|------|
| 循环导入 | 构建失败 | 使用 TYPE_CHECKING 分离 |
| 测试回归 | 功能破坏 | 每阶段运行测试 |
| CI工具配置 | 无法阻止未来违规 | 添加 pre-commit 检查 |
| BaseMembrane别名清理 | 向后兼容 | 保留别名但标记deprecated |

---

## 预期结果

1. **14项层隔离违规全部修复**
2. **BaseMembrane重复定义统一**
3. **CI import-linter 阻止未来违规**
4. **架构层级边界清晰可维护**

---

**执行命令预览**:
```bash
# 阶段验证
rg "from nucleus\.interfaces import" nucleus/

# 测试
python -m pytest tests/unit/ -k "layer" -v
```
