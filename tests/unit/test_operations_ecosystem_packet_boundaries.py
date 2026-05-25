# ---
# domain: D-Logos
# layer: test
# status: active
# ---
from __future__ import annotations

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _read(relative_path: str) -> str:
    return (PROJECT_ROOT / relative_path).read_text(encoding="utf-8").lower()


def test_profile_stays_on_boundary_model_not_gate_fields() -> None:
    profile = _read("docs/03-operations/ecosystem-productization-profile.md")

    assert "runtime core default path" in profile
    assert "minimum supported journey" in profile
    assert "## operator and governance readiness" not in profile
    assert "governance approval decision template" not in profile
    assert "immediate containment action" not in profile


def test_readiness_stays_on_promotion_gate_not_runbook_execution() -> None:
    readiness = _read("docs/03-operations/ecosystem-governance-readiness.md")

    assert "readiness level definitions" in readiness
    assert "promotion rules" in readiness
    assert "required readiness fields" in readiness
    assert "runtime core default path (never changes)" not in readiness
    assert "immediate containment action" not in readiness
    assert "post-rollback verification" not in readiness


def test_rollback_runbook_stays_on_execution_not_readiness_narrative() -> None:
    rollback = _read("docs/03-operations/ecosystem-rollback-runbook.md")

    assert "when to fail closed" in rollback
    assert "immediate containment action" in rollback
    assert "post-rollback verification" in rollback
    assert "runtime core default path (never changes)" not in rollback
    assert "readiness level definitions" not in rollback
    assert "adoption gate and promotion criteria" not in rollback
