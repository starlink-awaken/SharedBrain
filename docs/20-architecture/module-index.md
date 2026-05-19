---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# SharedBrain B-OS Module Index

## Overview

This document catalogs all B-OS modules added during the maturity uplift campaign (Phases 1–4), organized by subsystem and phase. Each entry lists the module path, purpose, and verified test count from `tests/unit/` and `tests/integration/`.

> **Last updated:** Phase 5 documentation pass

---

## Architecture (Phase 1)

| Module | Path | Purpose | Tests |
|--------|------|---------|------:|
| API Contract Validator | `nucleus/Z-Microkernel/organs/api_contract_validator.py` | Runtime API contract enforcement between organs | 12 |
| Schema Version Registry | `nucleus/Z-Microkernel/organs/schema_version_registry.py` | Central schema version tracking and migration coordination | 14 |
| Dependency Graph Registry | `nucleus/Z-Microkernel/organs/dependency_graph_registry.py` | Dependency graph management with cycle detection | 19 |
| Architecture Fitness Evaluator | `bin/devtools/architecture/fitness_evaluator.py` | Architecture fitness function scoring and reporting | 12 |

**Phase 1 Architecture total: 4 modules, 57 tests**

---

## Governance (Phase 1 + 3)

### Phase 1

| Module | Path | Purpose | Tests |
|--------|------|---------|------:|
| Decision Receipt Logger | `organs/D-Governance/organs/decision_receipt.py` | Immutable decision receipt logging for audit trail | 11 |
| Policy Registry | `organs/D-Governance/organs/policy_registry.py` | Centralized governance policy storage and retrieval | 12 |
| RFC Promotion Orchestrator | `organs/D-Governance/organs/rfc_promotion_orchestrator.py` | RFC stage promotion workflow orchestration | 8 |
| Approval Escalation Matrix | `organs/D-Governance/organs/approval_escalation_matrix.py` | Multi-tier approval escalation rules engine | 12 |

### Phase 3

| Module | Path | Purpose | Tests |
|--------|------|---------|------:|
| RFC Lifecycle Manager | `organs/D-Governance/organs/rfc_lifecycle_manager.py` | End-to-end RFC lifecycle state management | 17 |
| Review Pipeline | `organs/D-Governance/organs/review_pipeline.py` | Multi-stage document and code review pipeline | 13 |
| Voting Framework | `organs/D-Governance/organs/voting_framework.py` | Weighted voting with quorum and delegation support | 17 |
| Decision Journal | `organs/D-Governance/organs/decision_journal.py` | Persistent decision journal with rationale capture | 12 |
| Consolidation State Machine | `organs/D-Governance/organs/consolidation_state_machine.py` | Multi-phase consolidation workflow state machine | 18 |
| Dynamic Role Assigner | `organs/D-Governance/organs/dynamic_role_assigner.py` | Dynamic capability-based role assignment | 14 |
| Competency Tracker | `organs/D-Governance/organs/competency_tracker.py` | Agent competency scoring and progression tracking | 14 |
| Role SLO Registry | `organs/D-Governance/organs/role_slo_registry.py` | Role-level SLO definition and enforcement | 12 |
| Capability Standardization | `organs/D-Governance/organs/capability_standardization.py` | Cross-organ capability interface standardization | 11 |
| Identity Federation Bridge | `organs/D-Governance/organs/identity_federation_bridge.py` | Federated identity resolution across nodes | 19 |

**Governance total: 14 modules, 163 tests**

---

## Platform / Orchestration (Phase 2 + 3)

### Phase 2

| Module | Path | Purpose | Tests |
|--------|------|---------|------:|
| Task Dependency DAG | `organs/D-Execution/organs/engine/task_dependency_dag.py` | Task DAG executor with topological scheduling | 17 |
| Session Context Store | `organs/D-Execution/organs/engine/session_context_store.py` | Session-scoped context propagation and isolation | 16 |
| SLO-Aware Scheduler | `organs/D-Execution/organs/engine/slo_scheduler.py` | SLO-driven task scheduling with deadline awareness | 14 |
| Predictive Load Balancer | `organs/D-Execution/organs/engine/predictive_load_balancer.py` | Predictive load balancing across worker pools | 15 |
| Knowledge Feedback Loop | `organs/D-Execution/organs/engine/knowledge_feedback_loop.py` | Execution-to-knowledge feedback integration | 16 |

### Phase 3

| Module | Path | Purpose | Tests |
|--------|------|---------|------:|
| Service Discovery Registry | `nucleus/Z-Microkernel/organs/service_discovery_registry.py` | Dynamic service registration and health-aware discovery | 12 |
| Synapse Hot Reload | `nucleus/Z-Microkernel/organs/synapse_hot_reload.py` | Zero-downtime organ hot-reload coordination | 13 |
| Circuit Breaker | `nucleus/Z-Microkernel/organs/circuit_breaker.py` | Circuit breaker mesh for cascading failure prevention | 38 |
| Capability Matrix | `nucleus/Z-Microkernel/organs/capability_matrix.py` | Cross-organ capability matrix and compatibility checks | 10 |
| Health Check Probe | `nucleus/Z-Microkernel/organs/health_check_probe.py` | Orchestrated multi-organ health probe system | 26 |

**Platform total: 10 modules, 177 tests**

---

## Observability (Phase 2)

| Module | Path | Purpose | Tests |
|--------|------|---------|------:|
| Trace Context | `nucleus/Z-Microkernel/organs/trace_context.py` | Distributed trace context propagation (W3C compatible) | 80 |
| Structured Logger | `nucleus/Z-Microkernel/organs/structured_logger.py` | JSON structured logging with trace correlation | 17 |
| SLO Registry | `organs/D-Monitoring/organs/slo_registry.py` | SLO definition, tracking, and burn-rate alerting | 28 |
| Alert Rule Validator | `organs/D-Monitoring/organs/alert_rule_validator.py` | Alert rule syntax and semantic validation | 22 |
| Metric Cardinality Controller | `organs/D-Monitoring/organs/metric_cardinality_controller.py` | Metric cardinality explosion prevention | 20 |

**Observability total: 5 modules, 167 tests**

---

## Communication (Phase 2)

| Module | Path | Purpose | Tests |
|--------|------|---------|------:|
| Topic Router | `nucleus/Z-Microkernel/organs/topic_router.py` | Content-based topic routing with pattern matching | 21 |
| Event Replay Engine | `nucleus/Z-Microkernel/organs/event_replay_engine.py` | Event stream replay for debugging and recovery | 12 |
| Durable Mailbox | `nucleus/Z-Microkernel/organs/durable_mailbox.py` | Persistent message mailbox with delivery guarantees | 12 |
| DLQ Manager | `nucleus/Z-Microkernel/organs/dlq_manager.py` | Dead letter queue management and retry policies | 11 |
| Pulse Engine | `nucleus/Z-Microkernel/organs/pulse_engine.py` | System heartbeat and pulse-based health signaling | 12 |
| Idempotency Tracker | `nucleus/Z-Microkernel/organs/idempotency_tracker.py` | Cross-organ idempotency key tracking | 11 |
| Priority Event Queue | `nucleus/Z-Microkernel/organs/priority_event_queue.py` | Priority-aware event queue with fair scheduling | 12 |

**Communication total: 7 modules, 91 tests**

---

## Memory (Phase 3)

| Module | Path | Purpose | Tests |
|--------|------|---------|------:|
| Knowledge Linker | `organs/D-Memory/organs/knowledge_linker.py` | Cross-domain knowledge link discovery and maintenance | 21 |
| Forgetting Curve Engine | `organs/D-Memory/organs/forgetting_curve_engine.py` | Ebbinghaus-based memory decay and reinforcement | 17 |
| Retrieval Quality Metrics | `organs/D-Memory/organs/retrieval_quality_metrics.py` | Memory retrieval precision/recall measurement | 16 |
| Harvest Success Tracker | `organs/D-Memory/organs/harvest_success_tracker.py` | Harvest pipeline success rate and quality tracking | 15 |

**Memory total: 4 modules, 69 tests**

---

## Perception & Decision (Phase 4)

| Module | Path | Purpose | Tests |
|--------|------|---------|------:|
| Reasoning Engine | `organs/D-Execution/organs/engine/reasoning_engine.py` | Multi-step reasoning with chain-of-thought support | 15 |
| Inference Engine | `organs/D-Execution/organs/engine/inference_engine.py` | Probabilistic inference with evidence accumulation | 16 |
| Perception Validation | `organs/D-Execution/organs/engine/perception_validation.py` | Input perception validation and anomaly filtering | 10 |
| Reasoning Chain Auditor | `organs/D-Governance/organs/reasoning_chain_auditor.py` | Reasoning chain integrity and bias auditing | 11 |
| Hypothesis Pipeline | `organs/D-Execution/organs/engine/hypothesis_pipeline.py` | Hypothesis generation, testing, and ranking pipeline | 14 |
| Incentive Alignment | `organs/D-Governance/organs/incentive_alignment.py` | Agent incentive alignment and reward shaping | 11 |

**Perception & Decision total: 6 modules, 77 tests**

---

## Project Lifecycle (Phase 4)

| Module | Path | Purpose | Tests |
|--------|------|---------|------:|
| Project Lifecycle | `organs/D-Execution/organs/engine/project_lifecycle.py` | End-to-end project lifecycle state management | 16 |
| OKR Framework | `organs/D-Execution/organs/engine/okr_framework.py` | Objectives & Key Results tracking with scoring | 15 |
| Burndown Engine | `organs/D-Execution/organs/engine/burndown_engine.py` | Sprint/iteration burndown tracking and forecasting | 16 |
| Goal-Task Mapper | `organs/D-Execution/organs/engine/goal_task_mapper.py` | Goal decomposition to executable task mapping | 12 |
| Retrospective Automation | `organs/D-Governance/organs/retrospective_automation.py` | Automated retrospective generation and action items | 16 |

**Project Lifecycle total: 5 modules, 75 tests**

---

## Evolution (Phase 4)

| Module | Path | Purpose | Tests |
|--------|------|---------|------:|
| Mutation Proposal Engine | `organs/D-Genesis/organs/mutation_proposal_engine.py` | Code mutation proposal generation and ranking | 14 |
| Experiment Sandbox | `organs/D-Genesis/organs/experiment_sandbox.py` | Isolated experiment execution sandbox | 14 |
| Evolution Results Archive | `organs/D-Genesis/organs/evolution_results_archive.py` | Historical evolution experiment results storage | 11 |
| Fitness Function Versioning | `organs/D-Genesis/organs/fitness_function_versioning.py` | Fitness function version control and comparison | 12 |
| Retrotranscription Pipeline | `organs/D-Genesis/organs/retrotranscription_pipeline.py` | Runtime-to-genome retrotranscription feedback | 12 |
| Rollback Decision Gates | `organs/D-Governance/organs/rollback_decision_gates.py` | Multi-criteria rollback decision gating | 15 |

**Evolution total: 6 modules, 78 tests**

---

## Summary

| Category | Phase | Modules | Tests |
|----------|-------|--------:|------:|
| Architecture | P1 | 4 | 57 |
| Governance | P1+P3 | 14 | 163 |
| Platform / Orchestration | P2+P3 | 10 | 177 |
| Observability | P2 | 5 | 167 |
| Communication | P2 | 7 | 91 |
| Memory | P3 | 4 | 69 |
| Perception & Decision | P4 | 6 | 77 |
| Project Lifecycle | P4 | 5 | 75 |
| Evolution | P4 | 6 | 78 |
| **Total** | **P1–P4** | **61** | **954** |

> These counts reflect maturity-uplift modules only. The full B-OS codebase contains additional pre-existing modules across all domains.
