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
# Test Cell Coordinator Governance Debt ≡ Test
# 内涵 ≝ {Test, Cell, Coordinator, Governance, Debt}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, TestCellCoordinatorGovernanceDebt)}
# 功能 ⊢ {Test_Cell, Cell_Coordinator, Coordinator_Init}
# =============================================================================

# ---
# domain: D-Memory
# layer: test
# status: active
# ---

import pytest

from bin import metadata_audit
from organs.D_Memory.organs.cell_coordinator import CognitiveCellCoordinator


def test_cell_coordinator_no_longer_imports_committee_hall_cross_domain() -> None:
    violations = metadata_audit.check_cross_organ_imports(["organs"])

    assert not any(
        "cell_coordinator.py" in violation and "committee_hall" in violation
        for violation in violations
    )


def test_committee_hall_seam_is_explicitly_deferred() -> None:
    coordinator = CognitiveCellCoordinator(db_path=":memory:")

    with pytest.raises(NotImplementedError, match="CommitteeHall integration is deferred"):
        coordinator._get_committee_hall()


def test_cell_coordinator_no_longer_imports_cognitive_loop_cross_domain() -> None:
    violations = metadata_audit.check_cross_organ_imports(["organs"])

    assert not any(
        "cell_coordinator.py" in violation and "cognitive_loop" in violation
        for violation in violations
    )


@pytest.mark.asyncio
async def test_coordinate_cognitive_loop_uses_governance_uri(monkeypatch) -> None:
    coordinator = CognitiveCellCoordinator(db_path=":memory:")

    class _FakeGovernanceRouter:
        def __init__(self) -> None:
            self.calls: list[tuple[str, dict[str, object]]] = []

        async def call(self, uri: str, params: dict[str, object]) -> dict[str, object]:
            self.calls.append((uri, params))
            return {
                "status": "success",
                "iteration": {
                    "id": "iter-42",
                    "outputs": {
                        "act": {"action": "execute_council", "mode": "council"},
                        "learn": {
                            "retrospective_id": "retro-1",
                            "action_recorded": "recorded",
                        },
                    },
                },
            }

    router = _FakeGovernanceRouter()
    monkeypatch.setattr(coordinator, "_get_governance_router", lambda: router)

    result = await coordinator.coordinate_cognitive_loop({"problem_type": "architecture"})

    assert router.calls == [
        (
            "bos://governance/cognitive_loop/run_iteration",
            {"observation": {"problem_type": "architecture"}},
        )
    ]
    assert result["iteration"].id == "iter-42"
    assert result["decisions"] == [{"action": "execute_council", "mode": "council"}]
    assert result["lessons_learned"] == [
        {"retrospective_id": "retro-1", "action": "recorded"}
    ]


@pytest.mark.asyncio
async def test_coordinate_cognitive_loop_rejects_empty_observation() -> None:
    coordinator = CognitiveCellCoordinator(db_path=":memory:")

    result = await coordinator.coordinate_cognitive_loop({})

    assert result["iteration"] is None
    assert result["error_type"] == "value_error"
    assert result["error_source"] == "observation_validation"
    assert "non-empty dict" in result["error"]


def test_coerce_cognitive_iteration_rejects_missing_id() -> None:
    with pytest.raises(ValueError, match="non-empty id"):
        CognitiveCellCoordinator._coerce_cognitive_iteration(
            {"outputs": {"act": {}, "learn": {}}}
        )


def test_coerce_cognitive_iteration_rejects_missing_act() -> None:
    with pytest.raises(ValueError, match="act dict"):
        CognitiveCellCoordinator._coerce_cognitive_iteration(
            {"id": "iter-1", "outputs": {"learn": {}}}
        )


def test_coerce_cognitive_iteration_rejects_missing_learn() -> None:
    with pytest.raises(ValueError, match="learn dict"):
        CognitiveCellCoordinator._coerce_cognitive_iteration(
            {"id": "iter-1", "outputs": {"act": {}}}
        )


@pytest.mark.asyncio
async def test_coordinate_cognitive_loop_marks_missing_iteration_field() -> None:
    coordinator = CognitiveCellCoordinator(db_path=":memory:")

    class _MissingIterationRouter:
        async def call(self, uri: str, params: dict[str, object]) -> dict[str, object]:  # noqa: ARG002
            return {"status": "success"}

    coordinator._governance_router = _MissingIterationRouter()
    result = await coordinator.coordinate_cognitive_loop({"problem_type": "architecture"})

    assert result["iteration"] is None
    assert result["error_type"] == "value_error"
    assert result["error_source"] == "route_response"
    assert "include iteration" in result["error"]


@pytest.mark.asyncio
async def test_coordinate_cognitive_loop_marks_router_init_failure(monkeypatch) -> None:
    coordinator = CognitiveCellCoordinator(db_path=":memory:")

    def _explode() -> None:
        raise RuntimeError("router unavailable")

    monkeypatch.setattr(coordinator, "_get_governance_router", _explode)

    result = await coordinator.coordinate_cognitive_loop({"problem_type": "architecture"})

    assert result["iteration"] is None
    assert result["error_type"] == "runtime_error"
    assert result["error_source"] == "router_init"
    assert "router unavailable" in result["error"]
