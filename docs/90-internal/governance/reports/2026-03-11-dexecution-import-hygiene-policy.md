---
Authority: docs/AGENTS.md
---

---
Version: 1.0.0
---

---
Status: ACTIVE
---

---
Type: Unknown
---

---
Owner: '@Unassigned'
---

---
Version: 1.0.0
---

---
Type: Report
Status: ACTIVE
Layer: L4
Summary: D-Execution import hygiene policy and enforcement mechanism for runtime and test modules.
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



# D-Execution 导入卫生治理规则

## 目标

把 `D-Execution` 从“路径注入 + 裸模块导入 + fallback 兼容泥潭”收敛到可验证、可持续、可回归防守的导入体系。

## 强制规则

1. 运行时代码禁止新增 `sys.path.insert(...)` 和 `sys.path.append(...)`。
2. 测试代码禁止通过裸模块导入运行时代码。
3. 运行时代码优先使用 canonical package import：
   - `organs.D_Execution...`
   - `organs.D_Memory...`
   - `organs.D_Economy...`
   - `nucleus.Z_Microkernel...`
   - `nucleus.Z_Spore...`
4. 仅在明确需要 `_constraint_check` 契约时使用 `Z_Spore` 版 `BaseMembrane`。
5. 所有新收敛过的测试文件必须纳入回归护栏测试，防止后续把 `sys.path` 黑魔法加回来。

## 禁止模式

- `sys.path.insert`
- `sys.path.append`
- `from agent_orchestrator import ...`
- `from execution_scheduler import ...`
- `from hatcher import ...`
- `from result_aggregator import ...`
- `from spore_registry import ...`
- `from swarm_result_collector import ...`
- `from consensus_monitor import ...`
- `from base_membrane import ...`

## 最低验证要求

每次修改 `D-Execution` 运行时入口、调度器、编排器、桥接层、或对应测试壳时，至少执行：

```bash
python3 -m pytest tests/unit/organs/D-Execution/test_runtime_import_hygiene.py -q --override-ini="addopts=" --tb=no
python3 -m pytest tests/unit/organs/D-Execution/test_import_hygiene_guardrails.py -q --override-ini="addopts=" --tb=no
ruff check organs/D-Execution tests/unit/organs/D-Execution tests/integration
```

## 责任划分

- 运行时代码收敛：优先修复真实导入链和资源生命周期问题
- 测试壳收敛：清除 `sys.path` 注入、裸导入、错误 patch target
- 治理守门：把已经清理过的文件加入 guardrail 测试

## 退出标准

- `D-Execution` 运行时代码不再依赖顶层路径注入
- 已收敛测试文件全部受 guardrail 测试保护
- 新增改动不得提升导入债存量
