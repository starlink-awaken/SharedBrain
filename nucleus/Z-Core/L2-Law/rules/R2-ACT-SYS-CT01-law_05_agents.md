---
Type: AgentMap
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: Z-Core/L1-Intent/rules/R1-ACT-SYS-VS01-int_01_vision_statement.md
Created: '2026-02-28'
Updated: '2026-03-01'
Layer: L2
Maturity: 90
Constraint: REQUIRED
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
Upstream: Z-Core/L1-Intent/rules/R1-ACT-SYS-VS01-int_01_vision_statement.md
Summary: 关于 R2-ACT-SYS-CT01-law_05_agents.md 的定义，主要涵盖 ---。
Tags:
- cell
- system-core
---

<!-- AUTO-GENERATED: DO NOT EDIT -->
# 🕸️ 04-governance
## 0. 形式化摘要 ≝

```logic
Law ≡ Constraint + Enforcement + Penalty
Protocol ≡ Procedure + Validation + Audit
Authority ≡ Z-Core/L1-Intent/rules/R1-ACT-SYS-VS01-int_01_vision_statement.md
```





## 🤖 AI Semantic Context
> **AI 指引**: 这是系统的宪法。它规定了 Agent 的权限边界和核心禁令。你在执行敏感操作（如删除资产、跨域访问）前，必须检索此文件。

| Layer | L2 |
| Maturity | 90% |

**Purpose**: Governance Layer - Standards, Protocols and RFCs