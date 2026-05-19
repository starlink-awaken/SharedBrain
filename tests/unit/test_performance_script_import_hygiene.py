from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Guard standalone performance scripts against legacy import bootstrapping.
Authority: tests/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Performance Script Import Hygiene ≡ Test
# 内涵 ≝ {Test, Performance, Script, Import, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestPerformanceScriptImportHygiene)}
# 功能 ⊢ {Test_Performance, Performance_Script, Script_Init}
# =============================================================================



from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
URI_ROUTER_PERF_SCRIPT = PROJECT_ROOT / "tests" / "performance" / "test_uri_router_performance.py"
REPRO_STANDALONE_SCRIPT = PROJECT_ROOT / "tests" / "performance" / "repro_standalone.py"


def test_uri_router_performance_script_uses_local_bootstrap_and_canonical_imports() -> None:
    source = URI_ROUTER_PERF_SCRIPT.read_text(encoding="utf-8")
    lines = source.splitlines()

    assert "ensure_project_root_on_sys_path" in source
    assert not any(line.lstrip().startswith("sys.path.insert(") for line in lines)
    assert "from performance_benchmark import PerformanceBenchmark, benchmark" not in source
    assert "from uri_router import URIRouter" not in source
    assert 'import_module("nucleus.Z_Spore.engine.performance_benchmark")' in source
    assert 'import_module("nucleus.Z_Microkernel.organs.uri_router").URIRouter' in source


def test_repro_standalone_script_uses_local_bootstrap_and_package_imports() -> None:
    source = REPRO_STANDALONE_SCRIPT.read_text(encoding="utf-8")
    lines = source.splitlines()

    assert "ensure_project_root_on_sys_path" in source
    assert not any(line.lstrip().startswith("sys.path.insert(") for line in lines)
    assert "from tests.performance.bootstrap import ensure_project_root_on_sys_path" in source
    assert "from nucleus.Z_Microkernel.engine.metrics_oracle import MetricsOracle" in source
    assert "from organs.D_Memory.organs.fact_graph import FactGraph" in source
