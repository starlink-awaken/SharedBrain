from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-GN01-01_differentiation_protocol.md
Layer: L3
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================

"""Z-Spore Engine — Agent runtime modules.

Module classification:
  core/      : cognitive_bus, cognitive_gateway, membrane_gateway, agent_daemon_base
  workers/   : universal_worker, copilot_worker, gemini_worker, opencode_worker, kiro_adapter
  adapters/  : llm_adapter, synapse_hub, bos_agent_router_bridge, a2a_protocol
  telemetry/ : health_check, metrics, resource_telemetry, performance_benchmark, leviathan_dashboard
  services/  : task_manager, ils_engine, uri_router, capability_registry,
               archetype_distiller, causality_resonance_engine, primordial_toolkit, refinement_daemon
  utils/     : rwlock, env_resolver, context_compressor, compute_harvester,
               vector_indexer, sync_usage_to_eu, worker_profile, mutation_validator
"""
