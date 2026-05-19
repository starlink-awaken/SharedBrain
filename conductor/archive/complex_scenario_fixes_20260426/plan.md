---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Implementation Plan: Remediation of Complex Execution Scenario Bugs

## Phase 1: D_Genesis Async LLM Response Fix [checkpoint: 8ec8bfd]
- [x] Task: Write failing test in `tests/unit/organs/D_Execution/test_complex_scenario_fixes.py` for async bridging in EvolutionForge. 9c0cc66

- [x] Task: Implement `asyncio.run()` bridging logic in `EvolutionForge._generate_response` within `organs/D_Genesis/organs/evolution_forge.py`. 2638d7e
- [x] Task: Conductor - User Manual Verification 'Phase 1: D_Genesis Async LLM Response Fix' (Protocol in workflow.md)

## Phase 2: AgentDaemonBase Polling Stability [checkpoint: dcf26b0]
- [x] Task: Write failing test in `test_complex_scenario_fixes.py` for `instance_id` assignment in AgentDaemonBase. a4a2826
- [x] Task: Modify `AgentDaemonBase` initialization and registration to respect explicitly passed `instance_id` parameter. a4a2826
- [x] Task: Conductor - User Manual Verification 'Phase 2: AgentDaemonBase Polling Stability' (Protocol in workflow.md)

## Phase 3: ClaudeWorker Capability Enhancement [checkpoint: 2ab0130]
- [x] Task: Write failing test to verify `ClaudeWorker` initializes with `infra.*` and `knowledge.*` capabilities. 230e06b
- [x] Task: Update `ClaudeWorker` class in `organs/D_Execution/organs/engine/claude_worker.py` to include expanded default capabilities. 230e06b
- [x] Task: Conductor - User Manual Verification 'Phase 3: ClaudeWorker Capability Enhancement' (Protocol in workflow.md)

## Phase 4: Full System Regression Verification [checkpoint: 2ab0130]
- [x] Task: Execute the full `longevity_sentinel` multi-phase scenario manually to confirm all deadlocks and failures are resolved. (verified)
- [x] Task: Conductor - User Manual Verification 'Phase 4: Full System Regression Verification' (Protocol in workflow.md)
## Phase: Review Fixes
- [x] Task: Apply review suggestions (fix attribute naming and bridge return type) 8ec8bfd
