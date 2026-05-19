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
# Test Conftest Exception Governance ≡ Test
# 内涵 ≝ {Test, Conftest, Exception, Governance}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestConftestExceptionGovernance)}
# 功能 ⊢ {Test_Conftest, Conftest_Exception, Exception_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: test
# status: active
# ---

import os
import sys
import types
from pathlib import Path

import pytest

from tests.unit.bootstrap import ensure_project_root_on_sys_path, load_module_from_path

PROJECT_ROOT = Path(__file__).resolve().parents[4]
CONFTST_PATH = PROJECT_ROOT / "tests/unit/organs/D-Execution/conftest.py"
_EXECUTION_CONFTST_KEYS = (
    "nucleus.Z_Microkernel",
    "nucleus.Z_Microkernel.gateways",
    "nucleus.Z_Microkernel.gateways.base_membrane",
    "nucleus.Z_Microkernel.organs",
    "nucleus.Z_Microkernel.organs.paths",
    "nucleus.Z_Microkernel.organs.base_membrane",
    "nucleus.interfaces",
    "nucleus.Z_Spore.interfaces.lineage_governance",
    "nucleus.Z_Spore.interfaces.plugin_interface",
    "nucleus.Z_Spore.interfaces.possession",
    "nucleus.interfaces.structured_error",
    "nucleus.Z_Spore.interfaces.swarm",
    "nucleus.Z_Spore.interfaces.synapse",
    "nucleus.Z_Spore.interfaces.worker_context",
    "nucleus.Z_Microkernel.organs.synapse_registry",
    "nucleus.Z_Microkernel.organs.metabolic_watchdog",
)
ensure_project_root_on_sys_path(PROJECT_ROOT)


def _load_execution_conftest_module():
    return load_module_from_path("execution_conftest_target", CONFTST_PATH)


def _clear_execution_conftest_modules(monkeypatch: pytest.MonkeyPatch) -> None:
    for module_name in _EXECUTION_CONFTST_KEYS:
        monkeypatch.delitem(sys.modules, module_name, raising=False)


class ExternalConftestError(RuntimeError):
    """RuntimeError raised by an external import dependency."""


def test_execution_conftest_defers_stub_injection_until_pytest_configure(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _clear_execution_conftest_modules(monkeypatch)
    monkeypatch.delenv("BOS_ROOT", raising=False)

    module = _load_execution_conftest_module()

    assert "nucleus.Z_Microkernel.gateways.base_membrane" not in sys.modules
    assert "nucleus.Z_Microkernel.organs.base_membrane" not in sys.modules
    assert "nucleus.interfaces" not in sys.modules
    assert "BOS_ROOT" not in os.environ

    calls = []
    monkeypatch.setattr(module, "_inject_stubs", lambda: calls.append("called"))

    module.pytest_configure(config=None)

    assert calls == ["called"]


def test_inject_stubs_preserves_nucleus_interfaces_stub_fallback(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    module = _load_execution_conftest_module()
    _clear_execution_conftest_modules(monkeypatch)
    monkeypatch.setattr(module, "ensure_project_root_on_sys_path", lambda: PROJECT_ROOT)

    original_import_module = module.importlib.import_module

    def fake_import_module(name: str, package: str | None = None):
        if name == "nucleus.Z_Microkernel":
            raise ImportError("missing microkernel")
        if name == "nucleus.Z_Spore.interfaces":
            raise ImportError("missing interfaces")
        return original_import_module(name, package)

    monkeypatch.setattr(module.importlib, "import_module", fake_import_module)

    module._inject_stubs()

    interfaces_module = sys.modules["nucleus.interfaces"]
    assert interfaces_module.IOrgan is module._IOrgan
    assert interfaces_module.ISecurity is module._ISecurity


def test_inject_stubs_propagates_external_real_microkernel_import_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    module = _load_execution_conftest_module()
    monkeypatch.setattr(module, "ensure_project_root_on_sys_path", lambda: PROJECT_ROOT)

    original_import_module = module.importlib.import_module

    def fake_import_module(name: str, package: str | None = None):
        if name == "nucleus.Z_Microkernel":
            raise ExternalConftestError("real microkernel import failed")
        return original_import_module(name, package)

    monkeypatch.setattr(module.importlib, "import_module", fake_import_module)

    with pytest.raises(ExternalConftestError, match="real microkernel import failed"):
        module._inject_stubs()


def test_inject_stubs_propagates_external_real_path_syntax_auditor_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    module = _load_execution_conftest_module()
    monkeypatch.setattr(module, "ensure_project_root_on_sys_path", lambda: PROJECT_ROOT)
    original_import_module = module.importlib.import_module

    real_microkernel_modules = {
        "nucleus.Z_Microkernel",
        "nucleus.Z_Microkernel.gateways",
        "nucleus.Z_Microkernel.gateways.base_membrane",
        "nucleus.Z_Microkernel.organs",
        "nucleus.Z_Microkernel.organs.paths",
        "nucleus.Z_Microkernel.organs.base_membrane",
    }

    def fake_import_module(name: str, package: str | None = None):
        if name in real_microkernel_modules | {"nucleus.Z_Spore.interfaces"}:
            return types.ModuleType(name)
        if name == "organs.D_Immunity.organs.syntax_auditor":
            raise ExternalConftestError("syntax auditor precache failed")
        return original_import_module(name, package)

    monkeypatch.setattr(module.importlib, "import_module", fake_import_module)

    with pytest.raises(ExternalConftestError, match="syntax auditor precache failed"):
        module._inject_stubs()


def test_inject_stubs_propagates_external_nucleus_interfaces_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    module = _load_execution_conftest_module()
    _clear_execution_conftest_modules(monkeypatch)
    monkeypatch.setattr(module, "ensure_project_root_on_sys_path", lambda: PROJECT_ROOT)

    original_import_module = module.importlib.import_module

    def fake_import_module(name: str, package: str | None = None):
        if name == "nucleus.Z_Microkernel":
            raise ImportError("missing microkernel")
        if name == "nucleus.Z_Spore.interfaces":
            raise ExternalConftestError("interfaces import failed")
        return original_import_module(name, package)

    monkeypatch.setattr(module.importlib, "import_module", fake_import_module)

    with pytest.raises(ExternalConftestError, match="interfaces import failed"):
        module._inject_stubs()


def test_inject_stubs_propagates_external_metabolic_watchdog_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    module = _load_execution_conftest_module()
    _clear_execution_conftest_modules(monkeypatch)
    monkeypatch.setattr(module, "ensure_project_root_on_sys_path", lambda: PROJECT_ROOT)

    original_import_module = module.importlib.import_module

    def fake_import_module(name: str, package: str | None = None):
        if name == "nucleus.Z_Microkernel":
            raise ImportError("missing microkernel")
        if name == "nucleus.Z_Microkernel.organs.metabolic_watchdog":
            raise ExternalConftestError("watchdog import failed")
        return original_import_module(name, package)

    monkeypatch.setattr(module.importlib, "import_module", fake_import_module)

    with pytest.raises(ExternalConftestError, match="watchdog import failed"):
        module._inject_stubs()


def test_inject_stubs_propagates_external_fallback_syntax_auditor_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    module = _load_execution_conftest_module()
    _clear_execution_conftest_modules(monkeypatch)
    monkeypatch.setattr(module, "ensure_project_root_on_sys_path", lambda: PROJECT_ROOT)

    original_import_module = module.importlib.import_module

    def fake_import_module(name: str, package: str | None = None):
        if name == "nucleus.Z_Microkernel":
            raise ImportError("missing microkernel")
        if name == "organs.D_Immunity.organs.syntax_auditor":
            raise ExternalConftestError("fallback syntax auditor import failed")
        return original_import_module(name, package)

    monkeypatch.setattr(module.importlib, "import_module", fake_import_module)

    with pytest.raises(
        ExternalConftestError,
        match="fallback syntax auditor import failed",
    ):
        module._inject_stubs()
