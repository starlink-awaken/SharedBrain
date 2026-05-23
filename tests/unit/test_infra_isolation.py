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
# Test Infra Isolation ≡ Test
# 内涵 ≝ {Test, Infra, Isolation}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestInfraIsolation)}
# 功能 ⊢ {Test_Infra, Infra_Isolation, Isolation_Init}
# =============================================================================


import ast
import importlib
import importlib.util
import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
TRIVIAL_ORGAN_BOOTSTRAPS = (
    "tests/unit/organs/D-Economy/bootstrap.py",
    "tests/unit/organs/D-Gateway/bootstrap.py",
    "tests/unit/organs/D-Governance/bootstrap.py",
    "tests/unit/organs/D-Immunity/bootstrap.py",
    "tests/unit/organs/d_logos/bootstrap.py",
)
RESILIENT_ORGAN_BOOTSTRAPS = (
    "tests/unit/organs/D-Execution/bootstrap.py",
    "tests/unit/organs/D-Monitoring/bootstrap.py",
)


def test_bos_root_isolation():
    """验证 BOS_ROOT 被正确隔离到临时目录"""
    bos_root = os.environ.get("BOS_ROOT")
    assert bos_root is not None
    assert "/tmp/" in bos_root or "/var/folders/" in bos_root or "pytest-" in bos_root

    # 验证标准目录结构
    root_path = Path(bos_root)
    required_dirs = [
        "data/db/core",
        "data/db/organs",
        "data/organs",
        "data/archive",
        "config/core",
        "logs",
    ]
    for d in required_dirs:
        assert (root_path / d).is_dir(), f"Missing required directory: {d}"


def test_singleton_leakage_prevention():
    """验证 tests/conftest.py 通过 shared helper 管理 legacy sys.path 合约。"""
    conftest_source = (PROJECT_ROOT / "tests/conftest.py").read_text(encoding="utf-8")
    bootstrap_source = (PROJECT_ROOT / "tests/unit/bootstrap.py").read_text(encoding="utf-8")
    helper_source = bootstrap_source.split("def ensure_legacy_test_paths_on_sys_path", 1)[1]

    assert "ensure_legacy_test_paths_on_sys_path" in conftest_source
    assert "importlib.import_module(" in conftest_source
    assert '"tests.unit.bootstrap"' in conftest_source
    assert "sys.path.insert(0" not in conftest_source

    for snippet in ('resolved_root / "organs" / domain / "organs"',):
        assert snippet in helper_source

    for removed_snippet in (
        'resolved_root / "nucleus"',
        'resolved_root / "nucleus" / "Z-Microkernel" / "organs"',
        'resolved_root / "nucleus" / "Z-Microkernel" / "infrastructure"',
        'resolved_root / "nucleus" / "Z-Spore" / "init"',
        'resolved_root / "nucleus" / "Z-Spore" / "engine"',
        'resolved_root / "config"',
        'resolved_root / "bin" / "devtools" / "rules"',
    ):
        assert removed_snippet not in helper_source


def test_unit_conftest_uses_shared_project_root_bootstrap_helper() -> None:
    conftest_source = (PROJECT_ROOT / "tests" / "unit" / "conftest.py").read_text(
        encoding="utf-8"
    )

    assert "importlib.import_module(" in conftest_source
    assert '"tests.unit.bootstrap"' in conftest_source
    assert "ensure_project_root_on_sys_path" in conftest_source
    assert "sys.path.insert(0" not in conftest_source


def test_legacy_test_path_helper_preserves_declared_domain_precedence(monkeypatch) -> None:
    bootstrap = importlib.import_module("tests.unit.bootstrap")
    economy_path = str((PROJECT_ROOT / "organs" / "D-Economy" / "organs").resolve())
    memory_path = str((PROJECT_ROOT / "organs" / "D-Memory" / "organs").resolve())

    path_copy = [entry for entry in sys.path if entry not in {economy_path, memory_path}]
    monkeypatch.setattr(sys, "path", path_copy)
    monkeypatch.delitem(sys.modules, "main_controller", raising=False)

    bootstrap.ensure_legacy_test_paths_on_sys_path(
        PROJECT_ROOT,
        domains=("D-Economy", "D-Memory"),
    )
    importlib.invalidate_caches()
    spec = importlib.util.find_spec("main_controller")

    assert spec is not None
    assert spec.origin == str(
        (PROJECT_ROOT / "organs" / "D-Economy" / "organs" / "main_controller.py").resolve()
    )
    assert sys.path.index(economy_path) < sys.path.index(memory_path)


def test_legacy_test_path_helper_defaults_to_active_flat_import_domains_only() -> None:
    bootstrap = importlib.import_module("tests.unit.bootstrap")

    assert bootstrap.DEFAULT_LEGACY_TEST_DOMAINS == ()


def test_legacy_test_path_helper_skips_unused_static_paths(monkeypatch) -> None:
    bootstrap = importlib.import_module("tests.unit.bootstrap")
    unused_paths = [
        str((PROJECT_ROOT / "nucleus").resolve()),
        str((PROJECT_ROOT / "nucleus" / "Z-Microkernel" / "organs").resolve()),
        str((PROJECT_ROOT / "nucleus" / "Z-Microkernel" / "infrastructure").resolve()),
        str((PROJECT_ROOT / "nucleus" / "Z-Spore" / "init").resolve()),
        str((PROJECT_ROOT / "nucleus" / "Z-Spore" / "engine").resolve()),
        str((PROJECT_ROOT / "config").resolve()),
        str((PROJECT_ROOT / "bin" / "devtools" / "rules").resolve()),
    ]

    monkeypatch.setattr(sys, "path", [entry for entry in sys.path if entry not in unused_paths])
    bootstrap.ensure_legacy_test_paths_on_sys_path(PROJECT_ROOT)

    for path in unused_paths:
        assert path not in sys.path


def test_organ_conftests_avoid_ambiguous_top_level_bootstrap_imports() -> None:
    organ_conftests = (PROJECT_ROOT / "tests" / "unit" / "organs").glob("**/conftest.py")

    for path in organ_conftests:
        source = path.read_text(encoding="utf-8")
        if '.bootstrap"' not in source:
            continue

        assert "from bootstrap import ensure_project_root_on_sys_path" not in source
        assert "from bootstrap import ensure_economy_organs_on_sys_path" not in source
        assert 'with_name("bootstrap.py")' in source
        assert "spec_from_file_location(" in source


def test_organ_bootstrap_helpers_stay_project_root_only() -> None:
    organ_bootstraps = (PROJECT_ROOT / "tests" / "unit" / "organs").glob("**/bootstrap.py")

    for path in organ_bootstraps:
        tree = ast.parse(path.read_text(encoding="utf-8"))
        helper_names = [node.name for node in tree.body if isinstance(node, ast.FunctionDef)]
        assert helper_names == ["ensure_project_root_on_sys_path"], (
            f"{path.relative_to(PROJECT_ROOT)} exposes unexpected bootstrap helpers: {helper_names}"
        )


def test_trivial_organ_bootstrap_helpers_delegate_directly_to_shared_unit_bootstrap() -> None:
    for relative_path in TRIVIAL_ORGAN_BOOTSTRAPS:
        source = (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")

        assert "from tests.unit.bootstrap import" in source
        assert "sys.path.insert" not in source
        assert "os.environ.setdefault" not in source
        assert "runpy.run_path" not in source


def test_execution_and_monitoring_bootstrap_helpers_keep_resilient_shared_bootstrap_fallback() -> None:
    for relative_path in RESILIENT_ORGAN_BOOTSTRAPS:
        source = (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")

        assert "from tests.unit.bootstrap import" in source
        assert "importlib.util.spec_from_file_location" in source
        assert "runpy.run_path" not in source
        assert "load_module_from_path" not in source
        assert "os.environ.setdefault" not in source


def test_hyphenated_organ_test_modules_avoid_ambiguous_top_level_bootstrap_imports() -> None:
    organ_tests = (PROJECT_ROOT / "tests" / "unit" / "organs").glob("D-*/*.py")

    for path in organ_tests:
        source = path.read_text(encoding="utf-8")
        assert "from bootstrap import ensure_project_root_on_sys_path" not in source, (
            f"{path.relative_to(PROJECT_ROOT)} still uses ambiguous top-level bootstrap import"
        )
