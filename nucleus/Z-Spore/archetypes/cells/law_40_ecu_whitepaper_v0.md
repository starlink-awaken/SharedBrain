---
Type: Protocol
Status: ACTIVE
Authority: nucleus/Z-Core/L1-Intent/rules/R1-ACT-SYS-VS01-int_01_vision_statement.md
Protection: SACRED
Layer: L2
Constraint: '[!]'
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
Version: 1.0.0
Upstream: Z-Core/L1-Intent/rules/R1-ACT-SYS-VS01-int_01_vision_statement.md
Summary: 关于 R2-HER-SYS-CT01-law_40_ecu_whitepaper_v0.md 的定义，主要涵盖 ---。
Tags:
- cell
- system-core
---

> Meta-Mechanism Reference: data/organs/memory/05-docs/docs/knowledge/distilled/active/rfc-discussion-to-protocol-mechanism-20260216.md

## 0. Formal Abstract ≝
## 0. 形式化摘要 ≝

```logic
Archetype ≡ Template + Parameters + Instantiation
Interface ≡ Input + Output + State
Authority ≡ Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md
```





## 🤖 AI Semantic Context
> **AI 指引**: 这是系统的宪法。它规定了 Agent 的权限边界和核心禁令。你在执行敏感操作（如删除资产、跨域访问）前，必须检索此文件。

```
EUeconomicmodel ≝ {
  issuance: SprintCap,
  earning: task_based,
  spending: operation_catalog,
  recovery: clawback_policy,
  risk_control: guardrail_set
}
```

# EU Whitepaper v0: Execution Compute Unit Internal Economy

## 1. Overview and Scope
The Execution Compute Unit (EU) is an internal accounting unit for SharedBrain operations. EU is not a fiat proxy, not a tokenized asset, and not a cryptocurrency integration target. This whitepaper defines sprint-level issuance, task-level earning, operation-level spending, recovery clawbacks, and risk controls for 1-week and 2-week sprint cycles.

## 2. Governance Alignment (Normative References)
- **FinOps baseline**: `02-Law/02-protocols/finops-protocol.md` (cost awareness, budgeting, rate limiting).
- **Authority baseline**: `02-Law/02-protocols/decision-authorization-protocol.md` (role authority matrix and escalation chain).
- **Phase context**: `01-Mind/02-strategy/phase3-symbiosis-blueprint.md` (Phase 3 operating model, control plane, fail-closed governance).
- **Separation of duties invariant**: approver != budget_owner != executor.

## 3. Issuance (SprintCap)

### 3.1 Issuance Formula
Sprint budget per sprint cycle is minted as:

`SprintCap = BaseCap x TeamSizeMultiplier x SprintDurationFactor`

Where:
- `BaseCap = 1000 EU` (default baseline for 1-week sprint).
- `TeamSizeMultiplier`:
  - `1.0` for `1-3` agents.
  - `1.5` for `4-6` agents.
  - `2.0` for `7+` agents.
- `SprintDurationFactor`:
  - `1.0` for `1 week`.
  - `1.8` for `2 weeks`.

### 3.2 Issuance Authorization
- **Authorized approvers only**: `@Prime` or `@Board`.
- `@GM` may prepare issuance proposal; `@Keeper` may execute allocation after approval.
- Issuance request must include: `team_size`, `sprint_duration`, computed `SprintCap`, and budget owner.

## 4. Earning (Task Completion)

### 4.1 Earning Formula
Task earning is computed as:

`Base earning = Task complexity weight x Quality multiplier x Time bonus`

Operationally:

`EarnedEU(task) = ComplexityWeight x QualityMultiplier x TimeBonus`

### 4.2 Complexity Weights
- `Trivial = 5`
- `Low = 10`
- `Medium = 25`
- `High = 50`
- `Critical = 100`

### 4.3 Quality Multiplier
- `0.5` = rejected
- `0.8` = accepted with revision
- `1.0` = accepted
- `1.2` = exceptional

### 4.4 Time Bonus
- `1.0` = on-time
- `1.1` = early by more than `20%`
- `0.9` = late by more than `20%`

## 5. Spending (Operation Cost Catalog)

### 5.1 Canonical Cost Table
| Operation | EU Cost |
| :--- | ---: |
| Agent instantiation | 5 |
| Tool invocation (simple) | 1 |
| Tool invocation (complex/external API) | 3 |
| File creation | 2 |
| File modification | 1 |
| Review/audit cycle | 10 |
| Sprint planning overhead | 15 |

### 5.2 Spending Rules
- Every spend event must bind to a `task_id` and owning role.
- Cost events are booked against active sprint budget first; emergency fund requires separate authorization.
- Non-catalog operations are disallowed until explicitly ratified by governance update.

## 6. Recovery (Clawback)

### 6.1 Clawback Formulae
- Failed task clawback: `Clawback = 0.80 x EarnedEU(task)` returned to sprint pool.
- Abandoned task clawback: `Clawback = 1.00 x EarnedEU(task)` returned to sprint pool.

### 6.2 Quality Degradation Ladder
Progressive enforcement for repeated quality degradation:
1. **Warning**: first degraded-quality event in sprint (quality result <= accepted with revision).
2. **Level 1 Reduction**: `20%` earning reduction on next assigned task after second degraded-quality event.
3. **Level 2 Reduction**: `50%` earning reduction on next assigned task after third degraded-quality event.
4. **Suspension**: assignment freeze for `1 sprint cycle` after fourth degraded-quality event.

### 6.3 Recovery Grace Period
- Grace period is exactly `1 sprint cycle`.
- If quality is restored to accepted or exceptional for the entire grace sprint, degradation level resets.

## 7. Risk Control

### 7.1 Hard Guardrails
- Per-agent spending cap: `AgentSpendCap = 0.30 x SprintCap`.
- Speed limit: no single agent may spend more than `50 EU` in any rolling `1-hour` window.
- Debt limit: agent minimum balance is `-0.10 x EarnedEU(agent)` (max negative exposure = `10%` of earned EU).
- Circuit breaker: when `TotalSpend >= 0.90 x SprintCap`, all non-critical operations pause.
- Emergency fund: `EmergencyFund = 0.05 x SprintCap`, allocatable by `@Prime` only.

### 7.2 Control Logic
- Breach of any hard guardrail triggers fail-closed behavior and escalation per DAP.
- Circuit breaker release requires explicit approval from `@Board` or `@Prime` and incident note.
- Debt-limit breach blocks further non-critical spend until balance is recovered.

## 8. Glossary
- **EU**: Execution Compute Unit; internal accounting unit only.
- **SprintCap**: total EU minted for one sprint cycle.
- **BaseCap**: baseline issuance amount before multipliers (`1000 EU`).
- **TeamSizeMultiplier**: issuance multiplier by active agent count.
- **SprintDurationFactor**: issuance multiplier by sprint length.
- **ComplexityWeight**: base weight for task difficulty class.
- **QualityMultiplier**: earning multiplier based on acceptance quality.
- **TimeBonus**: earning multiplier based on delivery timing.
- **Clawback**: returned EU from failed/abandoned work.
- **Debt Limit**: maximum permitted negative balance (`10%` of earned EU).
- **Circuit Breaker**: automatic pause when spend pressure exceeds threshold.
- **Emergency Fund**: reserved EU pool (`5%` of SprintCap) for Prime-only allocation.

## 9. Version History
| Version | Date | Change | Author |
| :--- | :--- | :--- | :--- |
| v0.1 | 2026-02-21 | Initial draft of EU internal economic model | @GM |

## 元机制族引用

- 元机制族引用：`data/organs/memory/05-docs/docs/knowledge/distilled/active/pack--egmp-meta-mechanisms--20260216/README.md`
