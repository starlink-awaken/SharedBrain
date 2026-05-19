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
# Test Metadata Audit Base Membrane ≡ Test
# 内涵 ≝ {Test, Metadata, Audit, Base, Membrane}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestMetadataAuditBaseMembrane)}
# 功能 ⊢ {Test_Metadata, Metadata_Audit, Audit_Init}
# =============================================================================

# ---
# domain: D-Immunity
# layer: test
# status: active
# ---

from pathlib import Path

from bin import metadata_audit


def test_metadata_audit_accepts_documented_base_membrane_aliases(tmp_path: Path) -> None:
    allowed = tmp_path / "allowed.py"
    allowed.write_text(
        "from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane\n",
        encoding="utf-8",
    )

    legacy_membrane = tmp_path / "legacy_membrane.py"
    legacy_membrane.write_text(
        "from nucleus.Z_Microkernel.membrane.base_membrane import BaseMembrane\n",
        encoding="utf-8",
    )

    legacy_gateways = tmp_path / "legacy_gateways.py"
    legacy_gateways.write_text(
        "from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane\n",
        encoding="utf-8",
    )

    violations = metadata_audit.check_non_canonical_membrane_imports([str(tmp_path)])

    assert not any("allowed.py" in violation for violation in violations)
    assert any("legacy_gateways.py" in violation for violation in violations)
    assert any("legacy_membrane.py" in violation for violation in violations)


def test_metadata_audit_allows_documented_root_worker_entrypoint(monkeypatch) -> None:
    monkeypatch.chdir(Path(metadata_audit.__file__).resolve().parents[1])

    unauthorized = metadata_audit.scan_root()

    assert all(path.name != "start_worker.py" for path in unauthorized)


def test_metadata_audit_accepts_current_canonical_basemembrane_imports(monkeypatch) -> None:
    monkeypatch.chdir(Path(metadata_audit.__file__).resolve().parents[1])

    violations = metadata_audit.check_non_canonical_membrane_imports(["organs"])

    assert not any("organs/D-Governance/organs/family_hive.py" in violation for violation in violations)
    assert not any(
        "organs/D-Execution/organs/engine/result_bus.py" in violation for violation in violations
    )
    assert not any(
        "organs/D-Continuity/organs/session/session_sync.py" in violation for violation in violations
    )


def test_metadata_audit_allows_documented_dcontinuity_shared_session_seams(
    monkeypatch,
) -> None:
    monkeypatch.chdir(Path(metadata_audit.__file__).resolve().parents[1])

    violations = metadata_audit.check_cross_organ_imports(["organs"])

    assert not any("dvoice → dcontinuity" in violation for violation in violations)


def test_metadata_audit_dextension_internal_imports_do_not_route_via_dexecution(
    monkeypatch,
) -> None:
    monkeypatch.chdir(Path(metadata_audit.__file__).resolve().parents[1])

    violations = metadata_audit.check_cross_organ_imports(["organs"])
    forbidden_files = [
        "organs/D-Extension/organs/core/extension_interface.py",
        "organs/D-Extension/organs/core/extension_loader.py",
        "organs/D-Extension/organs/core/extension_manager.py",
        "organs/D-Extension/organs/plugin/plugin_registry.py",
        "organs/D-Extension/organs/plugin/plugin_worker_bridge.py",
    ]

    for path in forbidden_files:
        assert not any(path in violation for violation in violations), path


def test_metadata_audit_allows_documented_plugin_architecture_shared_seams(
    monkeypatch,
) -> None:
    monkeypatch.chdir(Path(metadata_audit.__file__).resolve().parents[1])

    violations = metadata_audit.check_cross_organ_imports(["organs"])

    assert not any(
        "organs/D-Extension/adapters/claude_code_adapter.py" in violation for violation in violations
    )
    assert not any(
        "organs/D-Execution/organs/plugin_base.py" in violation for violation in violations
    )
    assert not any(
        "organs/D-Execution/organs/plugin_registry.py" in violation for violation in violations
    )


def test_metadata_audit_intelligence_governance_seam_has_no_static_cross_import(
    monkeypatch,
) -> None:
    monkeypatch.chdir(Path(metadata_audit.__file__).resolve().parents[1])

    violations = metadata_audit.check_cross_organ_imports(["organs"])

    assert not any(
        "organs/D-Intelligence/organs/smart_assistant/governance_integration.py" in violation
        for violation in violations
    )


def test_metadata_audit_intent_auditor_has_no_static_execution_imports(
    monkeypatch,
) -> None:
    monkeypatch.chdir(Path(metadata_audit.__file__).resolve().parents[1])

    violations = metadata_audit.check_cross_organ_imports(["organs"])

    assert not any(
        "organs/D-Immunity/organs/intent_auditor.py" in violation for violation in violations
    )


def test_metadata_audit_voice_session_particle_queue_has_no_static_execution_imports(
    monkeypatch,
) -> None:
    monkeypatch.chdir(Path(metadata_audit.__file__).resolve().parents[1])

    violations = metadata_audit.check_cross_organ_imports(["organs"])

    assert not any(
        "organs/D-Continuity/organs/session/voice_session_particle_queue.py" in violation
        for violation in violations
    )


def test_metadata_audit_harness_files_use_execution_public_seams(
    monkeypatch,
) -> None:
    monkeypatch.chdir(Path(metadata_audit.__file__).resolve().parents[1])

    violations = metadata_audit.check_cross_organ_imports(["organs"])

    assert not any(
        "organs/D-Harness/organs/core/harness_controller.py" in violation for violation in violations
    )
    assert not any(
        "organs/D-Harness/organs/arena/arena_harness.py" in violation for violation in violations
    )


def test_metadata_audit_ignores_generated_spore_unit_law_cells(tmp_path: Path) -> None:
    generated = tmp_path / "nucleus/Z-Spore/archetypes/cells/law_unit_fn_0.py"
    generated.parent.mkdir(parents=True, exist_ok=True)
    generated.write_text("def fn_0(): pass\n", encoding="utf-8")

    regular = tmp_path / "nucleus/Z-Spore/archetypes/cells/law_manual_cell.py"
    regular.write_text("def manual_cell(): pass\n", encoding="utf-8")

    ok, missing = metadata_audit.scan_files([str(tmp_path / "nucleus")])
    missing_paths = {path.as_posix() for path in missing}
    ok_paths = {path.as_posix() for path in ok}

    assert generated.as_posix() not in missing_paths
    assert generated.as_posix() not in ok_paths
    assert regular.as_posix() in missing_paths


def test_metadata_audit_accepts_execution_arena_frontmatter_files(monkeypatch) -> None:
    monkeypatch.chdir(Path(metadata_audit.__file__).resolve().parents[1])

    _, missing = metadata_audit.scan_files(["organs"])
    missing_paths = {path.as_posix() for path in missing}

    assert "organs/D_Execution/organs/engine/arena_protocol.py" not in missing_paths
    assert "organs/D_Execution/organs/engine/arena_factory.py" not in missing_paths
