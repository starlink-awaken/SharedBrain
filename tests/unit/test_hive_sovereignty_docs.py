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
# Test Hive Sovereignty Docs ≡ Test
# 内涵 ≝ {Test, Hive, Sovereignty, Docs}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestHiveSovereigntyDocs)}
# 功能 ⊢ {Test_Hive, Hive_Sovereignty, Sovereignty_Init}
# =============================================================================


from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
ACTIVE_HIVE_DOCS_PATH = PROJECT_ROOT / "docs/99-internal/05-wip/active"
CHECKLIST_PATH = ACTIVE_HIVE_DOCS_PATH / "release-readiness-checklist.md"
NEXT_PHASE_PLAN_PATH = ACTIVE_HIVE_DOCS_PATH / "20260327-hive-next-phase-plan.md"
REVIEW_TEMPLATE_PATH = ACTIVE_HIVE_DOCS_PATH / "quarterly-review-template.md"
GLOSSARY_PATH = ACTIVE_HIVE_DOCS_PATH / "glossary.md"
DEMOS_README_PATH = PROJECT_ROOT / "docs/archive/legacy_20260428/demos/README.md"
DEMOS_RUN_ALL_PATH = PROJECT_ROOT / "docs/archive/legacy_20260428/demos/RUN_ALL.sh"
DEMO_PACKAGE_PATH = PROJECT_ROOT / "docs/archive/legacy_20260428/demos/tools/DEMO_PACKAGE.md"
DEMO_TOOLS_AGENTS_PATH = PROJECT_ROOT / "docs/archive/legacy_20260428/demos/tools/AGENTS.md"
GOVERNANCE_WORKFLOW_PATH = PROJECT_ROOT / ".github/workflows/architecture-governance.yml"
ROOT_README_PATH = PROJECT_ROOT / "README.md"


def test_release_readiness_checklist_covers_all_five_gates() -> None:
    content = CHECKLIST_PATH.read_text(encoding="utf-8")

    assert "Blueprint Gate" in content
    assert "Architecture Review Gate" in content
    assert "Implementation Readiness Gate" in content
    assert "Verification Gate" in content
    assert "Operational Readiness Gate" in content
    assert "docs/archive/legacy_20260428/demos/README.md" in content
    assert "python docs/archive/legacy_20260428/demos/tools/run_all_demos.py --list" in content
    assert "python docs/archive/legacy_20260428/demos/tools/run_all_demos.py --only governance-cockpit" in content


def test_release_readiness_checklist_records_explicit_blocked_release_state() -> None:
    content = CHECKLIST_PATH.read_text(encoding="utf-8")

    assert "TBD" not in content
    assert "Blocked — integration-candidate only" in content
    assert "未授予风险接受；发布阻塞，直到剩余 gate 证据补齐。" in content
    assert "Prime / Product Sovereign: Pending — blocked until release evidence closes" in content
    assert "Chief Architect: Pending — blocked until release evidence closes" in content
    assert "Governance Owner: Pending — blocked until release evidence closes" in content
    assert "Operations Owner: Pending — blocked until release evidence closes" in content


def test_release_readiness_checklist_routes_to_current_hive_docs_and_acceptance_bundle() -> None:
    content = CHECKLIST_PATH.read_text(encoding="utf-8")

    required_snippets = (
        "docs/99-internal/05-wip/active/20260327-hive-next-phase-plan.md",
        "docs/99-internal/05-wip/active/release-readiness-checklist.md",
        "docs/archive/legacy_20260428/demos/README.md",
        "docs/archive/legacy_20260428/demos/tools/DEMO_PACKAGE.md",
        "tests/integration/test_e2e_pipeline.py",
        "test_full_pipeline_possess_classify_swarm_aggregate",
        "tests/integration/test_acceptance_matrix.py",
        "test_ac3_mcp_server_health",
        "test_ac4_cross_process_result_posting",
        "test_ac5_worker_context_serialization",
        "test_ac6_result_aggregator_markdown",
    )
    for snippet in required_snippets:
        assert snippet in content


def test_release_readiness_checklist_freezes_multimodal_voice_dashboard_validation_bundle() -> None:
    content = CHECKLIST_PATH.read_text(encoding="utf-8")

    required_snippets = (
        "tests/unit/test_voice_session_continuity_join.py",
        "tests/unit/test_voice_session_manager_context_projection.py",
        "tests/unit/test_dashboard.py",
        'python3 -m pytest tests/unit/test_dashboard.py -q --override-ini="addopts=" --timeout=60 -k "voice_session"',
        "last_particle_id",
        "continuity_context",
        "particle / continuity",
    )
    for snippet in required_snippets:
        assert snippet in content


def test_next_phase_plan_routes_to_current_hive_docs_and_seam_rules() -> None:
    content = NEXT_PHASE_PLAN_PATH.read_text(encoding="utf-8")

    required_snippets = (
        "docs/99-internal/05-wip/active/20260327-hive-next-phase-plan.md",
        "docs/99-internal/05-wip/active/release-readiness-checklist.md",
        "docs/99-internal/05-wip/active/glossary.md",
        "docs/99-internal/05-wip/active/quarterly-review-template.md",
        "surface != truth",
        "ingress != ownership",
        "continuity != silent fallback",
        "runtime replay owner",
    )
    for snippet in required_snippets:
        assert snippet in content


def test_next_phase_plan_records_multimodal_observability_baseline() -> None:
    content = NEXT_PHASE_PLAN_PATH.read_text(encoding="utf-8")

    required_snippets = (
        "tests/unit/test_voice_session_continuity_join.py",
        "tests/unit/test_voice_session_manager_context_projection.py",
        'python3 -m pytest tests/unit/test_dashboard.py -q --override-ini="addopts=" --timeout=60 -k "voice_session"',
        "last_particle_id",
        "continuity_context",
        "particle / continuity",
        "ResultBus callback",
    )
    for snippet in required_snippets:
        assert snippet in content


def test_architecture_governance_workflow_validates_actual_hive_release_docs_and_blocks_tbd() -> None:
    content = GOVERNANCE_WORKFLOW_PATH.read_text(encoding="utf-8")

    required_validations = (
        "python organs/D-Logos/organs/context_compiler.py --validate "
        "docs/20-architecture/40-vnext-layer-model.md",
        "python organs/D-Logos/organs/context_compiler.py --validate "
        "docs/20-architecture/41-hive-continuum-contract-map.md",
        "python organs/D-Logos/organs/context_compiler.py --validate "
        "docs/20-architecture/42-semantic-physical-mapping-matrix.md",
        "python organs/D-Logos/organs/context_compiler.py --validate "
        "docs/99-internal/05-wip/active/release-readiness-checklist.md",
        "python organs/D-Logos/organs/context_compiler.py --validate "
        "docs/99-internal/05-wip/active/20260327-hive-next-phase-plan.md",
        "python organs/D-Logos/organs/context_compiler.py --validate "
        "docs/99-internal/05-wip/active/quarterly-review-template.md",
        "python organs/D-Logos/organs/context_compiler.py --validate "
        "docs/99-internal/05-wip/active/glossary.md",
    )
    for command in required_validations:
        assert command in content

    assert "python3 bin/metadata_audit.py --strict" in content
    assert "grep -n \"TBD\" docs/99-internal/05-wip/active/release-readiness-checklist.md" in content
    assert "Release readiness checklist still contains TBD placeholders." in content


def test_architecture_governance_workflow_runs_governance_cockpit_release_smoke() -> None:
    content = GOVERNANCE_WORKFLOW_PATH.read_text(encoding="utf-8")

    assert (
        "python3 -m pytest tests/integration/test_governance_cockpit_release_smoke.py "
        "-q --override-ini=\"addopts=\" --timeout=60"
    ) in content


def test_architecture_governance_workflow_runs_e2e_pipeline_acceptance_with_isolated_bos_root() -> None:
    content = GOVERNANCE_WORKFLOW_PATH.read_text(encoding="utf-8")

    assert "tmpdir=$(mktemp -d)" in content
    assert "BOS_ROOT=\"$tmpdir\" python3 -m pytest tests/integration/test_e2e_pipeline.py" in content
    assert "test_full_pipeline_possess_classify_swarm_aggregate" in content
    assert "rm -rf \"$tmpdir\"" in content


def test_architecture_governance_workflow_runs_acceptance_matrix_anchor() -> None:
    content = GOVERNANCE_WORKFLOW_PATH.read_text(encoding="utf-8")

    assert "python3 -m pytest tests/integration/test_acceptance_matrix.py" in content
    assert "test_ac3_mcp_server_health" in content
    assert "test_ac4_cross_process_result_posting" in content
    assert "test_ac5_worker_context_serialization" in content
    assert "test_ac6_result_aggregator_markdown" in content


def test_architecture_governance_workflow_runs_multimodal_surface_anchor() -> None:
    content = GOVERNANCE_WORKFLOW_PATH.read_text(encoding="utf-8")

    assert "tests/unit/test_voice_session_continuity_join.py" in content
    assert "tests/unit/test_voice_session_manager_context_projection.py" in content
    assert 'tests/unit/test_dashboard.py -q --override-ini="addopts=" --timeout=60 -k "voice_session"' in content


def test_root_readme_links_current_hive_continuum_entrypoint() -> None:
    content = ROOT_README_PATH.read_text(encoding="utf-8")

    assert "./docs/99-internal/05-wip/active/20260327-hive-next-phase-plan.md" in content
    assert "当前主线实施项目" in content


def test_demos_readme_includes_copy_paste_governance_cockpit_flow() -> None:
    content = DEMOS_README_PATH.read_text(encoding="utf-8")

    assert "Governance Cockpit Copy-Paste Flow" in content
    assert "bos governance cockpit \\" in content
    assert "python docs/archive/legacy_20260428/demos/tools/governance_cockpit_demo_flow.py /tmp/cockpit-demo" in content
    assert "python docs/archive/legacy_20260428/demos/tools/governance_cockpit_demo_runner.py /tmp/cockpit-demo" in content
    assert "local_possession / local_command" in content
    assert "/tmp/cockpit-demo/consumer-analysis/analysis/artifacts/consumer-summary.html" in content


def test_demos_run_all_shell_mentions_unified_governance_cockpit_runner() -> None:
    content = DEMOS_RUN_ALL_PATH.read_text(encoding="utf-8")

    assert "governance cockpit 内置验证 step" in content
    assert "python docs/archive/legacy_20260428/demos/tools/run_all_demos.py" in content
    assert "--list" in content
    assert "--only <step>" in content


def test_demos_tools_agents_routes_governance_cockpit_runner_entrypoints_without_dead_docs_links() -> None:
    content = DEMO_TOOLS_AGENTS_PATH.read_text(encoding="utf-8")

    assert "python3 docs/archive/legacy_20260428/demos/tools/run_all_demos.py --list" in content
    assert "python3 docs/archive/legacy_20260428/demos/tools/run_all_demos.py --only governance-cockpit" in content
    assert "python docs/archive/legacy_20260428/demos/tools/governance_cockpit_demo_flow.py /tmp/cockpit-demo" in content
    assert "python docs/archive/legacy_20260428/demos/tools/governance_cockpit_demo_runner.py /tmp/cockpit-demo" in content
    assert "docs/archive/legacy_20260428/demos/README.md" in content
    assert "docs/30-user-guides/36-governance-cockpit-demo.md" not in content


def test_demo_package_mentions_governance_cockpit_step_and_artifacts() -> None:
    content = DEMO_PACKAGE_PATH.read_text(encoding="utf-8")

    assert "Unified runner" in content
    assert "python docs/archive/legacy_20260428/demos/tools/run_all_demos.py" in content
    assert "python docs/archive/legacy_20260428/demos/tools/run_all_demos.py --list" in content
    assert "python docs/archive/legacy_20260428/demos/tools/run_all_demos.py --only governance-cockpit" in content
    assert "bash docs/archive/legacy_20260428/demos/RUN_ALL.sh --list" in content
    assert "bash docs/archive/legacy_20260428/demos/RUN_ALL.sh --only governance-cockpit" in content
    assert "governance-cockpit" in content
    assert "consumer-summary.html" in content
    assert "consumer-summary.json" in content
    assert "local_possession" in content
    assert "local_command" in content


def test_quarterly_review_template_covers_maturity_metrics_and_decisions() -> None:
    content = REVIEW_TEMPLATE_PATH.read_text(encoding="utf-8")

    assert "Type: LeafNavigator" in content
    assert "Layer: L1" in content
    assert "Domain: docs" in content
    assert "## 🗺️ 位置与职责" in content
    assert "## 📁 路由表" in content
    assert "## ✍️ 操作规范" in content
    assert "## 🔗 依赖关系" in content
    assert "## ✅ 验证与测试" in content
    assert "## 📚 文档位置" in content
    assert "## 🔄 如何更新本文件" in content
    assert "运行成熟度" in content
    assert "指标回顾" in content
    assert "风险接受与未完成项" in content
    assert "下季度决策" in content


def test_hive_glossary_is_a_valid_navigator_and_freezes_governance_terms() -> None:
    content = GLOSSARY_PATH.read_text(encoding="utf-8")

    assert "Type: LeafNavigator" in content
    assert "Layer: L1" in content
    assert "Domain: docs" in content
    assert "## 🗺️ 位置与职责" in content
    assert "## 📁 路由表" in content
    assert "## ✍️ 操作规范" in content
    assert "## 🔗 依赖关系" in content
    assert "## ✅ 验证与测试" in content
    assert "## 📚 文档位置" in content
    assert "## 🔄 如何更新本文件" in content
    assert "Node Identity" in content
    assert "Collective Orchestration" in content
    assert "FREEZE" in content
    assert "DOWNGRADE" in content
    assert "RECLAIM" in content
    assert "RESTORE" in content


def test_hive_glossary_freezes_control_plane_posture() -> None:
    content = GLOSSARY_PATH.read_text(encoding="utf-8")

    assert "Control-Plane Posture" in content
    assert "gate_mode = opt_in" in content
    assert "default_behavior_without_envelope = pass_through" in content
    assert "execution_fallback_mode = explicit_only" in content
    assert "bos://execution/swarm/governance_action" in content


def test_active_plan_and_release_checklist_freeze_control_plane_posture() -> None:
    plan_content = NEXT_PHASE_PLAN_PATH.read_text(encoding="utf-8")
    checklist_content = CHECKLIST_PATH.read_text(encoding="utf-8")

    assert "execution_fallback_mode = explicit_only" in plan_content
    assert "gate_mode = opt_in" in plan_content
    assert "daemon control-plane posture" in checklist_content
    assert "default_behavior_without_envelope = pass_through" in checklist_content
