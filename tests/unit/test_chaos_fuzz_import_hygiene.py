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
# Test Chaos Fuzz Import Hygiene ≡ Test
# 内涵 ≝ {Test, Chaos, Fuzz, Import, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestChaosFuzzImportHygiene)}
# 功能 ⊢ {Test_Chaos, Chaos_Fuzz, Fuzz_Init}
# =============================================================================



from pathlib import Path


def test_chaos_and_fuzz_scripts_use_local_bootstrap_and_package_imports() -> None:
    repo_root = Path(__file__).resolve().parents[2]
    targets = {
        repo_root / "tests/chaos/test_system_chaos.py": (
            "from tests.chaos.bootstrap import ensure_project_root_on_sys_path",
            "from organs.D_Execution.organs.agent_orchestrator import ArterialOrchestrator",
        ),
        repo_root / "tests/fuzz/test_system_fuzz.py": (
            "from tests.fuzz.bootstrap import ensure_project_root_on_sys_path",
            "from organs.D_Execution.organs.agent_orchestrator import ArterialOrchestrator",
            "from organs.D_Execution.organs.execution_coordinator import ExecutionCoordinator",
        ),
    }
    forbidden = (
        "sys.path.insert",
        "sys.path.append",
    )

    for path, required_snippets in targets.items():
        content = path.read_text(encoding="utf-8")
        for needle in forbidden:
            assert needle not in content, (
                f"{path.name} regressed to legacy root-path injection: {needle}"
            )
        for snippet in required_snippets:
            assert snippet in content, (
                f"{path.name} missing expected import hygiene snippet: {snippet}"
            )
