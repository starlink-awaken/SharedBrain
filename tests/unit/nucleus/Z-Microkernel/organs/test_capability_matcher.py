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
# Test Capability Matcher ≡ Test
# 内涵 ≝ {Test, Capability, Matcher}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestCapabilityMatcher)}
# 功能 ⊢ {Test_Match, Score_Candidate, Registry_Delegation}
# =============================================================================

import json
from pathlib import Path

from nucleus.Z_Microkernel.organs.capability_matcher import matches_required, score_candidate
from nucleus.Z_Microkernel.organs.capability_registry import (
    AgentCard,
    CapabilityRegistry,
    TaskRequest,
)

PROJECT_ROOT = Path(__file__).resolve().parents[5]


def _candidate_row(
    *,
    capabilities: list[str],
    priority_affinity: list[int],
    max_concurrency: int,
    current_load: int,
    instance_id: str = "inst-1",
) -> dict[str, object]:
    return {
        "instance_id": instance_id,
        "capabilities": json.dumps(capabilities),
        "priority_affinity": json.dumps(priority_affinity),
        "max_concurrency": max_concurrency,
        "current_load": current_load,
    }


class TestCapabilityMatcher:
    def test_required_agent_wildcard_satisfies_concrete_request(self) -> None:
        assert matches_required(["code.*"], ["code.python"]) is True

    def test_required_request_wildcard_satisfies_concrete_agent(self) -> None:
        assert matches_required(["code.python"], ["code.*"]) is True

    def test_required_missing_capability_fails(self) -> None:
        assert matches_required(["code.python"], ["doc.write"]) is False

    def test_score_priority_and_preferred_bonuses_are_additive(self) -> None:
        request = TaskRequest(
            task_id="task-1",
            required_capabilities=["code.python"],
            preferred_capabilities=["code.*", "test.*"],
            priority=1,
        )
        candidate = _candidate_row(
            capabilities=["code.python", "test.unit"],
            priority_affinity=[1, 2],
            max_concurrency=2,
            current_load=1,
        )

        score = score_candidate(candidate, request)

        assert score == 140.0

    def test_score_preferred_match_is_one_directional(self) -> None:
        request = TaskRequest(
            task_id="task-2",
            required_capabilities=["code.python"],
            preferred_capabilities=["code.python"],
        )
        candidate = _candidate_row(
            capabilities=["code.*"],
            priority_affinity=[],
            max_concurrency=1,
            current_load=0,
        )

        score = score_candidate(candidate, request)

        assert score == 100.0

    def test_score_returns_none_when_candidate_is_at_capacity(self) -> None:
        request = TaskRequest(task_id="task-3", required_capabilities=["code.python"])
        candidate = _candidate_row(
            capabilities=["code.python"],
            priority_affinity=[],
            max_concurrency=1,
            current_load=1,
        )

        assert score_candidate(candidate, request) is None


class TestCapabilityRegistryDelegation:
    def test_registry_source_delegates_matching_and_scoring_to_helper(self) -> None:
        source = (
            PROJECT_ROOT / "nucleus/Z-Microkernel/organs/capability_registry.py"
        ).read_text(encoding="utf-8")

        assert "from nucleus.Z_Microkernel.organs.capability_matcher import (" in source
        assert "return matches_required(agent_caps, required)" in source
        assert "score = score_candidate(row, request)" in source

    def test_registry_finds_best_agent_with_helper_scoring(self, tmp_path: Path) -> None:
        registry = CapabilityRegistry(db_path=str(tmp_path / "registry.db"))
        registry.register(
            AgentCard(
                agent_id="agent-wildcard",
                agent_instance_id="inst-1",
                persona="Wildcard",
                capabilities=["code.*", "test.unit"],
                max_concurrency=2,
                priority_affinity=[1],
            )
        )
        registry.register(
            AgentCard(
                agent_id="agent-concrete",
                agent_instance_id="inst-2",
                persona="Concrete",
                capabilities=["code.python"],
                max_concurrency=2,
                priority_affinity=[0],
            )
        )

        best = registry.find_best_agent(
            TaskRequest(
                task_id="task-4",
                required_capabilities=["code.python"],
                preferred_capabilities=["test.*"],
                priority=1,
            )
        )

        assert best == "inst-1"
