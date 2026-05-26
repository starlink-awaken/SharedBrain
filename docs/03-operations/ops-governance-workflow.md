---
Type: LeafNavigator
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-05-12'
Authority: docs/AGENTS.md
Layer: L2
Domain: docs/operations
Summary: Canonical ops governance workflow closure after runbook execution starts, including evidence capture, approval, and done criteria.
Tags:
- operations
- governance
- workflow
- incident-response
---

# Ops Governance Workflow (Canonical)

This page is the canonical path for **ops/governance/workflow closure** after the executable operator path has started.

## 🗺️ 位置与职责

本页位于 `docs/03-operations/`，负责定义 incident/change 在进入可执行 runbook 之后的治理闭环：证据收集、审批记录、恢复验证与关闭条件。
它服务于 operator 与 governance owner，帮助他们把 runbook 执行结果整理成可审核、可追踪、可关闭的 workflow record。

## 📁 路由表

| Route | Purpose | When to use |
|---|---|---|
| `ops-governance-workflow.md` | workflow closure 主入口 | 需要记录审批、证据、SLO 验证与关闭条件时 |
| `runbook.md` | canonical executable path | 需要执行 remediation、rollback、restart 或 continuity validation 时 |
| `health-check.md` | live health evidence | 需要补充运行时健康、blast radius 与 pulse snapshot 时 |
| `troubleshooting.md` | post-incident closure guidance | 需要补充 root cause、follow-up actions 与治理收尾时 |

## ✍️ 操作规范

- 本页只负责 workflow closure 与 governance record，不复制 runbook 中的可执行命令链。
- remediation、rollback、restart 与 continuity validation 必须引用 `docs/03-operations/runbook.md` 的具体步骤，并在 action log 中注明 step reference。
- approval、SLO validation 与 done criteria 变化时，保持本页与相关 truth artifact、兼容入口页叙事一致。

## 🔗 依赖关系

- 上级入口：`README.md`
- 可执行 runbook：`runbook.md`
- 运行时证据：`health-check.md`、`monitoring.md`
- 关闭与复盘：`troubleshooting.md`
- 相关治理材料：`ecosystem-governance-readiness.md`、`../04-releases/_truth/ecosystem-operator-readiness.json`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/03-operations/ops-governance-workflow.md
python3 -m pytest tests/unit/test_operations_workflow_runbook_boundaries.py::test_workflow_hands_execution_to_runbook_and_keeps_closure_semantics tests/unit/test_public_docs_quality.py -q --timeout=60 --override-ini="addopts=" --continue-on-collection-errors --tb=no
```

## 📚 文档位置

- 运营入口：`docs/03-operations/README.md`
- canonical workflow closure：`docs/03-operations/ops-governance-workflow.md`
- canonical executable path：`docs/03-operations/runbook.md`
- 兼容入口：`docs/40-operations/47-ops-governance-workflow.md`
- 相关治理材料：`docs/03-operations/ecosystem-governance-readiness.md`

## 🔄 如何更新本文件

- workflow step、artifact 或 done criteria 变化时，只更新治理闭环语义，不把 runbook executable content 复制回本页。
- 如果 runbook step 编号、证据要求或 approval artifact 变化，需同步核对 `runbook.md`、兼容入口与相关 truth artifact。
- 修改后运行本页列出的 pytest 与 `context_compiler` 校验。

## 1) Journey friction this page resolves

Historical links under `docs/40-operations/` still exist for compatibility, while canonical
operations guidance is in `docs/03-operations/`. This split creates friction during incidents:
operators often find command docs, but not a single governance workflow with required outputs.

## 2) Entry point

- Start here for new workflows: `docs/03-operations/ops-governance-workflow.md`
- If you arrived from legacy paths, use `docs/40-operations/47-ops-governance-workflow.md`
  and return to this canonical page.
- For executable operations, use canonical runbook `docs/03-operations/runbook.md`.
- Legacy runbook path `docs/40-operations/46-runbook.md` is compatibility-only.

## 3) Step-by-step path and expected artifacts

| Step | Action | Source docs | Expected output / artifact |
|---|---|---|---|
| 1 | Intake and classify incident/change (P0/P1/P2) | [runbook.md](runbook.md) | Incident severity + owner assigned (ticket/issue) |
| 2 | Validate runtime health and blast radius | [health-check.md](health-check.md), [monitoring.md](monitoring.md) | Health snapshot (metrics/alerts/log excerpts) attached to incident |
| 3 | Execute remediation or rollback via the canonical runbook | [deployment.md](deployment.md), [runbook.md](runbook.md) | Action log with exact runbook step references and timestamps |
| 4 | Verify recovery against SLO baselines | [../40-operations/43-slo-baseline.md](../40-operations/43-slo-baseline.md) | Recovery validation note: latency/error/SLA status |
| 5 | Close loop with post-incident governance | [troubleshooting.md](troubleshooting.md) | Post-incident record with root cause, follow-up actions, due dates |

## 4) Runbook handoff and evidence-capture baseline

Use docs/03-operations/runbook.md as the canonical executable procedure for remediation, rollback, restart, and continuity validation. This workflow page owns the governance record around that execution.

- live health or pulse snapshot before and after the runbook execution
- action log referencing the exact runbook step(s) executed
- recovery validation note against the relevant SLO baseline

## 6) Ecosystem promotion approval

When approving an ecosystem surface (plugin, MCP, or federation) for production-critical use, the governance workflow requires the following artifacts to be referenced in the approval record:

- `docs/04-releases/_truth/ecosystem-supported-journeys.json`
- `docs/04-releases/_truth/ecosystem-fail-close-contract.json`
- `docs/04-releases/_truth/ecosystem-operator-readiness.json`

The approval decision must explicitly answer:

| Question | Required answer |
|---|---|
| Default path? | Exact default route for this surface |
| Fallback path? | Exact fallback to runtime core or lower tier |
| Fail-close posture? | fail-close or bounded degrade with risk label |
| Rollback rehearsal complete? | true (required for r3-production) |
| Proof artifacts attached? | list of evidence logs or truth artifacts |

For surface-specific rollback procedures, see `docs/03-operations/ecosystem-rollback-runbook.md`.  
For the governance readiness checklist, see `docs/03-operations/ecosystem-governance-readiness.md`.

## 5) Done criteria (workflow productization boundary)

Before marking an ops/governance workflow complete, ensure:

1. A single incident/change record links all evidence.
2. Step 2 and Step 4 artifacts are attached (health snapshot + SLO validation).
3. Follow-up items have owners and deadlines.
4. Action log or transcript proves the referenced runbook steps were executed and the recovery result was recorded.
