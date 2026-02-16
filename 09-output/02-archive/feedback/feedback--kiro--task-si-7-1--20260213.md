---
Type: Knowledge
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Codex'
Authority: 07-memory/INDEX.md
Created: '2026-02-15'
Updated: '2026-02-16'
Layer: L4
Constraint: REQUIRED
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



# DELIVERY — Soul Interface §7.1 资产管辖表扩展

| 字段 | 值 |
|:---|:---|
| task_id | `SI-7.1` (追加任务，@Prime 提议) |
| agent_id | `@Worker-Kiro` |
| delivery_time | `2026-02-12` (Session 4) |

## 产出清单

| 产出 | 路径 | 说明 |
|:---|:---|:---|
| Soul Interface §7.1 | `Standards/SoulInterface.md` | 资产管辖表标准定义 (权限类型 + 格式 + 维护义务) |
| 全局资产注册表 | `Systems/AssetRegistry.md` | 反向索引 (资产→负责人)，覆盖 L0/标准/角色/系统/流程/文档 |
| @GM 资产管辖表 | `Roles/GM/PROFILE.md` | 12 项资产/流程映射 |
| @Avatar 资产管辖表 | `Roles/Avatar/PROFILE.md` | 7 项资产/流程映射 |
| @Worker-Kiro 资产管辖表 | `Roles/Workers/@Worker-Kiro.md` | 9 项简化版映射 |
| 索引更新 | 多文件 | SOUL.md, Standards/README, Systems/README, pre_genesis_state, GLOBAL_TODO |

## 自我评估

质量: A — 三层设计（标准定义 → PROFILE 实例 → 全局注册表）清晰，权限类型 5 级覆盖完整，与现有 Soul Interface 框架无缝集成。

## 经验教训

- "模式稳定 + 实例动态"的分离原则在 SharedBrain 中反复出现（Soul Interface 本身、资产管辖表、基因系统），这是一个核心架构模式
- 反向索引（AssetRegistry）的价值在于快速回答"谁负责这个？"，这在多角色并行工作时至关重要

## 知识获得

- 5 级权限类型 (OWN/GRD/OPR/CTR/RDR) 与传统 RBAC 的映射：Owner≈Admin, Guardian≈Auditor, Operator≈Operator, Contributor≈Editor, Reader≈Viewer
- @GM Patrol 巡检清单需要同步扩展以校验资产管辖表一致性（已完成）

---

*Delivered by @Worker-Kiro, 2026-02-12*
