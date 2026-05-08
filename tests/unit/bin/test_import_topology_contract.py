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

from pathlib import Path

import bin.check_import_topology as topology
from bin.check_import_topology import check_file, iter_organ_test_python_files, scan_project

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


def test_module_scope_sys_path_alias_import_is_reported(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text("from sys import path as sys_path\nsys_path.append('x')\n", encoding="utf-8")

    violations = topology.check_file(module)
    assert len(violations) == 1
    assert violations[0].code == "module-scope-sys-path-mutation"


def test_module_scope_sys_path_alias_name_rebind_is_allowed(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text("from sys import path as sys_path\nsys_path = ['x']\n", encoding="utf-8")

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


def test_module_scope_os_environ_alias_mutation_is_reported_when_enabled(
    tmp_path, monkeypatch
) -> None:
    monkeypatch.setattr(topology, "PROJECT_ROOT", tmp_path)
    module = tmp_path / "test_module.py"
    module.write_text("from os import environ as env\nenv['BOS_ROOT'] = 'x'\n", encoding="utf-8")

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
