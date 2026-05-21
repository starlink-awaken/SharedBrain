from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test M4 Basemembrane Import Hygiene ≡ Test
# 内涵 ≝ {Test, M4, Basemembrane, Import, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestM4BasemembraneImportHygiene)}
# 功能 ⊢ {Test_M4, M4_Basemembrane, Basemembrane_Init}
# =============================================================================

# ---
# domain: D-Immunity
# layer: test
# status: active
# ---

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

TARGETS = (
    "organs/D_Governance/organs/governance/consensus/ai_assisted_committee.py",
    "organs/D_Governance/organs/voting/approval_router.py",
    "organs/D_Governance/organs/cognitive/rl_cognitive_loop.py",
    "organs/D_Governance/organs/cognitive/self_contained_cognitive_loop.py",
    "organs/D_Governance/organs/xai/xai_framework.py",
    "organs/D-Logos/demo.py",
    "organs/D-Logos/organs/alignment_engine.py",
    "organs/D-Logos/organs/diff_analyzer.py",
    "organs/D-Logos/organs/doc_extractor.py",
    "organs/D-Logos/organs/doc_generator.py",
    "organs/D-Logos/organs/doc_type_validator.py",
    "organs/D-Logos/organs/fault_tolerance_policy.py",
    "organs/D-Logos/organs/impl_scanner.py",
    "organs/D-Logos/organs/meta_evolve.py",
    "organs/D-Logos/organs/meta_validate.py",
    "organs/D-Logos/organs/meta_validate_benchmark.py",
    "organs/D-Logos/organs/pipeline.py",
    "organs/D-Logos/organs/req_manager.py",
    "organs/D-Logos/organs/tool_factory.py",
    "organs/D-Logos/organs/version_control.py",
    "organs/D-Memory/organs/cell_coordinator/coordinator.py",
    "organs/D-Memory/organs/archetype_loader.py",
    "organs/D-Memory/organs/checkpoint_manager.py",
    "organs/D-Memory/organs/config.py",
    "organs/D_Economy/organs/energy_distributor.py",
    "organs/D-Memory/organs/cross_domain_analyzer.py",
    "organs/D-Memory/organs/embedding_engine.py",
    "organs/D-Memory/organs/enhanced_session.py",
    "organs/D-Memory/organs/fact_graph.py",
    "organs/D-Memory/organs/fact_graph_index.py",
    "organs/D-Memory/organs/graph/closure_table_index.py",
    "organs/D-Memory/organs/graph/fact_index.py",
    "organs/D-Memory/organs/harvest_scheduler.py",
    "organs/D-Memory/organs/holo_memory.py",
    "organs/D-Memory/organs/holo_memory_api.py",
    "organs/D-Memory/organs/information_pipeline.py",
    "organs/D-Memory/organs/knowledge_distiller.py",
    "organs/D-Memory/organs/knowledge_graph_engine.py",
    "organs/D-Memory/organs/knowledge_sync.py",
    "organs/D-Memory/organs/main_controller.py",
    "organs/D-Memory/organs/memory_gateway.py",
    "organs/D-Memory/organs/memory_manager.py",
    "organs/D-Memory/organs/memory_synapse_adapter.py",
    "organs/D-Memory/organs/nks/agent_file_system.py",
    "organs/D-Memory/organs/nks/axiom_extractor.py",
    "organs/D-Memory/organs/nks/code_extractor.py",
    "organs/D-Memory/organs/nks/doc_extractor.py",
    "organs/D-Memory/organs/nks/graph_store.py",
    "organs/D-Memory/organs/nks/graphusion_engine.py",
    "organs/D-Memory/organs/nks/impact_analyzer.py",
    "organs/D-Memory/organs/nks/incremental_indexer.py",
    "organs/D-Memory/organs/nks/monitor.py",
    "organs/D-Memory/organs/nks/parallel_extractor.py",
    "organs/D-Memory/organs/nks/policy_parser.py",
    "organs/D-Memory/organs/nks/query_cache.py",
    "organs/D-Memory/organs/nks/query_engine.py",
    "organs/D-Memory/organs/nks/semantic_search.py",
    "organs/D-Memory/organs/nks/smart_test_selector.py",
    "organs/D-Memory/organs/nks/tree_sitter_extractor.py",
    "organs/D-Memory/organs/nks_task_planner.py",
    "organs/D-Memory/organs/output_reshaper.py",
    "organs/D-Memory/organs/query_optimizer.py",
    "organs/D-Memory/organs/role_cache.py",
    "organs/D-Memory/organs/role_manager.py",
    "organs/D-Memory/organs/role_memory_manager.py",
    "organs/D-Memory/organs/role_runtime_state_sqlite.py",
    "organs/D-Memory/organs/role_storage.py",
    "organs/D-Memory/organs/services/context_sandbox.py",
    "organs/D-Memory/organs/services/memory_sifter.py",
    "organs/D-Memory/organs/session_adapter.py",
    "organs/D-Memory/organs/session_energy.py",
    "organs/D-Memory/organs/session_storage.py",
    "organs/D-Memory/organs/smart_cache.py",
    "organs/D-Memory/organs/sync_engine.py",
    "organs/D-Memory/organs/unified_memory_api.py",
    "organs/D-Memory/organs/vector_memory_gateway.py",
    "organs/D-Memory/organs/version_control.py",
    "organs/D-Memory/tools/migration/migration_toolkit.py",
    "organs/D-Immunity/organs/quantum_safe_crypto.py",
    "organs/D-Immunity/organs/crypto_integration.py",
    "organs/D-Immunity/organs/reflection_engine.py",
    "organs/D-Immunity/organs/metabolic_lock.py",
    "organs/D-Immunity/organs/l0_genome/signature_validator.py",
    "organs/D-Immunity/organs/static/architecture_validator.py",
    "organs/D-Immunity/organs/bayesian_updater.py",
    "organs/D-Immunity/organs/health_check.py",
    "organs/D-Immunity/organs/matrix_models.py",
    "organs/D-Immunity/organs/codexbar_telemetry.py",
    "organs/D-Immunity/organs/resource_lock.py",
    "organs/D-Immunity/organs/runtime_call_tracker.py",
    "organs/D-Immunity/organs/self_healer.py",
    "organs/D-Immunity/organs/healer.py",
    "organs/D-Immunity/organs/l0_genome/interceptor.py",
    "organs/D-Immunity/organs/behavioral_fingerprint.py",
    "organs/D-Immunity/organs/permission_checker.py",
    "organs/D-Immunity/organs/_shield_mixin.py",
    "organs/D-Immunity/organs/rbac.py",
    "organs/D-Immunity/organs/static/compliance_monitor.py",
    "organs/D-Immunity/organs/monitoring/report_generator.py",
    "organs/D-Immunity/organs/persistent_rate_limiter.py",
    "organs/D-Immunity/organs/secret_shield.py",
    "organs/D-Immunity/organs/security_manager.py",
    "organs/D-Immunity/organs/monitoring/metrics_collector.py",
    "organs/D-Immunity/organs/immunity_guard_threat.py",
    "organs/D-Immunity/organs/static/violation_mapper.py",
    "organs/D-Immunity/organs/resource_telemetry.py",
    "organs/D-Immunity/organs/monitoring/agent_monitor.py",
    "organs/D-Immunity/organs/redis_backends.py",
    "organs/D-Immunity/organs/static/governance_rules.py",
    "organs/D-Immunity/organs/immunity_guard.py",
    "organs/D-Immunity/organs/intent_auditor.py",
    "organs/D-Immunity/organs/_witness_mixin.py",
    "organs/D-Immunity/organs/monitoring/alert_manager.py",
    "organs/D-Immunity/organs/matrix_core.py",
    "organs/D-Immunity/organs/role_audit_logger.py",
    "organs/D-Immunity/organs/devil_audit_gate.py",
    "organs/D-Immunity/organs/permission_guard.py",
    "organs/D-Immunity/organs/audit_ledger/ledger.py",
    "organs/D-Immunity/organs/immunity_guard_audit.py",
    "organs/D-Immunity/organs/causality_resonance_engine.py",
    "organs/D-Immunity/organs/main_controller.py",
    "organs/D_Excretion/organs/gc/universal_gc_scanner.py",
    "organs/D_Excretion/organs/lifecycle/lysosome.py",
    "organs/D_Excretion/organs/distillation/knowledge_distillation_pipeline.py",
    "organs/D_Excretion/organs/archiving/archive_policy.py",
    "organs/D-Excretion/organs/cross_domain_dependency_analyzer.py",
    "organs/D_Excretion/organs/archiving/archive_manager.py",
    "organs/D_Excretion/organs/lifecycle/lifecycle_engine.py",
    "organs/D_Excretion/organs/distillation/distiller_daemon.py",
    "organs/D_Excretion/organs/archiving/tiered_storage.py",
    "organs/D_Excretion/organs/gc/incremental_gc.py",
    "organs/D_Excretion/organs/archiving/lesson_cache.py",
    "organs/D_Excretion/organs/gc/gc_engine.py",
    "organs/D_Excretion/organs/archiving/archive_index.py",
    "organs/D_Excretion/organs/gc/garbage_collector.py",
    "organs/D_Excretion/organs/gc/ai_predictive_cleanup.py",
    "organs/D_Excretion/organs/distillation/knowledge_distiller.py",
    "organs/D_Excretion/organs/lifecycle/lysosome_protocol.py",
    "organs/D-Gateway/mcp_server/server.py",
    "organs/D-Gateway/organs/a2a_transport.py",
    "organs/D-Gateway/organs/api_gateway.py",
    "organs/D-Gateway/organs/cross_node_router.py",
    "organs/D-Gateway/organs/cross_node_synapse.py",
    "organs/D-Gateway/organs/dht_routing_table.py",
    "organs/D-Gateway/organs/discovery/dht_routing.py",
    "organs/D-Gateway/organs/discovery/peer_discovery.py",
    "organs/D-Gateway/organs/federated_healing_bridge.py",
    "organs/D-Gateway/organs/federation_router.py",
    "organs/D-Gateway/organs/holo_memory_injector.py",
    "organs/D-Gateway/organs/integrations.py",
    "organs/D-Gateway/organs/interfaces.py",
    "organs/D-Gateway/organs/knowledge_injector.py",
    "organs/D-Gateway/organs/mcp_server.py",
    "organs/D-Gateway/organs/memory_sync.py",
    "organs/D-Gateway/organs/nks_mcp_bridge.py",
    "organs/D-Gateway/organs/node_identity.py",
    "organs/D-Gateway/organs/oauth2_server.py",
    "organs/D-Gateway/organs/p2p_discovery.py",
    "organs/D-Gateway/organs/peer_discovery.py",
    "organs/D-Gateway/organs/plugin_market_api.py",
    "organs/D-Gateway/organs/possession_manager.py",
    "organs/D-Gateway/organs/rate_limiter.py",
    "organs/D-Gateway/organs/redis_message_queue.py",
    "organs/D-Gateway/organs/soul_handshake.py",
    "organs/D-Gateway/organs/synapse_link.py",
    "organs/D-Gateway/organs/ws_server.py",
    "organs/D-Monitoring/alerting.py",
    "organs/D-Monitoring/rl_dashboard.py",
    "organs/D-Monitoring/slo_dashboard.py",
    "organs/D_Monitoring/organs/alerting/cognitive_trigger.py",
    "organs/D_Monitoring/organs/slos/intelligent_slo_engine.py",
    "organs/D_Monitoring/organs/alert_engines/advanced_anomaly_detector.py",
    "organs/D_Monitoring/organs/alerting/alert_aggregator.py",
    "organs/D_Monitoring/organs/topology/topology_3d_renderer.py",
    "organs/D-Monitoring/organs/realtime_dashboard.py",
    "organs/D_Monitoring/organs/exporters/grafana_exporter.py",
    "organs/D_Monitoring/organs/alerting/alert_router.py",
    "organs/D_Monitoring/organs/alert_engines/anomaly_detector.py",
    "organs/D_Monitoring/organs/exporters/prometheus_bridge.py",
    "organs/D_Monitoring/organs/slos/sli_slo_automation.py",
    "organs/D_Monitoring/organs/slos/slo_recorder.py",
    "organs/D_Monitoring/organs/exporters/metrics_collector.py",
    "organs/D_Monitoring/organs/tracing/trace_integrator.py",
    "organs/D_Monitoring/organs/topology/topology_graph.py",
    "organs/D_Monitoring/organs/slos/sla_calculator.py",
    "organs/D_Monitoring/organs/alert_engines/deep_learning_anomaly_detector.py",
    "organs/D-Monitoring/organs/xai_integration.py",
    "organs/D-Logos/organs/llm_intelligent_assistant.py",
    "organs/D-Genesis/organs/self_healing_engine.py",
    "nucleus/Z-Microkernel/organs/__init__.py",
    "nucleus/Z-Microkernel/gateways/__init__.py",
    "nucleus/Z-Microkernel/mesh/discovery/node_registry.py",
)

PLAIN_WRAPPER_TARGETS = frozenset(
    {
        "organs/D-Immunity/organs/codexbar_telemetry.py",
        "organs/D-Immunity/organs/resource_telemetry.py",
    }
)


def test_touched_modules_use_canonical_basemembrane_import() -> None:
    legacy_modules = (
        "nucleus.Z_Microkernel.membrane.base_membrane",
        "nucleus.Z_Microkernel.gateways.base_membrane",
        "nucleus.Z_Spore.init.base_membrane",
    )
    canonical_module = "nucleus.Z_Microkernel.organs.base_membrane"

    for relative_path in TARGETS:
        contents = (ROOT / relative_path).read_text(encoding="utf-8")
        for legacy_module in legacy_modules:
            assert legacy_module not in contents, (
                f"{relative_path} still uses legacy BaseMembrane path: {legacy_module}"
            )
        if relative_path not in PLAIN_WRAPPER_TARGETS:
            assert canonical_module in contents, (
                f"{relative_path} should import canonical BaseMembrane path"
            )


def test_no_legacy_basemembrane_import_patterns() -> None:
    """Regression test: Ensure no legacy BaseMembrane import patterns exist."""
    legacy_patterns = [
        "from nucleus.Z_Microkernel.membrane import base_membrane",
        "from nucleus.Z_Microkernel.gateways import base_membrane",
        "from nucleus.Z_Spore.init import base_membrane",
        "import nucleus.Z_Microkernel.membrane.base_membrane",
        "import nucleus.Z_Microkernel.gateways.base_membrane",
        "import nucleus.Z_Spore.init.base_membrane",
    ]

    for relative_path in TARGETS:
        contents = (ROOT / relative_path).read_text(encoding="utf-8")
        for pattern in legacy_patterns:
            assert pattern not in contents, (
                f"{relative_path} contains legacy import pattern: {pattern}"
            )


def test_canonical_basemembrane_import_present() -> None:
    """Regression test: Ensure canonical BaseMembrane import is present in all target files."""
    canonical_import_variations = [
        "from nucleus.Z_Microkernel.organs import base_membrane",
        "from nucleus.Z_Microkernel.organs.base_membrane import",
        "import nucleus.Z_Microkernel.organs.base_membrane",
    ]

    for relative_path in TARGETS:
        contents = (ROOT / relative_path).read_text(encoding="utf-8")
        has_canonical_import = any(pattern in contents for pattern in canonical_import_variations)
        if relative_path not in PLAIN_WRAPPER_TARGETS:
            assert has_canonical_import, (
                f"{relative_path} should have at least one canonical BaseMembrane import pattern"
            )


def test_no_mixed_import_styles() -> None:
    """Regression test: Ensure files don't mix legacy and canonical imports."""
    for relative_path in TARGETS:
        contents = (ROOT / relative_path).read_text(encoding="utf-8")

        # Check for any legacy pattern
        has_legacy = any(pattern in contents for pattern in [
            "nucleus.Z_Microkernel.membrane.base_membrane",
            "nucleus.Z_Microkernel.gateways.base_membrane",
            "nucleus.Z_Spore.init.base_membrane",
        ])

        # If legacy exists, canonical should also exist (but this should fail the test)
        if has_legacy:
            has_canonical = "nucleus.Z_Microkernel.organs.base_membrane" in contents
            assert not has_canonical or not has_legacy, (
                f"{relative_path} mixes legacy and canonical BaseMembrane imports. "
                "Use only canonical: nucleus.Z_Microkernel.organs.base_membrane"
            )


def test_basemembrane_import_not_using_aliases() -> None:
    """Regression test: Ensure BaseMembrane imports don't use obscure aliases."""
    suspicious_patterns = [
        "from nucleus.Z_Microkernel.organs import base_membrane as bm",
        "from nucleus.Z_Microkernel.organs import base_membrane as BaseBM",
        "from nucleus.Z_Microkernel.organs import base_membrane as membrane",
    ]

    for relative_path in TARGETS:
        contents = (ROOT / relative_path).read_text(encoding="utf-8")
        for pattern in suspicious_patterns:
            # Allow some flexibility but warn about problematic aliases
            if pattern in contents:
                # Check if there's a comment explaining the alias
                lines = contents.split('\n')
                for i, line in enumerate(lines):
                    if pattern in line:
                        # Look back for a comment on the same line or previous line
                        if ' #' not in line and (i == 0 or ' #' not in lines[i-1]):
                            raise AssertionError(
                                f"{relative_path}:{i+1} uses BaseMembrane alias without explanation: "
                                f"{pattern.strip()}"
                            )
