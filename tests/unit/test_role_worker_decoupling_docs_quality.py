from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Guardrails for role-worker decoupling implementation docs.
Authority: docs/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Role Worker Decoupling Docs Quality ≡ Test
# 内涵 ≝ {Test, Role, Worker, Decoupling, Docs, Quality}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestRoleWorkerDecouplingDocsQuality)}
# 功能 ⊢ {Test_Role, Role_Worker, Worker_Init}
# =============================================================================



from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

ROLE_WORKER_DOCS = [
    "docs/25-implementation/active/20260302-role-worker-decoupling/README.md",
    "docs/25-implementation/active/20260302-role-worker-decoupling/summary.md",
    "docs/25-implementation/active/20260302-role-worker-decoupling/technical-specs/api-specs.md",
    "docs/25-implementation/active/20260302-role-worker-decoupling/technical-specs/data-models.md",
    "docs/25-implementation/active/20260302-role-worker-decoupling/phase-1-foundation/design.md",
    "docs/25-implementation/active/20260302-role-worker-decoupling/phase-1-foundation/tasks.md",
    "docs/25-implementation/active/20260302-role-worker-decoupling/phase-2-mapping/design.md",
    "docs/25-implementation/active/20260302-role-worker-decoupling/phase-2-mapping/tasks.md",
    "docs/25-implementation/active/20260302-role-worker-decoupling/phase-3-memory/design.md",
    "docs/25-implementation/active/20260302-role-worker-decoupling/phase-3-memory/tasks.md",
    "docs/25-implementation/active/20260302-role-worker-decoupling/phase-4-security/design.md",
    "docs/25-implementation/active/20260302-role-worker-decoupling/phase-4-security/tasks.md",
    "docs/25-implementation/active/20260302-role-worker-decoupling/phase-5-interaction/design.md",
    "docs/25-implementation/active/20260302-role-worker-decoupling/phase-5-interaction/tasks.md",
    "docs/25-implementation/active/20260302-role-worker-decoupling/phase-6-migration/design.md",
    "docs/25-implementation/active/20260302-role-worker-decoupling/phase-6-migration/tasks.md",
]


def test_role_worker_decoupling_docs_have_real_metadata() -> None:
    for relative_path in ROLE_WORKER_DOCS:
        content = (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")
        assert "[待补充" not in content, relative_path
        assert "Type: Unknown" not in content, relative_path
        assert "Owner: '@Unassigned'" not in content, relative_path
        assert "AUTO_ADDED_METADATA" not in content, relative_path
