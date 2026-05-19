from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Authority: tests/AGENTS.md
Layer: L4
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Planner State Path Alignment ≡ Test
# 内涵 ≝ {Test, Planner, State, Path, Alignment}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestPlannerStatePathAlignment)}
# 功能 ⊢ {Test_Planner, Planner_State, State_Init}
# =============================================================================



from pathlib import Path

from tests.unit.bootstrap import load_module_from_path

ROOT = Path(__file__).resolve().parents[4]


def _load_module(module_name: str, path: Path):
    return load_module_from_path(module_name, path)


def test_execution_planner_state_uses_repo_root_data_contract() -> None:
    execution_planner_state = _load_module(
        "execution_planner_state",
        ROOT / "organs" / "D_Execution" / "organs" / "planner_state.py",
    )
    expected_state_file = (
        ROOT / "data" / "planning_results" / "planner_state.json"
    )

    assert execution_planner_state.STATE_FILE == expected_state_file
    assert execution_planner_state.STATE_DIR == expected_state_file.parent


def test_execution_planner_state_matches_workflow_planner_state_path() -> None:
    execution_planner_state = _load_module(
        "execution_planner_state",
        ROOT / "organs" / "D_Execution" / "organs" / "planner_state.py",
    )
    workflow_planner_state = _load_module(
        "workflow_planner_state",
        ROOT / "workflows" / "planner_state.py",
    )

    assert execution_planner_state.STATE_DIR == workflow_planner_state.STATE_DIR
    assert execution_planner_state.STATE_FILE == workflow_planner_state.STATE_FILE
