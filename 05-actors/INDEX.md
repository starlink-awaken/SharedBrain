---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 05-actors/INDEX.md
Updated: '2026-02-14'
Created: '2026-02-15'
Layer: L3
Constraint: REQUIRED
Type: Knowledge
---
## 0. 形式化摘要 ≝

```
Index ≝ { ... }
```


# 🎯 L3 角色层索引 (L3 Actors Index)


---

## 形式化摘要 ≝

```
L3_Actors : Layer ⊂ Being
内涵  ≝ {Role, Agent, Task, Interaction}
外延  ≝ {l | l ∈ Layer ∧ l = L3 ∧ executes(l, System)}
公理  ≝
    (L3-1) ∀r ∈ Role: implements(r, SoulInterface) ∧ bounded(r, L0) ⊢ Being
    (L3-2) ∀a ∈ Agent: logs_in(a, Role) ∧ follows(a, Protocol) ⊢ Cognition
    (L3-3) ∀t ∈ Task: assigned_to(t, Role) ∧ tracks(t, Lifecycle) ⊢ Dynamics
    (L3-4) □(role_clarity ∧ execution_efficiency)
    (L3-5) evolves(L3_Actors) ∧ ¬(L3_Actors == fixed_endpoint) [per MV-1]
    (L3-6) has_metric(L3_Actors) ∧ has_standard(L3_Actors)     [per MV-2]
    (L3-7) bounded_by(L0) ∧ ¬violates_ethics(L3_Actors)        [per MV-3]
前置  ⊣ {L0: GovernanceLaw, L1: Strategy, L2: SoulInterface, Meta-Vision (L-2)}
衍化  ⊢ {L4: Execution, L4: Output}
约束  🟢 FLEXIBLE — 角色层需保持灵活性以适应变化
```

---

## 约束层级 🟢 FLEXIBLE

> **本文件约束**: 🟢 FLEXIBLE — 灵活执行
>
> L3 角色层是系统的执行主体，需在 L0/L1/L2 的框架下保持灵活性。

---

## L3 架构概览

### 1.1 层级关系

```
L2 宪法层 (⚠️ REQUIRED)
    ↓ 实例化
L3 角色层 (🟢 FLEXIBLE)
    ↓ 执行
L4 执行层 (🔵 OPTIONAL)
```

### 1.2 核心组件

| 组件 | 位置 | 功能 | L-1 维度 |
|:---|:---|:---|:---|
| **Board** | `01-board/` | 决策核心 | Constraint + Ethics |
| **Executives** | `02-executives/` | 执行核心 | Will + Cognition |
| **Workers** | `03-workers/` | 劳动力 | Fabrication |
| **Tasks** | `04-tasks/` | 任务流 | Dynamics |

### 1.3 负责人

| 角色 | 职责 |
|:---|:---|
| @GM | 角色生命周期管理 |
| @Worker-Kiro | 任务调度与协调 |

---

## L0 映射

### 2.1 GovernanceLaw 映射

| 治理公理 | L3 映射 |
|:---|:---|
| GL-1 权力分立 | Board 角色分工 |
| GL-2 位先于人 | Role 与 Agent 分离 |
| GL-3 权责等价 | PROFILE 职责定义 |
| GL-5 能力择优 | Worker 调度机制 |

### 2.2 META_RULES 映射

| 元规则 | L3 映射 |
|:---|:---|
| Rule-R | 任务资源预算 |
| Rule-T | 任务交付时间 |
| Rule-I | 任务优先级 |

---

## L1 映射

### 3.1 Strategy 映射

| 战略 | L3 映射 |
|:---|:---|
| 记忆驱动 | 角色需维护 Memory |
| 增量演化 | 角色能力迭代 |
| 用户中心 | 任务以用户价值为导向 |

---

## L-1 Theory 映射

### 4.1 Memory System

> per L-1_Philosophy/Theory/memory_system.md

| 记忆组件 | L3 映射 |
|:---|:---|
| **Watch** | 角色行为日志 |
| **Index** | 角色知识库 |
| **Search** | 角色能力检索 |
| **Compact** | 任务归档 |

---

## L3 文件清单

| `01-board/*/profile.md` | 🔄 待重构 | 董事会角色定义 |
| `02-executives/*/profile.md` | 🔄 待重构 | 高管角色定义 |
| `03-workers/@worker-*.md` | 🔄 待重构 | Worker 角色定义 (除 Antigravity) |
| `03-workers/README.md` | ✅ | Worker 标准 (v4.0) |
| `04-tasks/global-todo.md` | ✅ | 全局任务看板 |

---

*最后更新: 2026-02-15*
*推演执行: @Worker-Antigravity*
*依据: L0 + L1 + L2 (SoulInterface v4.0)*
