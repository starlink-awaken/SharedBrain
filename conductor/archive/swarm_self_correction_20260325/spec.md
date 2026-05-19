---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Specification: Swarm Self-Correction (Hive Immune RCA) - (TRK-042-EVO)

## Overview
Implement the "Swarm Self-Correction" mechanism for Epoch Omega. When a node's local task execution fails, it will automatically broadcast an "Emergency Audit Request" to high-reputation '@Devil' nodes in the swarm to perform distributed Root-Cause Analysis (RCA) and generate a 'Hive Fix'.

## Functional Requirements
- **Targeted Expert Audit**:
    - Implement `ExpertDiscovery` to find neighbors with specialized `SecurityAudit` or `@Devil` reputation tags.
    - Logic: Select Top 3 'Devil' nodes for the audit request.
- **Emergency Audit Request (EAR)**:
    - Trigger: Local `SynthesisEngine` (TRK-030) or `SubAgentRunner` (TRK-034) reports a hard failure.
    - Payload: Exception type, Traceback message, and the failing Code Snippet.
- **Hive RCA Engine**:
    - Auditor nodes receive the EAR and utilize their local LLM (Gateway) to perform a \"Post-Mortem Analysis\".
    - Auditor returns a `HiveFixPackage` containing the suspected root cause and a suggested Python patch.
- **Self-Healing Integration**:
    - If Hive Fix confidence > 0.9: Trigger `HotLoader` auto-injection.
    - Else: Apply `Safe Quarantine` (block the organ) and notify the operator via TUI.
- **Neural Red Alert (TUI)**:
    - Trigger a visual alert state in `bin/bos_cli/tui/app.py` during an active EAR lifecycle.

## Non-Functional Requirements
- **Isolation**: Auditors MUST execute the EAR analysis in a read-only process sandbox.
- **Privacy**: Code snippets sent in EAR must be stripped of any `private` tagged data.

## Acceptance Criteria
- [ ] A simulated failure in Node A triggers an EAR to Node B.
- [ ] Node B (Auditor) returns a valid root-cause explanation.
- [ ] TUI displays \"RED ALERT: Swarm Audit in Progress\" during the event.

## Out of Scope
- Full swarm-wide consensus on the fix (Expert-based award is sufficient for MVP).
- Automated remediation of hardware-level failures (OS/RAM).
