"""
---
Type: Test
Status: ACTIVE
Authority: tests/AGENTS.md
Layer: L4
---
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]


def _load_module(module_name: str, path: Path):
    spec = importlib.util.spec_from_file_location(module_name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module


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
