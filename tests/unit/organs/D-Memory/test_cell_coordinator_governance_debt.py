# ---
# domain: D-Memory
# layer: test
# status: active
# ---
from __future__ import annotations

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
