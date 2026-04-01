---
Type: Standard
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: nucleus/Z-Core/L1-Intent/rules/R1-ACT-SYS-VS01-int_01_vision_statement.md
Layer: L2
Constraint: '[!!] MANDATORY'
Protection: SACRED
Membrane:
  Protocol: Constitutional_Contract_v1
  Interfaces:
  - name: query_rights
    desc: 查询 Agent 在此法框架下的权限边界。
  Constraints:
  - trigger: SENSITIVE_OP
    action: InquisitionEngine.check_authority
    desc: 敏感操作必须匹配宪法授权。
Class: Cell
Created: '2026-03-01'
Updated: '2026-03-01'
Upstream: Z-Core/L1-Intent/rules/R1-ACT-SYS-VS01-int_01_vision_statement.md
Summary: 关于 R2-ACT-SYS-CT01-law_03_ego_radar_standard.md 的定义，主要涵盖 ---。
Tags:
- cell
- system-core
---

# 📊 数字生命全景能力雷达标准 (Ego-Radar Standard)



## 🤖 AI Semantic Context
> **AI 指引**: 这是系统的宪法。它规定了 Agent 的权限边界和核心禁令。你在执行敏感操作（如删除资产、跨域访问）前，必须检索此文件。

## 0. 形式化摘要 ≝

```logic
Ego_Radar ≝ { Dimensions, Metric_Logic, Persistence }
Dimensions ≝ { Cognition, Execution, Governance, Metabolism, Proactivity, ... }
Metric_Logic ≝ EXP_System ∧ Auto_Level_Up
Persistence ≝ fs://data/organs/memory/02-state/ego-radar.json
□ (System_Action → Σ EXP_Gain)
Constraint: "[!!] (No_Unrecorded_Growth)"
```

## 1. 维度定义 (Dimensional Definitions)

| 维度 | 描述 | 核心指标 |
| :--- | :--- | :--- |
| **Cognition (认知力)** | 抽象思维、架构复杂性管理。 | 合成节点质量、Authority 链条深度。 |
| **Execution (执行力)** | 代码产出、物理工具调用的成功率。 | 任务完成速度、IO 稳定性、代码审计得分。 |
| **Governance (治理力)** | 对规则的遵从度、免疫拦截的精准度。 | 违规记录(Violations)的递减率。 |
| **Metabolism (代谢力)** | 资产处理效率、能量规划能力。 | 归档区清理频率、EU 利用率。 |
| **Proactivity (主动性)** | 主动建议的深度、自愈任务的比例。 | 反向建议被 @Prime 采纳的比例。 |

## 2. 物理实现要求
- 数据必须以 JSON 格式存储在指定的 `Persistence` 路径。
- `ReflectionEngine` 必须在每次任务完成后调用更新接口。
- 经验值 (EXP) 累积至 100 时，等级 (Level) +1，分值 (Score) +2.0。

---
*“数据化你的进化，是为了更精准地跃迁。”*
