---
Type: Standard
Status: ACTIVE
Version: 1.0
Owner: '@Prime'
Layer: L2
Constraint: [!!] Law 层文档定义系统行为规则，修改需要法律修订流程
Summary: '寒武纪协议 - 群体自主角色生成、适应度评估与结晶化的宪法标准'
Tags:
- protocol
- standard
---

# 🦠 寒武纪协议宪法标准 (The Cambrian Protocol — Constitutional Standard)

## 0. 形式化摘要 ≝

```logic
Law ≡ Constraint + Enforcement + Penalty
Protocol ≡ Procedure + Validation + Audit
Authority ≡ Z-Core/L1-Intent/rules/R1-ACT-SYS-VS01-int_01_vision_statement.md
```

## 🤖 AI Semantic Context

> **AI 指引**: 这是系统的宪法。它规定了角色生成的权限边界和核心禁令。你在执行角色生成操作（如创建新 Worker、修改角色矩阵）前，必须检索此文件。

## 1. 宪法地位

寒武纪协议是 B-OS 角色演化的最高法律。它凌驾于所有 D-Domain 的局部角色管理规则之上。

**核心禁令**：
- 禁止未经适应度评估直接部署候选角色
- 禁止衍生深度超过 3 层的角色链
- 禁止子角色权限超越父角色权限
- 禁止在能量配额不足时强行启动寒武纪周期

## 2. 生存阈值宪法条款

```logic
θ_survival = φ = 0.618  // 黄金比例 — 不可更改的宪法常数

CONSTITUTIONAL_INVARIANT:
    ∀r ∈ Candidates: Deploy(r) → Fitness(r) ≥ θ_survival
    Violation → Immediate_Cull(r) ∧ Audit_Log(violation)
```

## 3. Kiro 矩阵宪法地位

Kiro 矩阵定义的角色空间 `Ω = Realm × Domain` 是**不可扩展的宪法结构**。

任何对矩阵维度的修改（增加新的 Realm 或 Domain）必须通过 RFC 流程并经 @Prime 批准。

## 4. 亲子衍生宪法约束

```logic
CONSTITUTIONAL_CONSTRAINT:
    ∀child, parent: Derive(child, parent) →
        child.realm ≤ parent.realm ∧
        depth(derivation_chain) ≤ 3 ∧
        Fitness(parent) ≥ θ_survival
```

父角色本身必须是已结晶的角色（Fitness ≥ θ_survival），才能作为衍生起点。

## 5. 结晶不可变性

```logic
IMMUTABILITY_CLAUSE:
    ∀r ∈ Crystals: Modify(r) → RFC_Required ∧ @Prime_Approved
    ∀r ∈ Crystals: Delete(r) → RFC_Required ∧ @Prime_Approved ∧ Replacement_Available
```

已结晶的角色是**不可变的宪法资产**，修改或删除需要正式的 RFC 流程。

## 6. 能量守恒条款

```logic
ENERGY_CONSERVATION:
    EU_per_cambrian_cycle ≤ 500 EU
    Max_cycles_per_day ≤ 3
    Total_EU_cambrian_per_day ≤ 1500 EU
```

寒武纪协议受 Rule-R（能量守恒）约束，不得无限制地消耗系统资源。

## 7. 执行机构

| 职责 | 执行者 |
|------|--------|
| 触发寒武纪周期 | @Prime / @GM / 系统自动触发 |
| 候选角色生成 | D-Genesis |
| 适应度评估 | D-Immunity (沙盒测试) |
| 结晶审批 | @Prime / @GM |
| 淘汰执行 | D-Excretion |
| 监控与审计 | D-Immunity |

## 8. 违规处罚

| 违规行为 | 处罚 |
|---------|------|
| 未经评估部署候选角色 | 立即下线 + 安全告警 |
| 衍生深度超过 3 层 | 拒绝注册 + 记录违规 |
| 子角色权限超越父角色 | 立即淘汰 + 安全告警 |
| 超出能量配额 | 暂停协议 + 等待恢复 |
| 修改结晶角色未经 RFC | 回滚 + 安全告警 |

---

**完整协议规范见**: `R2-ACT-SYS-CE01-law_91_cambrian_protocol.md`

---

*"没有淘汰，就没有进化。没有进化，就没有生命。"*

**[@Prime 批准]**
Timestamp: 2026-03-02
Version: 1.0
Status: ACTIVE
