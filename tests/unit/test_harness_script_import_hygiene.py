"""
---
Type: Test
Status: ACTIVE
Authority: tests/AGENTS.md
Layer: L4
---
"""

from __future__ import annotations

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
        repo_root / "tests/unit/D-Execution/test_harness_controller.py": (
            "from tests.unit.bootstrap import ensure_project_root_on_sys_path",
            "from organs.D_Execution.organs.harness_controller import (",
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
