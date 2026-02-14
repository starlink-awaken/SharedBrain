# 🛡️ RFC Feedback: Dispatch v2.1 Proposal

**Target**: `Roles/Workers/DISPATCH.md` (v2.1 Draft)
**Reviewer**: @Worker-Antigravity
**Date**: 2026-02-12
**Type**: Risk Assessment & Red Team Review

---

## 1. Executive Summary

The introduction of **Dispatch Observability (Section 10)** is a critical maturity step for the system, moving from "magic" to "engineering". However, the current implementation imposes a **high operational tax** that may stifle the agility of T3 (Lightweight) tasks.

The addition of `@Worker-Generic` fills a necessary gap for unregistered agents but introduces **Type Safety Risks** regarding platform capabilities.

**Verdict**: **Conditional Pass** (Requires adjustments to logging granularity and Generic definitions).

---

## 2. Risk Assessment (Red Team)

### 🚨 Risk 1: Observability Tax (High Friction)
**Location**: §10.1, §10.3
**Issue**: The requirement to log *every* dispatch decision with 8+ fields is disproportionate for **Tier S (Small)** tasks.
- **Scenario**: @Worker-Qwen performs a 5-second translation. Logging this takes longer than the task itself.
- **Consequence**: Workers will either ignore the log (norm violation) or slow down significantly (efficiency loss).
- **Violation**: Potentially violates **Rule-R (Resource Conservation)** by spending excessive tokens/time on meta-work for low-value tasks.

### ⚠️ Risk 2: `@Worker-Generic` Platform Ambiguity
**Location**: §1 (Table), §6.1, §2 (Group D)
**Issue**: `@Worker-Generic` is defined as `Platform: Any`, `Type: Any`.
- **Scenario**: A task requires `IDE` (File Ops). Dispatch assigns it to `@Worker-Generic`. The actual agent behind Generic is a web chat interface. The task fails.
- **Consequence**: Runtime failure due to capability mismatch. "Generic" cannot mean "Omnipotent".
- **Constructive**: "Generic" usually implies "Least Common Denominator" (Text-in/Text-out), OR it needs dynamic binding.

### ℹ️ Risk 3: Log File Contention
**Location**: §10.2
**Issue**: Single daily log file `Dispatch_Log_{YYYYMMDD}.md`.
- **Observation**: As the system scales to parallel workers (Agent Team), a single markdown file becomes a contention point for write operations.
- **Mitigation**: Acceptable for Pre-Genesis, but mark as technical debt.

---

## 3. Recommendations

### Fix 1: Tiered Logging (Optimization)
Modify §10.1 to exempt or simplify Tier S tasks.

**Proposal**:
> "For **Tier S** tasks, a simplified log entry (Time, Task ID, Worker) is sufficient. Full structured logging is mandatory only for **Tier M/L/XL** tasks."

### Fix 2: Constrain `@Worker-Generic` (Safety)
Explicitly define the *guaranteed* capabilities of Generic, or force a capability check.

**Proposal**:
> Define `@Worker-Generic` defaults to `CHAT` or `CLI` (Text-based). If used for IDE tasks, it must explicitly verify file system access.
> *Alternatively*: Split into `@Worker-Generic-Text` and `@Worker-Generic-Code`.

### Fix 3: Log Rotation (Future Proofing)
Add a note in §10.2:
> "Note: For high volume, logs may be split by Session ID or Hour."

---

## 4. Proposed Action

1. **Accept** Section 10 with the "Tiered Logging" amendment.
2. **Refine** `@Worker-Generic` definition to specify its baseline platform assumptions (recommend: assume `CLI/Text` unless specified).
3. **Merge** changes after these fixes.

---

*"Trust, but verify. Log, but don't drown."*
