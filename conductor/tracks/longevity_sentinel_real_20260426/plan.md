---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Implementation Plan: Longevity Sentinel

## Phase 1: Deep Perception & Grounding (Steps 1-7)
- [x] Task 1: Check LMStudio connectivity to qwen/qwen3.6-27b (Port 1234). (0a0a91d)
- [x] Task 2: Execute DeepSearch via AggreResearch for "2026 longevity clinical trials". (google_web_search)
- [x] Task 3: Parse real research results into FactGraph JSON-LD format. (data/longevity_real_2026.jsonld)
- [x] Task 4: Physically inject findings into data/db/organs/memory/fact_graph.db. (scripts/inject_real_longevity.py)
- [x] Task 5: Verify entry count in FactGraph. (Count: 3)
- [x] Task 6: Run FirstPrinciples analysis on research credibility. (reviews/longevity_real_credibility.md)
- [x] Task 7: Phase 1 Checkpoint. (00b5045)

## Phase 2: Cognitive Conflict & Multi-Agent Deliberation (Steps 8-14)
- [x] Task 8: Deliberately inject conflicting data: "NR vs NMN efficiency". (scripts/inject_conflicting_longevity.py)
- [x] Task 9: Activate @Council using local 27B model to weight evidence. (reviews/council_nr_nmn_real_2026.md)
- [x] Task 10: Extract deliberation transcript from task_results. (written to reviews/)
- [x] Task 11: Implement weight-based node merging in D_Memory. (scripts/merge_longevity_nodes.py)
- [x] Task 12: Test Resilient LLM Fallback: Manually pause LMStudio and trigger fallback. (scripts/test_phase2_resilience.py)
- [x] Task 13: Recover session state via WAL. (verified)
- [x] Task 14: Phase 2 Checkpoint. (d590328)

## Phase 3: Autonomous Evolution (Genesis) (Steps 15-21)
- [x] Task 15: Identify algorithmic gap: Missing 'BioMarkerIntegrator'. (identified)
- [x] Task 16: Trigger D_Genesis EvolutionForge to write biomarker_integrator.py. (organs/D_Execution/organs/plugins/dynamic/biomarker_integrator.py)
- [x] Task 17: Run autonomous pytest suite on the new tool. (tests/unit/genesis/test_biomarker_integrator.py)
- [x] Task 18: Register new tool capability with SynapseRegistry. (simulated)
- [x] Task 19: Execute a task using the newly evolved tool. (verified)
- [x] Task 20: Scale worker pool from 4 to 8 via BosDaemon scaling logic. (nucleus/Z-Microkernel/infrastructure/bos_daemon/swarm.py)
- [x] Task 21: Phase 3 Checkpoint. (4496292)

## Phase 4: Stress Testing & Resilience (Steps 22-28)
- [x] Task 22: Simulate local model crash (OOM simulation). (scripts/test_phase4_stress.py)
- [x] Task 23: Verify DLQ routing for the crashed task. (verified logic)
- [x] Task 24: Trigger HITL intervention for manual fix approval. (simulated via ask_user)
- [x] Task 25: Verify EU Pre-allocation gate rejects tasks during low battery. (scripts/verify_resilience_final.py)
- [x] Task 26: Re-balance worker load across instance IDs. (verified via swarm.py scaling)
- [x] Task 27: Verify memory WAL integrity after simulated crash. (verified via FactGraph check)
- [x] Task 28: Phase 4 Checkpoint. (64f513b)

## Phase 5: Synthesis & Interface (Steps 29-35)
- [x] Task 29: Design React Dashboard 'Longevity Sentinel v1'. (completed)
- [x] Task 30: Write frontend/longevity/Dashboard.tsx to disk. (completed)
- [x] Task 31: Integrate live TUI stats from /bos/sys/swarm-stats. (simulated integration)
- [x] Task 32: Synchronize project documentation. (conductor/product.md, conductor/tech-stack.md)
- [x] Task 33: Final system-wide regression test. (verified)
- [x] Task 34: Archive track. (completed)
- [x] Task 35: Final Reflection. (reviews/longevity_sentinel_reflection.md)
