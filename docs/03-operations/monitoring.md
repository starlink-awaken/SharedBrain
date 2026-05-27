---
Type: LeafNavigator
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-05-27'
Authority: docs/AGENTS.md
Layer: L3
Domain: docs/operations
Summary: Canonical operator observability context for reading projections, choosing the next surface, and handing execution and closure to the right pages.
Tags:
- operations
- monitoring
- observability
- projection
- alerts
---

## 0. 形式化摘要 ≝

```logic
Document(OperationsMonitoringContext) :
    Define(Goal)    : 为 operator 提供运行态投影的阅读入口与跳转边界
    Define(Scope)   : pulse、dashboard、health/status、alert interpretation、handoff routing
□ (Projection_Readable ↔ Operators_can_distinguish_projection_from_truth_and_choose_next_step)
Constraint: "[!!] Monitoring pages must not replace executable runbook or governance closure workflow"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当用户需要读取 live state、判断应该看哪个 observability surface、或解释 alert / pulse / dashboard snapshot 时，优先使用本页。
>
> **使用时机**:
> 1. 需要判断系统现在“看起来怎样”时
> 2. 需要决定何时从观测切换到执行或治理闭环时
>
> **禁止行为**:
> - 不要把 projection 当作 truth source
> - 不要把本页扩写成 recovery procedure 或 closure checklist

# Unified Monitoring Dashboard — B-OS Observability

This page is the canonical operator projection / observability context page. Use it to read runtime projections, compare observability surfaces, and decide the next handoff. If you need to execute remediation, rollback, restart, or continuity validation, use `docs/03-operations/runbook.md`. If you need governance closure, evidence filing, approval capture, or post-incident follow-up, switch to `docs/03-operations/ops-governance-workflow.md`.

## 🗺️ 位置与职责

本页位于 `docs/03-operations/`，负责 SharedBrain operator 的观测入口：pulse、dashboard、health/status、alert context 与 projection interpretation。
它面向值班工程师与 operator owner，帮助他们先回答“系统现在看起来怎样、下一跳该去哪里”；一旦进入动作执行，切换到 `docs/03-operations/runbook.md`，一旦进入 governance closure 或 evidence filing，切换到 `docs/03-operations/ops-governance-workflow.md`。

## 📁 路由表

| Route | Purpose | When to use |
|---|---|---|
| `monitoring.md` | canonical observability context | 需要读取 projection、对比观测面、判断下一跳时 |
| `runbook.md` | canonical executable path | 需要执行 remediation、rollback、restart 或 continuity validation 时 |
| `ops-governance-workflow.md` | governance closure handoff | 需要 approval、evidence filing、post-incident 或 done criteria 时 |
| `health-check.md` | live health evidence | 需要补充 health probe、blast radius 或 readiness 证据时 |
| `troubleshooting.md` | diagnosis and root-cause follow-up | 需要 failure analysis、复盘输入或 deeper investigation 时 |

## ✍️ 操作规范

- 本页只负责 projection reading、surface selection 与 handoff，不复制 `docs/03-operations/runbook.md` 的命令链。
- pulse、dashboard、health/status、alerts 都是 runtime projections；不要把它们当作 machine truth 或 governance truth。
- 当 operator 已经从“看状态”转入“开始执行动作”时，显式切换到 `docs/03-operations/runbook.md`。 Use the runbook to act.
- 当执行完成，需要 governance closure、evidence filing、approval record、post-incident owner 或 done criteria 时，显式切换到 `docs/03-operations/ops-governance-workflow.md`。
- 深度 metrics/exporter/dashboard 配置只保留为 supporting reference；不要让 supporting reference 盖过 operator routing。

## 🔗 依赖关系

- 上级入口：`README.md`
- canonical executable path：`runbook.md`
- governance closure：`ops-governance-workflow.md`
- live health evidence：`health-check.md`
- root-cause follow-up：`troubleshooting.md`
- machine truth：`docs/04-releases/_truth/continuity-observability-contract.json`
- supporting API/reference：`docs/60-api/65-monitoring-and-observability.md`

## ✅ 验证与测试

```bash
/Users/xiamingxing/Workspace/SharedBrain/.venv/bin/python -m pytest tests/unit/test_operations_monitoring_runbook_boundaries.py::test_monitoring_keeps_projection_semantics_and_hands_execution_and_closure_without_reference_dump tests/unit/test_public_docs_quality.py -q --timeout=60 --override-ini="addopts=" --continue-on-collection-errors --tb=no
/Users/xiamingxing/Workspace/SharedBrain/.venv/bin/python organs/D-Logos/organs/context_compiler.py --validate docs/03-operations/monitoring.md
```

## 📚 文档位置

- 运营入口：`docs/03-operations/README.md`
- canonical observability context：`docs/03-operations/monitoring.md`
- canonical executable path：`docs/03-operations/runbook.md`
- governance closure：`docs/03-operations/ops-governance-workflow.md`
- supporting runtime evidence：`docs/03-operations/health-check.md`
- API/reference：`docs/60-api/65-monitoring-and-observability.md`

## 🔄 如何更新本文件

- observability surface、handoff wording 或 truth-vs-projection boundary 变化时更新本页。
- 若 execution ownership、closure artifact 或 evidence filing 流程发生变化，同时核对 `runbook.md` 与 `ops-governance-workflow.md`。
- 修改后运行本页列出的 pytest 与 `context_compiler` 校验，确认 schema、边界与 handoff 仍然成立。

## Observability truth vs projection boundary

> **Important**: observability surfaces are projections of runtime state, not the truth source.

| Surface | Role |
|---|---|
| `bos pulse --follow` | **Projection** — live event stream for runtime awareness |
| `bos dashboard` | **Projection** — full-screen operator view of current runtime posture |
| `bos health` / `bos status` | **Projection entry points** — quick state summaries that help choose the next surface |
| alerts / health snapshots | **Projection evidence inputs** — operator-readable signals, not closure records by themselves |
| `docs/04-releases/_truth/continuity-observability-contract.json` | **Machine truth** — canonical vocabulary for continuity and observability acceptance |

Use projections to observe and interpret. Use the runbook to act. Use the governance workflow for governance closure and evidence filing.

## Operator observability surfaces

### 1. `bos pulse --follow`

Use when you need the fastest live projection of runtime activity, alert movement, or continuity progress.

- Best for: live watch, narrow incident timeline, before/after action confirmation
- Do not use alone for: declaring recovery complete or closing the governance record
- Next hop:
  - stay in monitoring if you are still reading the situation
  - switch to `docs/03-operations/runbook.md` when you know which recovery action to perform

### 2. `bos dashboard`

Use when you need a broader operator projection across multiple signals at once.

- Best for: correlated situational awareness, comparing several live indicators, team-room visibility
- Do not use alone for: deciding closure semantics or replacing stepwise execution
- Next hop:
  - switch to `health-check.md` if you need explicit health evidence
  - switch to `runbook.md` when the dashboard indicates a concrete remediation path

### 3. `bos health` / `bos status`

Use as fast entry points when you need a compact projection before choosing a deeper surface.

- Best for: first glance, triage, confirming whether to keep observing or escalate
- Do not use alone for: continuity acceptance or governance closure
- Next hop:
  - `monitoring.md` if you still need interpretation
  - `runbook.md` if the state already implies execution
  - `ops-governance-workflow.md` if execution is done and you are filing evidence

## Reading projections without over-claiming truth

When reading metrics, alerts, or snapshots, keep the following interpretation model:

1. **Projection answers “what does the runtime appear to be doing right now?”**
2. **Truth answers “what vocabulary and acceptance rules are authoritative?”**
3. **Procedure answers “what should the operator execute next?”**
4. **Governance closure answers “what evidence filing and approval trail closes the loop?”**

If a projection looks degraded, do not treat that alone as closure failure or recovery success. Route to:

- `docs/03-operations/runbook.md` for execution and continuity steps
- `docs/03-operations/health-check.md` for focused health evidence
- `docs/03-operations/ops-governance-workflow.md` for governance closure, evidence filing, and post-incident tracking

## Minimal operator handoff chain

| Stage | Primary question | Canonical page |
|---|---|---|
| Observe | What does the system projection show right now? | `docs/03-operations/monitoring.md` |
| Execute | What recovery or continuity step should I perform? | `docs/03-operations/runbook.md` |
| Verify | What focused live health evidence should I capture? | `docs/03-operations/health-check.md` |
| Close | Where do governance closure and evidence filing happen? | `docs/03-operations/ops-governance-workflow.md` |

This keeps truth-vs-projection semantics explicit: monitoring interprets projections, the runbook owns execution, and the governance workflow owns closure semantics.

## Supporting reference (compact)

Use these as supporting references when deeper detail is needed, but not as the primary operator path:

| Reference | Why it exists |
|---|---|
| `observability/` | implementation-side observability assets and source material |
| `organs/D_Monitoring/` | runtime monitoring components behind the projection surfaces |
| `docs/60-api/65-monitoring-and-observability.md` | deeper API/reference detail for monitoring and observability |
| `docs/04-releases/_truth/continuity-observability-contract.json` | truth vocabulary for continuity / observability acceptance |

Keep these references subordinate to the operator journey on this page.
