from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Engineer"
Layer: tests/unit
Summary: Runtime import fail-fast coverage for D-Cloud tenant membrane dependencies.
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Tenant Runtime Import ≡ Test
# 内涵 ≝ {Test, Tenant, Runtime, Import}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestTenantRuntimeImport)}
# 功能 ⊢ {Test_Tenant, Tenant_Runtime, Runtime_Init}
# =============================================================================



import subprocess
import sys
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[3]
TENANT_RUNTIME_MODULES = [
    (
        PROJECT_ROOT / "organs/D_Cloud/organs/tenant/manager.py",
        "tests.runtime.dcloud_tenant_manager_missing_basemembrane",
    ),
    (
        PROJECT_ROOT / "organs/D_Cloud/organs/tenant/quota_enforcer.py",
        "tests.runtime.dcloud_quota_enforcer_missing_basemembrane",
    ),
    (
        PROJECT_ROOT / "organs/D_Cloud/organs/tenant/middleware.py",
        "tests.runtime.dcloud_tenant_middleware_missing_basemembrane",
    ),
]


def _probe_import_with_missing_basemembrane(
    module_path: Path,
    runtime_module_name: str,
) -> subprocess.CompletedProcess[str]:
    code = "\n".join(
        [
            "import builtins",
            "import importlib.util",
            "import importlib",
            "import pathlib",
            "import sys",
            "import organs.D_Cloud.organs.tenant.models",
            "original_import = builtins.__import__",
            "def guarded_import(name, globals=None, locals=None, fromlist=(), level=0):",
            "    if name == 'nucleus.Z_Microkernel.organs.base_membrane':",
            "        raise ImportError('BaseMembrane missing for test')",
            "    return original_import(name, globals, locals, fromlist, level)",
            "builtins.__import__ = guarded_import",
            f"path = pathlib.Path(r'{module_path}')",
            f"name = '{runtime_module_name}'",
            "spec = importlib.util.spec_from_file_location(name, path)",
            "module = importlib.util.module_from_spec(spec)",
            "sys.modules[name] = module",
            "spec.loader.exec_module(module)",
        ]
    )
    return subprocess.run(
        [sys.executable, "-c", code],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
    )

@pytest.mark.parametrize(("module_path", "runtime_module_name"), TENANT_RUNTIME_MODULES)
def test_tenant_runtime_imports_fail_fast_without_basemembrane(
    module_path: Path,
    runtime_module_name: str,
):
    result = _probe_import_with_missing_basemembrane(module_path, runtime_module_name)

    assert result.returncode != 0
    assert "BaseMembrane missing for test" in (result.stderr or result.stdout)
