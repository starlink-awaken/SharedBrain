---
Type: Governance
Status: ACTIVE
Version: 1.0
Owner: '@Prime'
Created: 2026-02-19
Layer: L2
Constraint: REQUIRED
---

# ⚙️ Operational Protocols — Work Efficiently in SharedBrain

## 0. Formal Summary

```
OperationalProtocols : SOP
内涵  ≝ {Sync, Find, Check, Shutdown, Integration}
外延  ≝ {op | op ∈ Workflow ∧ op.efficiency > baseline}
规则  ≝
    (OP1) syncs(Workflow, Governance) ↔ maintains(Coherence)
    (OP2) finds(Information) ↔ uses(Navigation & Indexing)
    (OP3) executes(Action) ↔ passes(SelfCheck)
    (OP4) shuts_down(System) ↔ maintains(State)
前置  ⊣ {SOUL.md § 4.2}
状态  🟢 EPOCH ALPHA
```

---

## 1. 治理同步协议 (Governance Sync Protocol)

### 1.1 Pre-Workflow Sync

Before starting any work, synchronize with current system state:

```bash
# 1. Check system heartbeat
./brain 脉搏

# 2. Review current governance status
./brain 状态

# 3. Check for active governance decisions (RFCs)
./brain 提问 "有哪些活跃的 RFC 需要我关注？"

# 4. Update local memory with latest standards
./brain sync --standards --memory --logs
```

### 1.2 Sync Validation

Governor checks on sync:

- **Governance Alignment**: Your work aligns with active RFCs? ✓
- **Memory Consistency**: Your understanding matches event log? ✓
- **Authority Check**: Do you have authority for intended work? ✓
- **No Conflicts**: No other agents working on same task? ✓

### 1.3 Mid-Workflow Sync

For long-running operations (> 30 minutes):

```bash
# Check in periodically to ensure alignment
./brain 提问 "系统状态有变化吗？"

# If governance changes detected, re-evaluate your work
# If RFC supersedes your task, stop and update
```

---

## 2. 智能检索协议 (Intelligent Find Protocol)

### 2.1 Navigation First

Always know WHERE information is before searching:

```bash
# Consult the architecture pillar map
./brain 提问 "我需要找XXX，应该在哪个支柱？"

# Reference AGENTS.md pillar index
# 00-02: Soul & Laws
# 03-04: Vision & Governance
# 05-08: Execution & Infrastructure
# 09-10: Output & Support
```

### 2.2 Indexed Find Operations

Use indexed searches instead of grep:

```bash
# Find RFCs by status
./brain 提问 "列出所有活跃的 RFC"

# Find documentation by pillar
./brain 提问 "04-governance 支柱有哪些文档？"

# Find code by function name
./brain 提问 "找到 in_situ_governor 实现在哪？"

# Find related concepts
./brain 提问 "Rule-R, Rule-T, Rule-I 分别在哪里定义的？"
```

### 2.3 Search Best Practices

```
DON'T:  grep -r "keyword" /entire/filesystem
DO:     ./brain 提问 "在什么地方定义了 keyword？"

DON'T:  Manual fs navigation with ls/find
DO:     ./brain 提问 "如何到达 04-governance 中的标准文件？"

DON'T:  Read random markdown files
DO:     Consult AGENTS.md pillar map first
```

---

## 3. 三级自检协议 (Three-Level Self-Check)

Before executing any action, perform three levels of self-checks:

### 3.1 Level 1: Axiom Check (5 seconds)

```
Does my action align with SOUL.md core axioms?

☐ S1: Does this action comply with SOUL?
☐ S2: Does this action bypass In-situ Governor?
☐ S3: Does this action maintain entropy reduction?

If ANY checkbox is ❌, STOP and escalate.
```

### 3.2 Level 2: Governance Check (30 seconds)

```
Does my action comply with current governance?

☐ Capability Standard: Do I have authority for this action?
☐ Command Standard: Am I using correct entry point (./brain)?
☐ Active RFC Check: Does this conflict with approved RFCs?
☐ Resource Constraints: Am I within Rule-R/T/I limits?

If ANY checkbox is ❌, request escalation or revise plan.
```

### 3.3 Level 3: Impact Check (60 seconds)

```
What are the consequences of my action?

☐ Reversibility: Can this be undone if wrong?
☐ State Consistency: Will event log stay consistent?
☐ Side Effects: Any unintended consequences?
☐ Audit Trail: Will this be properly logged?

If reversibility = NO and impact = HIGH, require ADMIN approval.
```

### 3.4 Automated Self-Check

```bash
# Run the three-level check
./brain check --action "create_rfc" --proposal-file draft.md

# Output example:
# ✓ Level 1 (Axiom): PASS
# ✓ Level 2 (Governance): PASS
# ⚠ Level 3 (Impact): WARNING - Non-reversible action detected
#   → Recommend ADMIN approval
#   → Or ask: ./brain escalate --action-id ACT-123
```

---

## 4. 优雅下线协议 (Graceful Shutdown)

### 4.1 Session Shutdown

When finishing work:

```bash
# 1. Save all state
./brain sync --memory --persist

# 2. Create session summary
./brain 提问 "总结一下我在这个会话中做了什么"

# 3. Finalize audit trail
./brain close-session --summary-file summary.md

# 4. Clean up temporary files
./brain cleanup --temp
```

### 4.2 Daemon Shutdown

If managing daemon processes:

```bash
# 1. Signal graceful shutdown
./brain stop --service neural-pulsar --grace-period 30

# 2. Verify shutdown
./brain 脉搏  # Should return no heartbeat

# 3. Log shutdown reason
./brain 提问 "记录我为什么关闭 neural-pulsar"

# 4. Plan restart
./brain 提问 "我应该何时重新启动 neural-pulsar？"
```

### 4.3 Emergency Shutdown

In case of critical failure:

```bash
# Direct shutdown (requires GOD_MODE or ADMIN with escalation)
./brain stop --emergency --reason "critical_loop_detected"

# This:
# ✓ Stops all operations immediately
# ✓ Preserves memory state (event log)
# ✓ Creates emergency log entry
# ✗ Does NOT run normal shutdown cleanup
```

---

## 5. 工作流集成协议 (Workflow Integration)

### 5.1 RFC-Based Workflow

When working on an RFC:

```bash
# 1. Announce intent
./brain create-rfc --title "Implement X feature"

# 2. Work on draft
# (Edit RFC file, build implementation)

# 3. Request review
./brain submit-rfc --rfc-id RFC-20260219-001

# 4. Address feedback
# (Update RFC based on review comments)

# 5. Merge/Approve
./brain approve-rfc --rfc-id RFC-20260219-001

# 6. Implement
# (Code changes, tests, etc.)

# 7. Verify completion
./brain verify-rfc-completion --rfc-id RFC-20260219-001
```

### 5.2 Task-Based Workflow

When working on a task from GLOBAL_TODO:

```bash
# 1. Claim task
./brain claim-task --task-id TSK-123

# 2. Update status as you work
./brain update-task --task-id TSK-123 --status "in_progress"

# 3. Log intermediate progress
./brain log-progress --task-id TSK-123 --note "Completed step 1/3"

# 4. Mark complete
./brain complete-task --task-id TSK-123 --summary "Final summary"

# 5. Request verification
./brain verify-task --task-id TSK-123
```

### 5.3 Experiment Workflow

When exploring new capabilities:

```bash
# 1. Create experiment branch
./brain create-experiment --name "test_new_feature"

# 2. Work in isolation
# (Code, test, measure)

# 3. Log results
./brain log-experiment-results --experiment-id EXP-123 --success true

# 4. Decide: merge or abandon
./brain merge-experiment --experiment-id EXP-123  # or discard
```

---

## 6. 沟通与通知协议 (Communication Protocol)

### 6.1 Progress Notification

Notify stakeholders of progress:

```bash
# Create a progress update
./brain notify --recipients @Prime,@Board --level INFO \
  --message "RFC-001 implementation 50% complete"

# Create critical alert
./brain notify --recipients @Admin --level CRITICAL \
  --message "System coherence dropped to 45%"

# Create announcement
./brain announce --channel governance \
  --title "RFC-001 approved" \
  --summary "Feature X now approved for implementation"
```

### 6.2 Escalation Communication

When escalating issues:

```bash
# Request ADMIN assistance
./brain escalate --severity HIGH \
  --reason "3PC sync failure detected" \
  --affected-systems "memory, audit-trail"

# Request BOARD decision
./brain escalate-to-board --rfc-id RFC-20260219-001 \
  --decision-needed "approve_budget_allocation"
```

---

## 7. 故障排查协议 (Troubleshooting Protocol)

### 7.1 When Things Go Wrong

```bash
# 1. Capture the error
./brain capture-error --context "action_name"

# 2. Check governance
./brain 提问 "我刚才的操作违反了什么规则吗？"

# 3. Review recent actions
./brain audit-log --last 10 --filter-by-error

# 4. Attempt recovery
./brain recover --error-id ERR-20260219-001

# 5. Escalate if needed
./brain escalate --recovery-failed --reason "automatic_recovery_unavailable"
```

### 7.2 Common Failure Scenarios

| Scenario | Recovery | Escalate? |
| :--- | :--- | :--- |
| Governor rejected action | Review capability-standard.md | If legit need |
| Memory sync failed | `./brain sync --force --memory` | If repeats |
| Resource quota exceeded | Wait for quota reset | If urgent |
| Daemon unresponsive | `./brain check-daemon --service X` | If continues |

---

## 8. 性能优化建议 (Performance Tips)

### 8.1 Reduce Latency

```bash
# ❌ Slow: Full state sync every action
./brain sync --all

# ✅ Fast: Selective sync
./brain sync --standards  # Only governance changes
./brain sync --memory     # Only new events
```

### 8.2 Batch Operations

```bash
# ❌ Slow: Multiple sequential calls
./brain create-rfc --title "X"
./brain create-rfc --title "Y"
./brain create-rfc --title "Z"

# ✅ Fast: Batch submission
./brain batch-create --rfc-list batch.json
```

### 8.3 Cache Local Decisions

```bash
# ❌ Slow: Ask system every time
./brain 提问 "我有权限创建 RFC 吗？"

# ✅ Fast: Check once, cache result
./brain check-capability --action create_rfc --cache 3600
```

---

## 9. 生命周期 (Lifecycle)

- **Status**: ACTIVE as of 2026-02-19
- **Review Cycle**: Every 2 weeks based on operational feedback
- **Supersedes**: Previous informal work practices
- **Authority**: SOUL.md § 4.2 (Operational Protocols)

---

## Appendix A: Quick Command Reference

```bash
# Governance Sync
./brain sync --all
./brain 状态
./brain 脉搏

# Find Information
./brain 提问 "question"
./brain --list-rfc --status active

# Self-Check
./brain check --action "create_rfc"
./brain 提问 "我有权限做X吗？"

# Graceful Shutdown
./brain sync --memory --persist
./brain close-session --summary-file summary.md

# Escalation
./brain escalate --severity HIGH --reason "reason"
./brain escalate-to-board --rfc-id RFC-001
```

---

**Last Updated**: 2026-02-19  
**Authority**: SOUL.md § 4.2  
**Constraint**: RECOMMENDED (Process optimization)
