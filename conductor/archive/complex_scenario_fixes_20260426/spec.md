---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Specification: Remediation of Complex Execution Scenario Bugs

## Overview
This track addresses three critical defects uncovered during a full-cycle, complex evolution scenario execution (Longevity Sentinel). The issues spanned D_Genesis (EvolutionForge), Agent Daemon lifecycle (instance_id assignment), and Worker capability matching, leading to task deadlocks and execution failures. The goal is to provide permanent architectural fixes for these and implement comprehensive automated regression tests.

## Functional Requirements
- **D_Genesis Async Bridging**: Fix `EvolutionForge` to properly handle asynchronous LLM response objects (e.g., `async_generator` from `OpenAIProvider`) in its synchronous path using `asyncio.run()`, preventing `Async LLM response unsupported` errors.
- **Stable Agent Polling ID**: Modify `AgentDaemonBase` to respect explicitly provided `instance_id` parameters during initialization and registration, ensuring that tasks dispatched to a specific worker's `agent_id` can be claimed reliably.
- **Enhanced ClaudeWorker Capabilities**: Expand the default capabilities of `ClaudeWorker` to include `infra.*` and `knowledge.*`, allowing it to process sub-tasks (like `infra.deployment.*`) generated during complex vision decomposition by the `ArterialOrchestrator`.

## Non-Functional Requirements
- **Resilience**: The fixes must not degrade the performance of the B-OS daemon polling cycle.

## Acceptance Criteria
- `EvolutionForge` successfully synthesizes tools using the local `qwen3.6-27b` model without synchronous execution errors.
- `ClaudeWorker` instances immediately claim their assigned sub-tasks without requiring manual restart or SQLite table manipulation.
- A new automated regression test (`tests/unit/organs/D_Execution/test_complex_scenario_fixes.py`) verifies the correct `instance_id` assignment and basic async bridging logic.
- Manual end-to-end verification confirms successful execution of a multi-phase vision.

## Out of Scope
- Re-architecting the overall Message Bus or URI Router.
- Adding new LLM providers.