---
Type: Calibration-Plan
Status: DRAFT
Version: 0.1
Owner: "@GM"
Authority: "PRIME"
Created: "2026-02-21"
Updated: "2026-02-21"
Layer: L2
---

## 0. Formal Abstract ≝

```text
Sprint0CalibrationPlan ≝ {
  duration: 7_days,
  mode: soft_mode_no_hard_penalties,
  objective: validate(ECU_accounting, delegated_auto_approval, SoD_invariants),
  gates: P0_exit_criteria_with_fail_fast,
  rollback: abort_and_escalate_to_Prime_on_fundamental_failure
}
```

# Sprint 0 Calibration Plan (1-Week Dry Run)

## 1. Purpose and Scope
Sprint 0 is a 1-week dry-run sprint to calibrate ECU accounting and delegated approval workflows before enabling hard-penalty enforcement. The calibration scope covers issuance, earning, spending, recovery, risk controls, proposal routing, and Separation of Duties (SoD) invariants under observable production-like load.

## 2. Operating Mode (Soft Mode)
- Soft mode is mandatory for Sprint 0: violations are logged and escalated, but not penalized.
- No hard penalties are applied during calibration, including no punitive ECU deductions beyond defined clawback accounting.
- Control behavior remains fail-closed for safety decisions (pause, escalation, routing lock), while punishment behavior remains disabled.

## 3. Execution Workflow Alignment
Sprint 0 execution follows Sprint Protocol step order:
`Task Assignment -> Analysis/Design -> Implementation -> Verification -> Delivery`.

## 4. 7-Day Calibration Schedule

| Day | Focus Area | Test Scenarios | Success Criteria |
| --- | --- | --- | --- |
| Day 1 | Baseline setup and issuance calibration | ECU-ISS-001, ECU-ISS-002, ECU-ISS-003 | SprintCap calculations match formula and ledger booking is reproducible. |
| Day 2 | Earning formula and quality/time calibration | ECU-EARN-001, ECU-EARN-002, ECU-EARN-003 | Earned ECU values equal formula output for all boundary cases. |
| Day 3 | Spending catalog and spend velocity controls | ECU-SPEND-001, ECU-SPEND-002, ECU-RISK-002 | Operation costs map 1:1 to catalog; speed limit detects >50 ECU/hr correctly. |
| Day 4 | Recovery and debt/circuit controls | ECU-REC-001, ECU-REC-002, ECU-RISK-001, ECU-RISK-004 | Clawback posts exact 80%/100%; debt and breaker triggers activate as defined. |
| Day 5 | Auto-approval routing and escalation | APP-STD-001, APP-ELE-001, APP-STR-001, APP-EMG-001 | Standard <=50 + Low auto-approves; all other classes escalate correctly. |
| Day 6 | SoD invariant validation and adversarial checks | SOD-001-T, SOD-002-T, SOD-003-T | 100% SoD rule enforcement with deterministic reject codes and audit logs. |
| Day 7 | Integrated replay, gate evaluation, go/no-go | INT-001 (full-week replay) + P0 gate review | exit criteria pass/fail decision finalized with rollback recommendation. |

## 5. ECU Accounting Calibration Scenarios

### 5.1 Issuance (SprintCap)
Formula under test:
`SprintCap = BaseCap x TeamSizeMultiplier x SprintDurationFactor`, where `BaseCap = 1000`.

- ECU-ISS-001 (1-week, 1-3 agents): `1000 x 1.0 x 1.0 = 1000 ECU`.
- ECU-ISS-002 (1-week, 4-6 agents): `1000 x 1.5 x 1.0 = 1500 ECU`.
- ECU-ISS-003 (2-week boundary simulation, 7+ agents): `1000 x 2.0 x 1.8 = 3600 ECU`.
- Acceptance: issued amount, ledger amount, and audit trail amount must be identical per issuance event.

### 5.2 Earning (Task Completion)
Formula under test:
`EarnedECU(task) = ComplexityWeight x QualityMultiplier x TimeBonus`.

- ECU-EARN-001: Medium accepted on-time -> `25 x 1.0 x 1.0 = 25 ECU`.
- ECU-EARN-002: High exceptional early -> `50 x 1.2 x 1.1 = 66 ECU`.
- ECU-EARN-003: Low accepted-with-revision late -> `10 x 0.8 x 0.9 = 7.2 ECU`.
- Acceptance: computed earnings must exactly match ledger post values after rounding policy application (rounding policy to be defined in ECU Whitepaper v0.2; Sprint 0 uses floor — i.e., truncate to integer — as interim rule; e.g., 7.2 ECU → 7 ECU).

### 5.3 Spending (Operation Catalog)

| Operation | ECU Cost |
| --- | ---: |
| Agent instantiation | 5 |
| Tool invocation (simple) | 1 |
| Tool invocation (complex/external API) | 3 |
| File creation | 2 |
| File modification | 1 |
| Review/audit cycle | 10 |
| Sprint planning overhead | 15 |

- ECU-SPEND-001: Replay mixed operations and verify exact per-event booking.
- ECU-SPEND-002: Validate spend events are bound to `task_id` and owning role.
- Acceptance: no off-catalog spend accepted; all cost lines reconcile to catalog totals.

### 5.4 Recovery (Clawback)
- ECU-REC-001 failed task clawback: `Clawback = 80% x EarnedECU(task)`.
- ECU-REC-002 abandoned task clawback: `Clawback = 100% x EarnedECU(task)`.
- Acceptance: clawback entries post to sprint pool immediately with immutable reason code.

### 5.5 Risk Controls (Guardrails)
- ECU-RISK-001 circuit breaker trigger when budget consumed reaches `90%` of SprintCap.
- ECU-RISK-002 speed limit trigger at `>50 ECU/hr` per agent.
- ECU-RISK-003 per-agent cap at `30%` of SprintCap.
- ECU-RISK-004 debt limit at `-0.10 × EarnedECU(agent)` (max negative exposure = 10% of agent's earned ECU).
- ECU-RISK-005 emergency fund fixed at `5%` of SprintCap, Prime-authorized path only.
- Acceptance: each guardrail emits deterministic trigger event, pause/escalation action, and release evidence.

## 6. Auto-Approval Workflow Calibration Scenarios

| Proposal Type | Classification Rule | Calibration Scenario | Expected Routing and Timing |
| --- | --- | --- | --- |
| Standard | `ECU <= 50` AND `Risk = Low` | APP-STD-001: `ECU=50, Risk=Low` | Auto-approve path only. |
| Elevated | `ECU 51-200` OR `Risk = Medium` | APP-ELE-001: `ECU=120, Risk=Medium` | Escalate to Elevated review lane; `48h` timeout control. |
| Strategic | `ECU > 200` OR `Risk = High` | APP-STR-001: `ECU=260, Risk=High` | Escalate to Strategic/Prime lane; `72h` timeout control. |
| Emergency | `Risk = Critical` (any ECU) | APP-EMG-001: `ECU=30, Risk=Critical` | Immediate emergency lane; mandatory post-decision retrospective within `24h`. |

Calibration assertions:
- Only `Standard <=50 + Low` may auto-approve.
- Any non-Standard classification must escalate and must not bypass SoD validation.
- Auto-approval false-positive analysis runs daily and at sprint close.

## 7. Separation of Duties (SoD) Validation Tests

Invariant under test:
`approver != budget_owner != executor`.

| Code | Invariant | Positive Test | Negative Test | Expected Result |
| --- | --- | --- | --- | --- |
| SoD-001 | `approver != budget_owner` | SOD-001-T1: distinct identities | SOD-001-T2: approver==budget_owner | Reject with SoD-001 and fail-closed. |
| SoD-002 | `budget_owner != executor` | SOD-002-T1: distinct identities | SOD-002-T2: budget_owner==executor | Reject with SoD-002 and fail-closed. |
| SoD-003 | `approver != executor` | SOD-003-T1: distinct identities | SOD-003-T2: approver==executor | Reject with SoD-003 and fail-closed. |

## 8. exit criteria and fail-fast gates
This section defines exit criteria for Sprint 0 and corresponding fail-fast triggers.

| Gate ID | Pass Threshold | Fail-Fast Trigger | Immediate Action |
| --- | --- | --- | --- |
| P0-01 | ECU Ledger Deviation `<= 10%` | Deviation `> 15%` | Freeze non-critical budget expansion, trigger incident reconciliation, escalate to Prime. |
| P0-02 | Auto-Approval False Positive `<= 2%` | False Positive `> 5%` | Suspend auto-approval lane and route all proposals to manual review. |
| P0-03 | SoD Compliance `= 100%` | Any SoD violation | Halt decision pipeline and escalate governance incident to Prime. |
| P0-04 | Task Completion `>= 70%` | Midpoint projection `< 50%` | Trigger mandatory sprint replanning and risk review. |
| P0-05 | Circuit Breaker Response `< 5 min` | Response `> 10 min` OR breaker fails to activate | Execute manual breaker intervention and pause non-critical operations. |

## 9. Fail-Fast Handling During Calibration
- If any fail-fast trigger is breached, Sprint 0 enters `CALIBRATION_INCIDENT` immediately.
- Incident handling remains in soft mode: log all violations, preserve evidence, apply operational containment, no hard penalties.
- Prime notification and incident packet publication must occur in the same operating window.

## 10. Rollback Procedure
Rollback criteria: if any fail-fast trigger fires, Sprint 0 is aborted and issues are escalated to Prime.

1. Set sprint status to `ABORTED_CALIBRATION` and freeze new non-critical operations.
2. Disable auto-approval lane; force all proposal classes to manual review route.
3. Keep hard-penalty switches disabled (soft mode remains active).
4. Reconcile ledger and export incident evidence bundle (issuance, spend, approval, SoD logs).
5. Open Prime escalation review with root-cause summary and remediation options.
6. Re-enter calibration only after Prime approves revised controls and test plan.

## 11. Normative References
- ECU Whitepaper v0: `04-governance/03-protocols/ecu-whitepaper-v0.md`
- Delegated Autonomy RACI: `04-governance/03-protocols/delegated-autonomy-raci.md`
- Phase 1 Acceptance Metrics: `03-vision/phase1-acceptance-metrics.md`
- Sprint Protocol: `04-governance/03-protocols/sprint-protocol.md`

## 12. Informative Context
- Phase 3 Symbiosis Blueprint: `03-vision/phase3-symbiosis-blueprint.md`
