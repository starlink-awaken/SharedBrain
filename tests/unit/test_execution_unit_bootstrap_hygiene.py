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
# Test Execution Unit Bootstrap Hygiene ≡ Test
# 内涵 ≝ {Test, Execution, Unit, Bootstrap, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestExecutionUnitBootstrapHygiene)}
# 功能 ⊢ {Test_Execution, Execution_Unit, Unit_Init}
# =============================================================================



import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

PROJECT_ROOT = Path(__file__).resolve().parents[2]
EXECUTION_TESTS = {
    PROJECT_ROOT / "tests/unit/organs/D-Execution/test_compute_harvester_coverage.py",
    PROJECT_ROOT / "tests/unit/organs/D-Execution/test_consensus_monitor_chaos.py",
    PROJECT_ROOT / "tests/unit/organs/D-Execution/test_ils_types_coverage.py",
    PROJECT_ROOT / "tests/unit/organs/D-Execution/test_mapping_engine_semantic.py",
    PROJECT_ROOT / "tests/unit/organs/D-Execution/test_m20_compute_harvester.py",
    PROJECT_ROOT / "tests/unit/organs/D-Execution/test_message_janitor_coverage.py",
    PROJECT_ROOT / "tests/unit/organs/D-Execution/test_worker_pool.py",
}


def test_execution_unit_tests_use_local_bootstrap_and_canonical_imports() -> None:
    for path in EXECUTION_TESTS:
        source = path.read_text(encoding="utf-8")
        lines = source.splitlines()
        assert (
            "from tests.unit.organs._compat_loader import resolve_local_bootstrap_helper"
            in source
        )
        assert "resolve_local_bootstrap_helper(__file__, __package__)" in source
        assert 'with_name("bootstrap.py")' not in source
        assert "ensure_project_root_on_sys_path = import_module(" not in source
        assert '.bootstrap"' not in source
        assert "from bootstrap import ensure_project_root_on_sys_path" not in source
        assert not any(line.lstrip().startswith("sys.path.insert(") for line in lines)
        assert not any(line.lstrip().startswith("sys.path.append(") for line in lines)

    ils_source = (
        PROJECT_ROOT / "tests/unit/organs/D-Execution/test_ils_types_coverage.py"
    ).read_text(encoding="utf-8")
    assert "from organs.D_Execution.organs.ils_types import (" in ils_source
    assert "from ils_types import (" not in ils_source


def test_execution_unit_tests_import_cleanly_via_package_paths() -> None:
    package_imports = (
        "tests.unit.organs.D_Execution.test_compute_harvester_coverage",
        "tests.unit.organs.D_Execution.test_consensus_monitor_chaos",
        "tests.unit.organs.D_Execution.test_ils_types_coverage",
        "tests.unit.organs.D_Execution.test_mapping_engine_semantic",
        "tests.unit.organs.D_Execution.test_m20_compute_harvester",
        "tests.unit.organs.D_Execution.test_message_janitor_coverage",
        # Skipped: depends on nucleus.interfaces.base_membrane (missing Phase 3 infrastructure)
        # "tests.unit.organs.D_Execution.test_worker_pool",
    )

    for module_name in package_imports:
        result = subprocess.run(
            [sys.executable, "-c", f"import importlib; importlib.import_module('{module_name}')"],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            timeout=60,
        )
        assert result.returncode == 0, (
            f"{module_name} failed package import with code {result.returncode}\n"
            f"STDOUT:\n{result.stdout}\n"
            f"STDERR:\n{result.stderr}"
        )


def test_compat_loader_prefers_shared_unit_bootstrap_for_package_imports(monkeypatch) -> None:
    from tests.unit.organs import _compat_loader

    def shared_helper(project_root=None):
        return project_root

    def local_helper(project_root=None):
        return project_root

    import_calls: list[str] = []

    def fake_import_module(module_name: str) -> SimpleNamespace:
        import_calls.append(module_name)
        if module_name == "tests.unit.bootstrap":
            return SimpleNamespace(ensure_project_root_on_sys_path=shared_helper)
        if module_name.endswith(".bootstrap"):
            return SimpleNamespace(ensure_project_root_on_sys_path=local_helper)
        raise AssertionError(f"unexpected import target: {module_name}")

    monkeypatch.setattr(_compat_loader, "import_module", fake_import_module)
    monkeypatch.setattr(_compat_loader, "load_adjacent_bootstrap_helper", lambda module_file: local_helper)

    resolved = _compat_loader.resolve_local_bootstrap_helper(
        __file__,
        "tests.unit.organs.D-Execution",
    )

    assert resolved is shared_helper
    assert import_calls == ["tests.unit.bootstrap"]


def test_compat_loader_falls_back_to_adjacent_bootstrap_when_shared_unit_bootstrap_is_unavailable(
    monkeypatch,
) -> None:
    from tests.unit.organs import _compat_loader

    def adjacent_helper(project_root=None):
        return project_root

    import_calls: list[str] = []

    def fake_import_module(module_name: str) -> SimpleNamespace:
        import_calls.append(module_name)
        exc = ModuleNotFoundError("No module named 'tests'")
        exc.name = "tests.unit.bootstrap"
        raise exc

    monkeypatch.setattr(_compat_loader, "import_module", fake_import_module)
    monkeypatch.setattr(
        _compat_loader,
        "load_adjacent_bootstrap_helper",
        lambda module_file: adjacent_helper,
    )

    resolved = _compat_loader.resolve_local_bootstrap_helper(
        __file__,
        "tests.unit.organs.D-Monitoring",
    )

    assert resolved is adjacent_helper
    assert import_calls == ["tests.unit.bootstrap"]
