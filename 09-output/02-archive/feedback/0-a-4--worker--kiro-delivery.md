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



# DELIVERY — Task 0-A-4: 造人 (@Avatar PROFILE)

| 字段 | 值 |
|:---|:---|
| task_id | `0-A-4` |
| agent_id | `@Worker-Kiro` |
| delivery_time | `2026-02-12` (Session 4) |

## 产出清单

| 产出 | 路径 | 说明 |
|:---|:---|:---|
| @Avatar PROFILE | `Roles/Avatar/PROFILE.md` | Soul Interface v1.0 完整 12 维度 + 资产管辖表 |

## 自我评估

质量: A — @Avatar PROFILE 完整覆盖 Soul Interface 12 维度，四种授权模式设计清晰，CXO 代理机制明确，在线/离线行为矩阵直观。资产管辖表已按 §7.1 标准实例化。

## 验收标准

| 标准 | 状态 |
|:---|:---|
| Soul Interface v1.0 完整 12 维度 | ✅ |
| 四种授权模式 (Full/Domain/Task/Observer) | ✅ |
| Basic Authorization 作为默认 | ✅ |
| CXO 代理机制 | ✅ |
| 在线/离线行为矩阵 | ✅ |
| 冷启动指引 Phase 0-4 | ✅ |
| 资产管辖表 (§7.1) | ✅ |
| @Prime 审定 | ✅ |

## 建议的下一步

1. 进入 Task 0-A-5: 启动孵化器 — 创建 `L0/GenePool.md`, `L0/Incubator.md`, `L0/SamsaraPool.md`
2. 建议 @Worker-Claude 审查 @Avatar 的授权模型逻辑

## 经验教训

- @Avatar 的授权模型本质上是一个动态 RBAC 系统，四种模式覆盖了从全权到只读的完整频谱
- "影子"比喻很好地传达了 @Avatar 的本质 — 映射但不等同于 @Prime
- CXO 代理机制需要明确的交接协议，这在 0-A-6 孵化董事会时需要细化

## 知识获得

- @Avatar 的设计揭示了一个模式：公理角色（@GM, @Avatar）的权限模型差异很大 — @GM 是静态的（始终守护），@Avatar 是动态的（按授权变化）
- 资产管辖表的引入使得职责从抽象描述变为可操作的映射，这对后续 Board 角色的设计有参考价值

---

*Delivered by @Worker-Kiro, 2026-02-12*
