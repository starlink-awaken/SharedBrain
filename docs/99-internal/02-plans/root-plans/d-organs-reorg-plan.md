---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# D-*/organs 架构重组详细计划 (v2)

## Context

扫描发现 9 个 D-* 目录存在严重扁平结构问题。基于详细审查，发现原计划存在关键数据错误和遗漏。

**审查发现的问题:**
- 原 import 数量低估 60%（实际 812 处跨目录 import）
- P0 优先级有问题（应按风险而非文件数排序）
- 缺少 __getattr__ 迁移策略
- .pyi stub 文件未纳入处理
- 外部消费者影响未评估（296 文件）

---

## 实际数据（已验证）

| 目录 | .py 文件 | .pyi stub | 总根文件 | 现有子目录 | 跨目录 import |
|------|---------|-----------|---------|-----------|--------------|
| D_Monitoring | 27 | 0 | 27 | 1 | ~5 |
| D_Excretion | 21 | 0 | 21 | 5 | ~10 |
| D_Economy | 28 | 25 | 53 | 6 | ~15 |
| D_Logos | 32 | 0 | 32 | 5 | ~20 |
| D_Gateway | 49 | 0 | 49 | 6 | ~50 |
| D_Genesis | 54 | 0 | 54 | 7 | ~30 |
| D_Immunity | 50 | 0 | 50 | 9 | ~25 |
| D_Memory | 70 | 40 | 110 | 8 | ~80 |
| D_Execution | 92 | 62 | 154 | 10 | ~200 |
| **总计** | **423** | **127** | **550** | **57** | **~435** |

---

## 执行原则

1. **每目录独立 git worktree** - 隔离执行，避免污染主分支
2. **__getattr__ 模式 → 显式 import** - 参考 D_Governance（无懒加载）
3. **底层先移** - 被依赖的文件先迁移
4. **批量更新 import** - 使用脚本处理跨目录 import
5. **.pyi 跟随 .py** - stub 文件与源文件同移

---

## 执行顺序（按风险排序）

### Phase 0: 准备工作（所有目录通用）

**必须完成:**
- [ ] 提取每个目录的 `__getattr__` 映射表
- [ ] 统计每个目录的跨目录 import 数量
- [ ] 识别外部消费者（其他 D-* 目录的 import）
- [ ] 建立每目录的 import 测试脚本

**参考模式（D_Governance 已完成）:**
```python
# 原来 __getattr__ 懒加载
from .governance.user_veto import UserVeto  # 需更新

# 改为显式导出（无 __getattr__）
from .governance.review.user_veto import UserVeto
```

---

### Phase 1: D_Excretion (21 .py, 0 .pyi) - 最低风险
**跨目录 import**: ~10 处
**执行顺序:**
1. `gc/` (被依赖最多)
2. `distillation/`
3. `archiving/`
4. `lifecycle/`

**注意:** gc/ 内部增量 GC 依赖 GC 引擎，按依赖顺序迁移

---

### Phase 2: D_Logos (32 .py, 0 .pyi)
**跨目录 import**: ~20 处
**执行顺序:**
1. `core/` (被依赖)
2. `validation/` (内部互依赖，小心处理)
3. `scanning/`
4. `generation/`
5. `requirements/`
6. `evolution/`

**注意:** validation/ 内 5 个 meta_validate 文件互相导入

---

### Phase 3: D_Economy (28 .py, 25 .pyi)
**跨目录 import**: ~15 处
**注意:** `nectar_market.py` 和 `market/nectar_market.py` 重名需合并

**执行顺序:**
1. `ledger/` (底层)
2. `markets/`
3. `reward/`
4. `distribution/`
5. `governance/`
6. `metabolism/`

---

### Phase 4: D_Monitoring (27 .py, 0 .pyi)
**跨目录 import**: ~5 处
**执行顺序:**
1. `alert_engines/`
2. `alerting/`
3. `exporters/`
4. `slos/`
5. `tracing/`
6. `topology/`
7. `dashboards/`

**注意:** dashboard_v2/ 整体移入 dashboards/

---

### Phase 5: D_Gateway (49 .py, 0 .pyi)
**跨目录 import**: ~50 处
**高风险:** federation/ 和 p2p/ 互相依赖

**执行顺序:**
1. `discovery/` (底层)
2. `interfaces/`
3. `p2p/` (先移，被 federation 依赖)
4. `api/`
5. `auth/`
6. `transport/`
7. `security/`
8. `federation/` (后移，依赖 p2p)
9. `mcp/`
10. `extensions/`
11. `docs/docs/knowledge/`

---

### Phase 6: D_Immunity (50 .py, 0 .pyi)
**跨目录 import**: ~25 处
**注意:** `quantum_safe_crypto.py` 950行，建议优先拆分或标记

**执行顺序:**
1. `security/` (底层)
2. `rbac/`
3. `auth/`
4. `audit/`
5. `compliance/`
6. `healing/`
7. `runtime/`
8. `isolation/`

---

### Phase 7: D_Genesis (54 .py, 0 .pyi)
**跨目录 import**: ~30 处

**执行顺序:**
1. `core/`
2. `genome/`
3. `evolution/`
4. `archetype/`
5. `mutation/`
6. `healing/`
7. `learning/`
8. `lifecycle/`
9. `cognitive/`
10. `docs/docs/knowledge/`

---

### Phase 8: D_Memory (70 .py, 40 .pyi)
**跨目录 import**: ~80 处
**高风险:** fact_graph 是核心依赖节点

**执行顺序:**
1. `fact_graph/` (核心，被最多模块依赖)
2. `indexing/`
3. `session/`
4. `role/`
5. `docs/docs/knowledge/`
6. `learning/`
7. `memory/`
8. `harvest/`
9. `quality/`
10. `lifecycle/`

**注意:** .pyi stub 需跟随 .py 同移

---

### Phase 9: D_Execution (92 .py, 62 .pyi) ⚠️最后处理
**跨目录 import**: ~200 处
**最高风险:** 循环依赖最多

**执行顺序:**
1. `synapse/` (底层，被广泛依赖)
2. `workers/`
3. `task_management/`
4. `capability/`
5. `api_clients/`
6. `security/`
7. `resource/`
8. `storage/`
9. `planning/`
10. `orchestration/`
11. `intent/`
12. `governance/`
13. `context/`

**__getattr__ 特别注意:**
- D_Execution 有 9 个懒加载入口
- `SessionSync` 从 `D_Continuity` 懒加载，需更新跨域引用
- 参考 D_Governance 模式：全部改为显式 import

---

## 关键风险与缓解

| 风险 | 缓解策略 |
|------|----------|
| __getattr__ 懒加载 | 建立映射表，批量替换为显式 import |
| 循环依赖 | 按依赖顺序迁移（底层先移） |
| 跨目录 import | 迁移后使用脚本批量更新 |
| .pyi stub 文件 | 与 .py 源文件同移 |
| 外部消费者断裂 | 建立跨目录 import 依赖图，优先迁移被依赖最多的模块 |
| 迁移后 import 404 | 每阶段完成后运行 import 测试脚本 |

---

## 验证检查清单

### 每阶段必须通过:
```bash
# 1. import 测试
python -c "from organs.D_X import *"

# 2. 关键类 import
python -c "from organs.D_X.organs.module import KeyClass"

# 3. pytest（如有测试）
pytest organs/D_X/tests/ -q
```

### 最终验证:
- [ ] 所有 .py 文件移入子目录（根目录无 .py）
- [ ] 所有 .pyi stub 文件同步移动
- [ ] 所有 __getattr__ 替换为显式 import
- [ ] 所有跨目录 import 已更新
- [ ] __all__ 导出列表完整
- [ ] AGENTS.md 路由表已更新（如有）

---

## 迁移模式参考（D_Governance）

```python
# 1. 创建子目录 __init__.py
# organs/D_X/organs/governance/core/__init__.py
"""Core governance engine."""
from __future__ import annotations

from .governance_engine import (
    GovernanceEngine,
    GovernancePolicy,
    ConflictResolution,
)

__all__ = [
    "GovernanceEngine",
    "GovernancePolicy",
    "ConflictResolution",
]

# 2. 更新父级 __init__.py
# organs/D_X/organs/__init__.py
from .governance.core.governance_engine import GovernanceEngine

# 3. 删除所有 __getattr__ 懒加载
# 使用显式 import 替代
```

---

## Rollback 策略

```bash
# 如果某阶段失败
git worktree remove worktree-D_X
git branch -D reorg/D_X
# 主分支未受影响，继续下一个目录
```
