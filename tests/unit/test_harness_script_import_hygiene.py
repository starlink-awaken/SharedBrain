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
# Test Harness Script Import Hygiene ≡ Test
# 内涵 ≝ {Test, Harness, Script, Import, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestHarnessScriptImportHygiene)}
# 功能 ⊢ {Test_Harness, Harness_Script, Script_Init}
# =============================================================================



from pathlib import Path


def test_harness_controller_scripts_use_local_bootstrap_and_canonical_imports() -> None:
    repo_root = Path(__file__).resolve().parents[2]
    targets = {
        repo_root / "tests/harness/test_harness_controller.py": (
            "from tests.harness.bootstrap import ensure_project_root_on_sys_path",
            "from organs.D_Execution.organs.harness_controller import (",
        ),
        repo_root / "tests/harness/test_harness_v2.py": (
            "from tests.harness.bootstrap import ensure_project_root_on_sys_path",
            "from organs.D_Execution.organs.snapshot_manager import (",
            "from organs.D_Execution.organs.llm_provider import (",
            "from organs.D_Execution.organs.harness_config import HarnessConfig",
            "from organs.D_Execution.organs.model_validator import (",
        ),
    }
    forbidden = (
        "sys.path.insert",
        "sys.path.append",
        "from harness_controller import",
        "from snapshot_manager import",
        "from llm_provider import",
        "from harness_config import",
        "from model_validator import",
    )

    for path, required_snippets in targets.items():
        content = path.read_text(encoding="utf-8")
        for needle in forbidden:
            assert needle not in content, (
                f"{path.name} regressed to legacy harness import hack: {needle}"
            )
        for snippet in required_snippets:
            assert snippet in content, (
                f"{path.name} missing expected harness import hygiene snippet: {snippet}"
            )


def test_harness_controller_uses_local_harness_components() -> None:
    repo_root = Path(__file__).resolve().parents[2]
    content = (repo_root / "organs/D-Harness/organs/core/harness_controller.py").read_text(
        encoding="utf-8"
    )

    local_imports = (
        "from organs.D_Harness.organs.core.harness_config import HarnessConfig",
        "from organs.D_Harness.organs.core.harness_logger import HarnessLogger",
        "from organs.D_Harness.organs.core.harness_metrics import HarnessMetrics",
        "from organs.D_Harness.organs.validation.model_validator import ModelValidator, ValidationResult",
        "from organs.D_Harness.organs.snapshot.snapshot_manager import OptimizedSnapshotManager, SnapshotInfo",
    )
    legacy_imports = (
        "from organs.D_Execution.organs.harness_config import HarnessConfig",
        "from organs.D_Execution.organs.harness_logger import HarnessLogger",
        "from organs.D_Execution.organs.harness_metrics import HarnessMetrics",
        "from organs.D_Execution.organs.model_validator import ModelValidator, ValidationResult",
        "from organs.D_Execution.organs.snapshot_manager import OptimizedSnapshotManager, SnapshotInfo",
    )

    for snippet in local_imports:
        assert snippet in content, (
            "harness_controller.py should import local D-Harness components directly: "
            f"{snippet}"
        )
    for snippet in legacy_imports:
        assert snippet not in content, (
            "harness_controller.py should not route local D-Harness components through "
            f"D-Execution facades: {snippet}"
        )


def test_execution_files_use_execution_public_harness_seams() -> None:
    repo_root = Path(__file__).resolve().parents[2]
    workflow_engine = (repo_root / "organs/D-Execution/organs/workflow_engine_v4.py").read_text(
        encoding="utf-8"
    )
    stage_manager = (
        repo_root / "organs/D-Execution/organs/symphony/stage_manager.py"
    ).read_text(encoding="utf-8")

    assert (
        "from organs.D_Execution.organs.crystallization_engine import CrystallizationEngine"
        in workflow_engine
    ), "workflow_engine_v4.py should use the local D-Execution CrystallizationEngine seam"
    assert (
        "from organs.D_Harness.organs.validation.crystallization_engine import CrystallizationEngine"
        not in workflow_engine
    ), "workflow_engine_v4.py should not deep-import CrystallizationEngine from D-Harness"

    assert (
        "from organs.D_Execution.organs import Arena, Scenario" in stage_manager
    ), "stage_manager.py should use the D-Execution public arena seam"
    assert (
        "from organs.D_Harness.organs.arena.arena_harness import Arena, Scenario"
        not in stage_manager
    ), "stage_manager.py should not deep-import arena types from D-Harness"


def test_harness_files_use_execution_public_runtime_seams() -> None:
    repo_root = Path(__file__).resolve().parents[2]
    harness_controller = (
        repo_root / "organs/D-Harness/organs/core/harness_controller.py"
    ).read_text(encoding="utf-8")
    arena_harness = (repo_root / "organs/D-Harness/organs/arena/arena_harness.py").read_text(
        encoding="utf-8"
    )

    assert (
        "from organs.D_Execution.organs import ToolDispatcher" in harness_controller
    ), "harness_controller.py should use the D-Execution public ToolDispatcher seam"
    assert (
        "from organs.D_Execution.organs.tool_dispatcher import ToolDispatcher"
        not in harness_controller
    ), "harness_controller.py should not deep-import ToolDispatcher from D-Execution internals"

    assert (
        "from organs.D_Execution.organs import EventBus, make_event" in arena_harness
    ), "arena_harness.py should use the D-Execution public EventBus seam"
    assert (
        "from organs.D_Execution.organs.engine.event_bus import" not in arena_harness
    ), "arena_harness.py should not deep-import the execution event bus internals"
