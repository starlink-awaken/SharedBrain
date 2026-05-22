"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Regression guard for shared import bootstrap usage across legacy tests.
Authority: bin/AGENTS.md
---
"""
from __future__ import annotations

import importlib
import subprocess
import sys
from pathlib import Path

import bin.check_import_topology as topology
from bin.check_import_topology import (
    check_file,
    iter_demo_experiment_python_files,
    iter_organ_test_python_files,
    scan_project,
)

PROJECT_ROOT = Path(__file__).resolve().parents[3]
KNOWN_LEGACY_MODULE_SCOPE_MUTATORS = [
    "tests/integration/test_cross_dimension_integration.py",
    "tests/stress/test_omega_hive_optimization.py",
    "tests/stress/test_omega_hive_stress.py",
    "tests/unit/cloud/test_billing.py",
    "tests/unit/cloud/test_gateway.py",
    "tests/unit/organs/D-Execution/engine/test_knowledge_feedback_loop.py",
    "tests/unit/organs/D-Execution/engine/test_predictive_load_balancer.py",
    "tests/unit/organs/D-Execution/engine/test_session_context_store.py",
    "tests/unit/organs/D-Execution/engine/test_slo_scheduler.py",
    "tests/unit/organs/D-Execution/engine/test_task_dependency_dag.py",
    "tests/unit/organs/D-Gateway/growth/test_dashboard_api.py",
    "tests/unit/test_extension_framework.py",
    "tests/unit/nucleus/Z-Microkernel/conftest.py",
]


def test_lane_a_bootstrap_helpers_delegate_to_shared_unit_bootstrap() -> None:
    delegate_bootstraps = (
        "tests.integration.bootstrap",
        "tests.unit.organs.D-Execution.bootstrap",
        "tests.unit.organs.D-Monitoring.bootstrap",
    )
    shared_bootstrap = importlib.import_module("tests.unit.bootstrap")

    for module_name in delegate_bootstraps:
        module = importlib.import_module(module_name)
        resolved = module.ensure_project_root_on_sys_path()
        assert resolved == PROJECT_ROOT, module_name

        source = (PROJECT_ROOT / Path(*module_name.split("."))).with_suffix(".py").read_text(
            encoding="utf-8"
        )
        assert (
            "from tests.unit.bootstrap import" in source
        ), f"{module_name} must delegate path wiring to tests.unit.bootstrap"
        assert (
            "sys.path.insert" not in source
        ), f"{module_name} must not own direct sys.path mutation logic"
        assert (
            "os.environ.setdefault" not in source
        ), f"{module_name} must not own direct BOS_ROOT mutation logic"

    assert callable(shared_bootstrap.ensure_project_root_on_sys_path)


def test_lane_c_trivial_organ_bootstrap_helpers_delegate_to_shared_unit_bootstrap() -> None:
    delegate_bootstraps = (
        "tests/unit/organs/D-Economy/bootstrap.py",
        "tests/unit/organs/D-Gateway/bootstrap.py",
        "tests/unit/organs/D-Governance/bootstrap.py",
        "tests/unit/organs/D-Immunity/bootstrap.py",
        "tests/unit/organs/d_logos/bootstrap.py",
    )

    for relative_path in delegate_bootstraps:
        source = (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")
        assert (
            "from tests.unit.bootstrap import" in source
        ), f"{relative_path} must delegate path wiring to tests.unit.bootstrap"
        assert "sys.path.insert" not in source, (
            f"{relative_path} must not own direct sys.path mutation logic"
        )
        assert "os.environ.setdefault" not in source, (
            f"{relative_path} must not own direct BOS_ROOT mutation logic"
        )
        assert "runpy.run_path" not in source, (
            f"{relative_path} should not keep standalone fallback logic"
        )


def test_lane_a_bootstrap_helpers_are_loadable_from_non_repo_cwd(tmp_path) -> None:
    delegate_bootstraps = (
        "tests/integration/bootstrap.py",
        "tests/unit/organs/D-Execution/bootstrap.py",
        "tests/unit/organs/D-Monitoring/bootstrap.py",
    )

    for relative_path in delegate_bootstraps:
        bootstrap_path = PROJECT_ROOT / relative_path
        command = (
            "import importlib.util\n"
            "from pathlib import Path\n"
            f"bootstrap_path = Path({str(bootstrap_path)!r})\n"
            "spec = importlib.util.spec_from_file_location('bootstrap_mod', bootstrap_path)\n"
            "if spec is None or spec.loader is None:\n"
            "    raise RuntimeError('failed to load bootstrap module')\n"
            "module = importlib.util.module_from_spec(spec)\n"
            "spec.loader.exec_module(module)\n"
            "print(module.ensure_project_root_on_sys_path())\n"
        )
        completed = subprocess.run(
            [sys.executable, "-c", command],
            cwd=tmp_path,
            check=False,
            capture_output=True,
            text=True,
        )
        assert completed.returncode == 0, (
            f"bootstrap failed for {relative_path}: {completed.stderr.strip()}"
        )
        assert completed.stdout.strip() == str(PROJECT_ROOT), relative_path


def test_known_legacy_tests_use_shared_bootstrap_helpers() -> None:
    for relative_path in KNOWN_LEGACY_MODULE_SCOPE_MUTATORS:
        assert check_file(PROJECT_ROOT / relative_path) == [], relative_path


def test_import_topology_scan_reports_clean_repo() -> None:
    assert scan_project() == []


def test_import_topology_scan_can_include_organ_tests() -> None:
    organ_test_files = iter_organ_test_python_files()
    assert organ_test_files, "expected organ-local tests to be discoverable"

    violations = scan_project(include_organ_tests=True)
    assert violations == []


def test_import_topology_scan_can_include_demo_experiments() -> None:
    demo_experiment_files = iter_demo_experiment_python_files()
    assert demo_experiment_files, "expected demo experiment modules to be discoverable"

    violations = scan_project(include_demo_experiments=True)
    assert violations == []


def test_import_topology_scan_reports_demo_experiment_module_scope_mutation(
    tmp_path, monkeypatch
) -> None:
    module = tmp_path / "bad_demo.py"
    module.write_text("import sys\nsys.path.append('x')\n", encoding="utf-8")

    monkeypatch.setattr(topology, "iter_test_python_files", lambda: [])
    monkeypatch.setattr(topology, "iter_demo_experiment_python_files", lambda: [module])

    violations = scan_project(include_demo_experiments=True)
    assert len(violations) == 1
    assert violations[0].path == str(module)
    assert violations[0].code == "module-scope-sys-path-mutation"


def test_module_scope_site_addsitedir_is_reported(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text("import site\nsite.addsitedir('x')\n", encoding="utf-8")

    violations = topology.check_file(module)
    assert len(violations) == 1
    assert violations[0].code == "module-scope-site-addsitedir"


def test_function_scope_site_addsitedir_is_allowed(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text(
        "import site\n\n"
        "def bootstrap_inside_test() -> None:\n"
        "    site.addsitedir('x')\n",
        encoding="utf-8",
    )

    assert topology.check_file(module) == []


def test_module_scope_site_addsitedir_alias_import_is_reported(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text("from site import addsitedir as add_site\nadd_site('x')\n", encoding="utf-8")

    violations = topology.check_file(module)
    assert len(violations) == 1
    assert violations[0].code == "module-scope-site-addsitedir"


def test_module_scope_site_addsitedir_dynamic_import_alias_is_reported(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text(
        "import importlib\n"
        "site_mod = importlib.import_module('site')\n"
        "site_mod.addsitedir('x')\n",
        encoding="utf-8",
    )

    violations = topology.check_file(module)
    assert len(violations) == 1
    assert violations[0].code == "module-scope-site-addsitedir"


def test_module_scope_rebound_site_addsitedir_alias_is_allowed(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text(
        "from site import addsitedir as add_site\n"
        "add_site = lambda value: None\n"
        "add_site('x')\n",
        encoding="utf-8",
    )

    assert topology.check_file(module) == []


def test_module_scope_sys_path_alias_import_is_reported(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text("from sys import path as sys_path\nsys_path.append('x')\n", encoding="utf-8")

    violations = topology.check_file(module)
    assert len(violations) == 1
    assert violations[0].code == "module-scope-sys-path-mutation"


def test_module_scope_rebound_sys_import_alias_mutation_is_allowed(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text("import sys as sys_mod\nsys_mod = object()\nsys_mod.path.append('x')\n", encoding="utf-8")

    assert topology.check_file(module) == []


def test_module_scope_conditional_rebound_sys_import_alias_still_reports_mutation(
    tmp_path, monkeypatch
) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text(
        "import sys as sys_mod\n"
        "flag = False\n"
        "if flag:\n"
        "    sys_mod = object()\n"
        "sys_mod.path.append('x')\n",
        encoding="utf-8",
    )

    violations = topology.check_file(module)
    assert len(violations) == 1
    assert violations[0].code == "module-scope-sys-path-mutation"


def test_module_scope_try_rebound_sys_import_alias_still_reports_mutation(
    tmp_path, monkeypatch
) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text(
        "import sys as sys_mod\n"
        "try:\n"
        "    sys_mod = object()\n"
        "except Exception:\n"
        "    pass\n"
        "sys_mod.path.append('x')\n",
        encoding="utf-8",
    )

    violations = topology.check_file(module)
    assert len(violations) == 1
    assert violations[0].code == "module-scope-sys-path-mutation"


def test_module_scope_constant_true_rebound_sys_import_alias_is_allowed(
    tmp_path, monkeypatch
) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text(
        "import sys as sys_mod\n"
        "if True:\n"
        "    sys_mod = object()\n"
        "sys_mod.path.append('x')\n",
        encoding="utf-8",
    )

    assert topology.check_file(module) == []


def test_module_scope_sys_path_dynamic_import_alias_is_reported(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text(
        "import importlib\n"
        "sys_mod = importlib.import_module('sys')\n"
        "sys_mod.path.append('x')\n",
        encoding="utf-8",
    )

    violations = topology.check_file(module)
    assert len(violations) == 1
    assert violations[0].code == "module-scope-sys-path-mutation"


def test_module_scope_nonliteral_dynamic_import_module_name_is_reported(
    tmp_path, monkeypatch
) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text(
        "import importlib\n"
        "module_name = UNKNOWN_MODULE\n"
        "sys_mod = importlib.import_module(module_name)\n",
        encoding="utf-8",
    )

    violations = topology.check_file(module)
    assert len(violations) == 1
    assert violations[0].code == "module-scope-nonliteral-dynamic-module-name"


def test_module_scope_nonliteral_fstring_dynamic_import_module_name_is_reported(
    tmp_path, monkeypatch
) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text(
        "import importlib\n"
        "prefix = 's'\n"
        "sys_mod = importlib.import_module(f'{prefix}ys')\n",
        encoding="utf-8",
    )

    violations = topology.check_file(module)
    assert len(violations) == 1
    assert violations[0].code == "module-scope-nonliteral-dynamic-module-name"


def test_module_scope_walrus_literal_dynamic_import_module_name_is_treated_as_literal(
    tmp_path, monkeypatch
) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text(
        "import importlib\n"
        "sys_mod = importlib.import_module(module_name := 'sys')\n"
        "sys_mod.path.append('x')\n",
        encoding="utf-8",
    )

    violations = topology.check_file(module)
    assert len(violations) == 1
    assert violations[0].code == "module-scope-sys-path-mutation"


def test_module_scope_uncertain_literal_module_name_is_not_treated_as_literal(
    tmp_path, monkeypatch
) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text(
        "import importlib\n"
        "if UNKNOWN:\n"
        "    module_name = 'sys'\n"
        "sys_mod = importlib.import_module(module_name)\n"
        "sys_mod.path.append('x')\n",
        encoding="utf-8",
    )

    violations = topology.check_file(module)
    assert len(violations) == 1
    assert violations[0].code == "module-scope-nonliteral-dynamic-module-name"


def test_module_scope_uncertain_rebind_clears_literal_module_name_alias(
    tmp_path, monkeypatch
) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text(
        "import importlib\n"
        "module_name = 'sys'\n"
        "if UNKNOWN:\n"
        "    module_name = 'os'\n"
        "sys_mod = importlib.import_module(module_name)\n"
        "sys_mod.path.append('x')\n",
        encoding="utf-8",
    )

    violations = topology.check_file(module)
    assert len(violations) == 1
    assert violations[0].code == "module-scope-nonliteral-dynamic-module-name"


def test_module_scope_literal_module_name_alias_is_not_reported_as_nonliteral(
    tmp_path, monkeypatch
) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text(
        "import importlib\n"
        "module_name = 'sys'\n"
        "sys_mod = importlib.import_module(module_name)\n"
        "sys_mod.path.append('x')\n",
        encoding="utf-8",
    )

    violations = topology.check_file(module)
    assert len(violations) == 1
    assert violations[0].code == "module-scope-sys-path-mutation"


def test_module_scope_nonliteral_builtin_dynamic_import_module_name_is_reported(
    tmp_path, monkeypatch
) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text(
        "import builtins\n"
        "module_name = UNKNOWN_MODULE\n"
        "builtins.__import__(module_name)\n",
        encoding="utf-8",
    )

    violations = topology.check_file(module)
    assert len(violations) == 1
    assert violations[0].code == "module-scope-nonliteral-dynamic-module-name"


def test_module_scope_sys_path_dynamic_import_rebound_alias_is_allowed(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text(
        "import importlib\n"
        "sys_mod = importlib.import_module('sys')\n"
        "sys_mod = object()\n"
        "sys_mod.path.append('x')\n",
        encoding="utf-8",
    )

    assert topology.check_file(module) == []


def test_module_scope_local_import_module_symbol_is_not_treated_as_dynamic_import(
    tmp_path, monkeypatch
) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text(
        "def import_module(name):\n"
        "    return object()\n"
        "sys_mod = import_module('sys')\n"
        "sys_mod.path.append('x')\n",
        encoding="utf-8",
    )

    assert topology.check_file(module) == []


def test_module_scope_rebound_import_module_alias_is_not_treated_as_dynamic_import(
    tmp_path, monkeypatch
) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text(
        "from importlib import import_module\n"
        "import_module = lambda name: object()\n"
        "sys_mod = import_module('sys')\n"
        "sys_mod.path.append('x')\n",
        encoding="utf-8",
    )

    assert topology.check_file(module) == []


def test_module_scope_assigned_import_module_alias_is_treated_as_dynamic_import(
    tmp_path, monkeypatch
) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text(
        "import importlib\n"
        "loader = importlib.import_module\n"
        "sys_mod = loader('sys')\n"
        "sys_mod.path.append('x')\n",
        encoding="utf-8",
    )

    violations = topology.check_file(module)
    assert len(violations) == 1
    assert violations[0].code == "module-scope-sys-path-mutation"


def test_module_scope_annassigned_import_module_alias_is_treated_as_dynamic_import(
    tmp_path, monkeypatch
) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text(
        "import importlib\n"
        "loader: object = importlib.import_module\n"
        "sys_mod = loader('sys')\n"
        "sys_mod.path.append('x')\n",
        encoding="utf-8",
    )

    violations = topology.check_file(module)
    assert len(violations) == 1
    assert violations[0].code == "module-scope-sys-path-mutation"


def test_module_scope_annassigned_dynamic_imported_sys_alias_is_reported(
    tmp_path, monkeypatch
) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text(
        "import importlib\n"
        "sys_mod: object = importlib.import_module('sys')\n"
        "sys_mod.path.append('x')\n",
        encoding="utf-8",
    )

    violations = topology.check_file(module)
    assert len(violations) == 1
    assert violations[0].code == "module-scope-sys-path-mutation"


def test_module_scope_assigned_builtin_import_alias_is_treated_as_dynamic_import(
    tmp_path, monkeypatch
) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text(
        "loader = __import__\n"
        "sys_mod = loader('sys')\n"
        "sys_mod.path.append('x')\n",
        encoding="utf-8",
    )

    violations = topology.check_file(module)
    assert len(violations) == 1
    assert violations[0].code == "module-scope-sys-path-mutation"


def test_module_scope_builtins_dunder_import_attribute_call_is_treated_as_dynamic_import(
    tmp_path, monkeypatch
) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text(
        "import builtins\n"
        "sys_mod = builtins.__import__('sys')\n"
        "sys_mod.path.append('x')\n",
        encoding="utf-8",
    )

    violations = topology.check_file(module)
    assert len(violations) == 1
    assert violations[0].code == "module-scope-sys-path-mutation"


def test_module_scope_importlib_loaded_via_dunder_import_is_treated_as_dynamic_import(
    tmp_path, monkeypatch
) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text(
        "imp = __import__('importlib')\n"
        "sys_mod = imp.import_module('sys')\n"
        "sys_mod.path.append('x')\n",
        encoding="utf-8",
    )

    violations = topology.check_file(module)
    assert len(violations) == 1
    assert violations[0].code == "module-scope-sys-path-mutation"


def test_module_scope_rebound_assigned_import_module_alias_is_not_treated_as_dynamic_import(
    tmp_path, monkeypatch
) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text(
        "import importlib\n"
        "loader = importlib.import_module\n"
        "loader = lambda name: object()\n"
        "sys_mod = loader('sys')\n"
        "sys_mod.path.append('x')\n",
        encoding="utf-8",
    )

    assert topology.check_file(module) == []


def test_module_scope_tuple_destructured_dynamic_imported_sys_alias_is_reported(
    tmp_path, monkeypatch
) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text(
        "import importlib\n"
        "(sys_mod, _) = (importlib.import_module('sys'), object())\n"
        "sys_mod.path.append('x')\n",
        encoding="utf-8",
    )

    violations = topology.check_file(module)
    assert len(violations) == 1
    assert violations[0].code == "module-scope-sys-path-mutation"


def test_module_scope_walrus_dynamic_imported_sys_alias_is_reported(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text(
        "import importlib\n"
        "if (sys_mod := importlib.import_module('sys')):\n"
        "    pass\n"
        "sys_mod.path.append('x')\n",
        encoding="utf-8",
    )

    violations = topology.check_file(module)
    assert len(violations) == 1
    assert violations[0].code == "module-scope-sys-path-mutation"


def test_module_scope_getattr_import_module_alias_is_treated_as_dynamic_import(
    tmp_path, monkeypatch
) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text(
        "import importlib\n"
        "loader = getattr(importlib, 'import_module')\n"
        "sys_mod = loader('sys')\n"
        "sys_mod.path.append('x')\n",
        encoding="utf-8",
    )

    violations = topology.check_file(module)
    assert len(violations) == 1
    assert violations[0].code == "module-scope-sys-path-mutation"


def test_module_scope_rebound_getattr_import_module_alias_is_allowed(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text(
        "import importlib\n"
        "loader = getattr(importlib, 'import_module')\n"
        "loader = lambda name: object()\n"
        "sys_mod = loader('sys')\n"
        "sys_mod.path.append('x')\n",
        encoding="utf-8",
    )

    assert topology.check_file(module) == []


def test_module_scope_sys_path_alias_name_rebind_is_allowed(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text("from sys import path as sys_path\nsys_path = ['x']\n", encoding="utf-8")

    assert topology.check_file(module) == []


def test_module_scope_assigned_sys_path_alias_mutation_is_reported(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text("import sys\npath_alias = sys.path\npath_alias.append('x')\n", encoding="utf-8")

    violations = topology.check_file(module)
    assert len(violations) == 1
    assert violations[0].code == "module-scope-sys-path-mutation"


def test_module_scope_rebound_sys_path_alias_mutation_is_allowed(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text("import sys\npath_alias = sys.path\npath_alias = []\npath_alias.append('x')\n", encoding="utf-8")

    assert topology.check_file(module) == []


def test_module_scope_sys_path_rebind_is_reported(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text("import sys\nsys.path = ['x']\n", encoding="utf-8")

    violations = topology.check_file(module)
    assert len(violations) == 1
    assert violations[0].code == "module-scope-sys-path-rebind"


def test_module_scope_sys_path_augassign_is_reported(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text("import sys\nsys.path += ['x']\n", encoding="utf-8")

    violations = topology.check_file(module)
    assert len(violations) == 1
    assert violations[0].code == "module-scope-sys-path-rebind"


def test_module_scope_sys_path_pop_call_is_reported(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text("import sys\nsys.path.pop()\n", encoding="utf-8")

    violations = topology.check_file(module)
    assert len(violations) == 1
    assert violations[0].code == "module-scope-sys-path-mutation"


def test_function_scope_sys_path_rebind_is_allowed(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text(
        "import sys\n\n"
        "def bootstrap_inside_test() -> None:\n"
        "    sys.path = ['x']\n",
        encoding="utf-8",
    )

    assert topology.check_file(module) == []


def test_module_scope_os_environ_mutation_is_reported_when_enabled(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text("import os\nos.environ['BOS_ROOT'] = 'x'\n", encoding="utf-8")

    violations = topology.check_file(module, check_env_mutations=True)
    assert len(violations) == 1
    assert violations[0].code == "module-scope-os-environ-mutation"


def test_module_scope_os_environ_mutation_not_reported_by_default(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text("import os\nos.environ['BOS_ROOT'] = 'x'\n", encoding="utf-8")

    assert topology.check_file(module) == []


def test_function_scope_os_putenv_is_allowed(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text(
        "import os\n\n"
        "def setup_env() -> None:\n"
        "    os.putenv('BOS_ROOT', 'x')\n",
        encoding="utf-8",
    )

    assert topology.check_file(module, check_env_mutations=True) == []


def test_module_scope_os_unsetenv_mutation_is_reported_when_enabled(
    tmp_path, monkeypatch
) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text("import os\nos.unsetenv('BOS_ROOT')\n", encoding="utf-8")

    violations = topology.check_file(module, check_env_mutations=True)
    assert len(violations) == 1
    assert violations[0].code == "module-scope-os-unsetenv"


def test_function_scope_os_unsetenv_is_allowed(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text(
        "import os\n\n"
        "def setup_env() -> None:\n"
        "    os.unsetenv('BOS_ROOT')\n",
        encoding="utf-8",
    )

    assert topology.check_file(module, check_env_mutations=True) == []


def test_module_scope_os_environ_alias_mutation_is_reported_when_enabled(
    tmp_path, monkeypatch
) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text("from os import environ as env\nenv['BOS_ROOT'] = 'x'\n", encoding="utf-8")

    violations = topology.check_file(module, check_env_mutations=True)
    assert len(violations) == 1
    assert violations[0].code == "module-scope-os-environ-mutation"


def test_module_scope_os_environ_dynamic_import_alias_mutation_is_reported_when_enabled(
    tmp_path, monkeypatch
) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text(
        "import importlib\n"
        "os_mod = importlib.import_module('os')\n"
        "os_mod.environ['BOS_ROOT'] = 'x'\n",
        encoding="utf-8",
    )

    violations = topology.check_file(module, check_env_mutations=True)
    assert len(violations) == 1
    assert violations[0].code == "module-scope-os-environ-mutation"


def test_module_scope_os_environ_dynamic_import_alias_with_keyword_is_reported_when_enabled(
    tmp_path, monkeypatch
) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text(
        "import importlib\n"
        "os_mod = importlib.import_module(name='os')\n"
        "os_mod.environ['BOS_ROOT'] = 'x'\n",
        encoding="utf-8",
    )

    violations = topology.check_file(module, check_env_mutations=True)
    assert len(violations) == 1
    assert violations[0].code == "module-scope-os-environ-mutation"


def test_module_scope_rebound_os_environ_alias_mutation_is_allowed_when_enabled(
    tmp_path, monkeypatch
) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text(
        "from os import environ as env\n"
        "env = {}\n"
        "env['BOS_ROOT'] = 'x'\n",
        encoding="utf-8",
    )

    assert topology.check_file(module, check_env_mutations=True) == []


def test_module_scope_chained_os_environ_alias_mutation_is_reported_when_enabled(
    tmp_path, monkeypatch
) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text(
        "from os import environ as env\n"
        "env2 = env\n"
        "env2['BOS_ROOT'] = 'x'\n",
        encoding="utf-8",
    )

    violations = topology.check_file(module, check_env_mutations=True)
    assert len(violations) == 1
    assert violations[0].code == "module-scope-os-environ-mutation"


def test_module_scope_os_environ_update_call_is_reported_when_enabled(
    tmp_path, monkeypatch
) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text("import os\nos.environ.update({'BOS_ROOT': 'x'})\n", encoding="utf-8")

    violations = topology.check_file(module, check_env_mutations=True)
    assert len(violations) == 1
    assert violations[0].code == "module-scope-os-environ-mutation"


def test_module_scope_os_environ_setdefault_alias_call_is_reported_when_enabled(
    tmp_path, monkeypatch
) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text(
        "import os\n"
        "set_default = os.environ.setdefault\n"
        "set_default('BOS_ROOT', 'x')\n",
        encoding="utf-8",
    )

    violations = topology.check_file(module, check_env_mutations=True)
    assert len(violations) == 1
    assert violations[0].code == "module-scope-os-environ-mutation"


def test_module_scope_rebound_os_environ_setdefault_alias_is_allowed_when_enabled(
    tmp_path, monkeypatch
) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text(
        "import os\n"
        "set_default = os.environ.setdefault\n"
        "set_default = lambda *args: None\n"
        "set_default('BOS_ROOT', 'x')\n",
        encoding="utf-8",
    )

    assert topology.check_file(module, check_env_mutations=True) == []


def test_module_scope_os_environ_setdefault_annassign_alias_call_is_reported_when_enabled(
    tmp_path, monkeypatch
) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text(
        "import os\n"
        "set_default: object = os.environ.setdefault\n"
        "set_default('BOS_ROOT', 'x')\n",
        encoding="utf-8",
    )

    violations = topology.check_file(module, check_env_mutations=True)
    assert len(violations) == 1
    assert violations[0].code == "module-scope-os-environ-mutation"


def test_module_scope_rebound_os_environ_setdefault_annassign_alias_is_allowed_when_enabled(
    tmp_path, monkeypatch
) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text(
        "import os\n"
        "set_default: object = os.environ.setdefault\n"
        "set_default = lambda *args: None\n"
        "set_default('BOS_ROOT', 'x')\n",
        encoding="utf-8",
    )

    assert topology.check_file(module, check_env_mutations=True) == []


def test_module_scope_os_environ_assigned_alias_mutation_is_reported_when_enabled(
    tmp_path, monkeypatch
) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text(
        "import os\nenv = os.environ\nenv['BOS_ROOT'] = 'x'\n",
        encoding="utf-8",
    )

    violations = topology.check_file(module, check_env_mutations=True)
    assert len(violations) == 1
    assert violations[0].code == "module-scope-os-environ-mutation"


def test_module_scope_os_environ_pop_call_is_reported_when_enabled(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text("import os\nos.environ.pop('BOS_ROOT', None)\n", encoding="utf-8")

    violations = topology.check_file(module, check_env_mutations=True)
    assert len(violations) == 1
    assert violations[0].code == "module-scope-os-environ-mutation"


def test_module_scope_delete_os_environ_item_is_reported_when_enabled(
    tmp_path, monkeypatch
) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text("import os\ndel os.environ['BOS_ROOT']\n", encoding="utf-8")

    violations = topology.check_file(module, check_env_mutations=True)
    assert len(violations) == 1
    assert violations[0].code == "module-scope-os-environ-mutation"


def test_module_scope_os_environ_augassign_is_reported_when_enabled(
    tmp_path, monkeypatch
) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text("import os\nos.environ |= {'BOS_ROOT': 'x'}\n", encoding="utf-8")

    violations = topology.check_file(module, check_env_mutations=True)
    assert len(violations) == 1
    assert violations[0].code == "module-scope-os-environ-mutation"


def test_module_scope_assigned_os_environ_augassign_is_reported_when_enabled(
    tmp_path, monkeypatch
) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text(
        "import os\nenv = os.environ\nenv |= {'BOS_ROOT': 'x'}\n",
        encoding="utf-8",
    )

    violations = topology.check_file(module, check_env_mutations=True)
    assert len(violations) == 1
    assert violations[0].code == "module-scope-os-environ-mutation"


def test_module_scope_rebound_os_putenv_alias_is_allowed_when_enabled(
    tmp_path, monkeypatch
) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text(
        "from os import putenv as set_env\n"
        "set_env = lambda *args: None\n"
        "set_env('BOS_ROOT', 'x')\n",
        encoding="utf-8",
    )

    assert topology.check_file(module, check_env_mutations=True) == []


def test_module_scope_rebound_os_unsetenv_alias_is_allowed_when_enabled(
    tmp_path, monkeypatch
) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text(
        "from os import unsetenv as clear_env\n"
        "clear_env = lambda *args: None\n"
        "clear_env('BOS_ROOT')\n",
        encoding="utf-8",
    )

    assert topology.check_file(module, check_env_mutations=True) == []


def test_module_scope_rebound_importlib_alias_is_not_treated_as_dynamic_import(
    tmp_path, monkeypatch
) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text(
        "import importlib as imp\n"
        "imp = object()\n"
        "sys_mod = imp.import_module('sys')\n"
        "sys_mod.path.append('x')\n",
        encoding="utf-8",
    )

    assert topology.check_file(module) == []


def test_check_file_reports_parse_error_as_violation(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "broken_module.py"
    module.write_text("def broken(:\n", encoding="utf-8")

    violations = topology.check_file(module)
    assert len(violations) == 1
    assert violations[0].code == "module-parse-error"


def test_check_file_reports_read_error_as_violation(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "unreadable_module.py"
    module.write_text("print('x')\n", encoding="utf-8")
    module_resolved = module.resolve()
    original_read_text = Path.read_text

    def _raising_read_text(self: Path, encoding: str = "utf-8") -> str:
        if self == module_resolved:
            raise UnicodeDecodeError("utf-8", b"\x80", 0, 1, "invalid start byte")
        return original_read_text(self, encoding=encoding)

    monkeypatch.setattr(Path, "read_text", _raising_read_text)

    violations = topology.check_file(module)
    assert len(violations) == 1
    assert violations[0].code == "module-read-error"
