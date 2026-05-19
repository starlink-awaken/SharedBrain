from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Guardrails against import-time bootstrap side effects in bos_cli modules.
Authority: bin/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Cli Import Hygiene ≡ Test
# 内涵 ≝ {Test, Cli, Import, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestCliImportHygiene)}
# 功能 ⊢ {Test_Cli, Cli_Import, Import_Init}
# =============================================================================



from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]

CLI_MODULES_WITHOUT_IMPORT_TIME_BOOTSTRAP = {
    Path("bin/bos_cli/avatar.py"),
    Path("bin/bos_cli/committee.py"),
    Path("bin/bos_cli/conductor_cmd.py"),
    Path("bin/bos_cli/gateway.py"),
    Path("bin/bos_cli/genesis.py"),
    Path("bin/bos_cli/harness.py"),
    Path("bin/bos_cli/logos.py"),
    Path("bin/bos_cli/monitoring.py"),
    Path("bin/bos_cli/status.py"),
    Path("bin/bos_cli/tenant.py"),
    Path("bin/bos_cli/workflow_cmd.py"),
}


def test_cli_submodules_do_not_bootstrap_project_root_at_import_time() -> None:
    offenders: list[str] = []

    for relative_path in sorted(CLI_MODULES_WITHOUT_IMPORT_TIME_BOOTSTRAP):
        source = (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")
        if "ensure_project_root_on_sys_path()" in source:
            offenders.append(str(relative_path))

    assert not offenders, (
        "bos_cli submodules should rely on the shared entrypoint/bootstrap, "
        f"not import-time project-root mutation: {offenders}"
    )


def test_roles_module_loads_registry_lazily() -> None:
    source = (PROJECT_ROOT / "bin/bos_cli/roles.py").read_text(encoding="utf-8")

    assert "ensure_project_root_on_sys_path()" not in source
    assert "from nucleus.interfaces.role_registry import RoleRegistry" not in source
    assert "_get_role_registry_class" in source
