"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Guardrails for role-worker enhancement implementation docs.
Authority: docs/AGENTS.md
---
"""

from __future__ import annotations

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

ROLE_WORKER_ENHANCEMENT_DOCS = [
    "docs/25-implementation/active/20260303-role-worker-enhancement/README.md",
    "docs/25-implementation/active/20260303-role-worker-enhancement/technical-spec.md",
    "docs/25-implementation/active/20260303-role-worker-enhancement/phase-1-2-design.md",
    "docs/25-implementation/active/20260303-role-worker-enhancement/tasks.md",
    "docs/25-implementation/active/20260303-role-worker-enhancement/reviews.md",
    "docs/25-implementation/active/20260303-role-worker-enhancement/design/01-roleprofile-compat.md",
    "docs/25-implementation/active/20260303-role-worker-enhancement/design/01-roleprofile-compat-review.md",
    "docs/25-implementation/active/20260303-role-worker-enhancement/design/02-session-persistence.md",
    "docs/25-implementation/active/20260303-role-worker-enhancement/design/03-memory-push-service.md",
    "docs/25-implementation/active/20260303-role-worker-enhancement/design/04-d-economy-integration.md",
    "docs/25-implementation/active/20260303-role-worker-enhancement/design/05-enhanced-session-adapter.md",
    "docs/25-implementation/active/20260303-role-worker-enhancement/design/06-checkpoint-manager.md",
    "docs/25-implementation/active/20260303-role-worker-enhancement/design/07-session-energy-tracker.md",
]


def test_role_worker_enhancement_docs_have_real_metadata() -> None:
    for relative_path in ROLE_WORKER_ENHANCEMENT_DOCS:
        content = (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")
        assert "[待补充" not in content, relative_path
        assert "Type: Unknown" not in content, relative_path
        assert "Owner: '@Unassigned'" not in content, relative_path
        assert "AUTO_ADDED_METADATA" not in content, relative_path
