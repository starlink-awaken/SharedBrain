# ---
# domain: D-Immunity
# layer: test
# status: active
# ---
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

TARGETS = (
    "organs/D-Governance/organs/ai_assisted_committee.py",
    "organs/D-Governance/organs/approval_router.py",
    "organs/D-Governance/organs/rl_cognitive_loop.py",
    "organs/D-Governance/organs/self_contained_cognitive_loop.py",
    "organs/D-Governance/organs/xai_framework.py",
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
    "organs/D-Logos/organs/plugin_system.py",
    "organs/D-Logos/organs/req_manager.py",
    "organs/D-Logos/organs/tool_factory.py",
    "organs/D-Logos/organs/version_control.py",
    "organs/D-Memory/organs/cell_coordinator.py",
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
    "organs/D-Immunity/organs/audit_ledger.py",
    "organs/D-Immunity/organs/immunity_guard_audit.py",
    "organs/D-Immunity/organs/causality_resonance_engine.py",
    "organs/D-Immunity/organs/main_controller.py",
    "organs/D-Monitoring/alerting.py",
    "organs/D-Monitoring/rl_dashboard.py",
    "organs/D-Monitoring/slo_dashboard.py",
    "organs/D-Monitoring/organs/cognitive_trigger.py",
    "organs/D-Monitoring/organs/intelligent_slo_engine.py",
    "organs/D-Monitoring/organs/advanced_anomaly_detector.py",
    "organs/D-Monitoring/organs/alert_aggregator.py",
    "organs/D-Monitoring/organs/topology_3d_renderer.py",
    "organs/D-Monitoring/organs/realtime_dashboard.py",
    "organs/D-Monitoring/organs/grafana_exporter.py",
    "organs/D-Monitoring/organs/alert_router.py",
    "organs/D-Monitoring/organs/anomaly_detector.py",
    "organs/D-Monitoring/organs/prometheus_bridge.py",
    "organs/D-Monitoring/organs/sli_slo_automation.py",
    "organs/D-Monitoring/organs/slo_recorder.py",
    "organs/D-Monitoring/organs/metrics_collector.py",
    "organs/D-Monitoring/organs/trace_integrator.py",
    "organs/D-Monitoring/organs/topology_graph.py",
    "organs/D-Monitoring/organs/sla_calculator.py",
    "organs/D-Monitoring/organs/deep_learning_anomaly_detector.py",
    "organs/D-Monitoring/organs/xai_integration.py",
    "organs/D-Logos/organs/llm_intelligent_assistant.py",
    "organs/D-Genesis/organs/self_healing_engine.py",
)


def test_touched_modules_use_canonical_basemembrane_import() -> None:
    legacy_modules = (
        "nucleus.Z_Microkernel.membrane.base_membrane",
        "nucleus.Z_Microkernel.gateways.base_membrane",
    )
    canonical_module = "nucleus.Z_Microkernel.organs.base_membrane"

    for relative_path in TARGETS:
        contents = (ROOT / relative_path).read_text(encoding="utf-8")
        for legacy_module in legacy_modules:
            assert legacy_module not in contents, (
                f"{relative_path} still uses legacy BaseMembrane path"
            )
        assert canonical_module in contents, (
            f"{relative_path} should import canonical BaseMembrane path"
        )
