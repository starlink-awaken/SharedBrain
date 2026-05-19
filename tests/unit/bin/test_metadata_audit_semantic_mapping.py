from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Copilot"
Layer: tests/unit
Summary: Guardrails for semantic-to-physical mapping registry validation.
Authority: docs/20-architecture/40-vnext-layer-model.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Metadata Audit Semantic Mapping ≡ Test
# 内涵 ≝ {Test, Metadata, Audit, Semantic, Mapping}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestMetadataAuditSemanticMapping)}
# 功能 ⊢ {Test_Metadata, Metadata_Audit, Audit_Init}
# =============================================================================



from pathlib import Path
from textwrap import dedent

from bin import metadata_audit

PROJECT_ROOT = Path(__file__).resolve().parents[3]
REGISTRY_PATH = PROJECT_ROOT / "docs/20-architecture/42-semantic-physical-mapping-matrix.md"


def _write_registry(path: Path, rows: list[str]) -> None:
    path.write_text(
        dedent(
            f"""\
            # Semantic / Physical Mapping Matrix

            | Concern | Owner Domain | Truth File | Surface Files | Canonical Files | Verification |
            |---|---|---|---|---|---|
            {chr(10).join(rows)}
            """
        ),
        encoding="utf-8",
    )


def test_metadata_audit_accepts_repository_semantic_mapping_registry(monkeypatch) -> None:
    monkeypatch.chdir(PROJECT_ROOT)

    violations = metadata_audit.check_semantic_mapping_registry(REGISTRY_PATH)

    assert violations == []


def test_metadata_audit_rejects_semantic_seam_name_as_owner_domain(tmp_path: Path) -> None:
    registry = tmp_path / "mapping.md"
    _write_registry(
        registry,
        [
            "| Continuity Plane | Continuity Plane | organs/D-Continuity/organs/session/session_store.py | bin/bos_web_dashboard.py | organs/D-Continuity/organs/session/session_store.py | tests/unit/test_voice_session_continuity_join.py |"
        ],
    )

    violations = metadata_audit.check_semantic_mapping_registry(registry)

    assert any("semantic seam" in violation for violation in violations)


def test_metadata_audit_rejects_surface_only_truth_file(tmp_path: Path) -> None:
    registry = tmp_path / "mapping.md"
    _write_registry(
        registry,
        [
            "| Approval control-plane journey | D-Governance | bin/bos_web_dashboard.py | bin/bos_web_dashboard.py | organs/D-Governance/organs/approval_router.py | tests/unit/test_hive_sovereignty_docs.py |"
        ],
    )

    violations = metadata_audit.check_semantic_mapping_registry(registry)

    assert any("surface-only path" in violation for violation in violations)
