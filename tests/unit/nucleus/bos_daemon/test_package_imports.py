from __future__ import annotations

"""
---
Type: TestSuite
Status: ACTIVE
Version: 1.0.0
Authority: TEST-03
Layer: L4
Domain: nucleus/bos_daemon
Keywords: [package, import, lazy, daemon]
Summary: "Unit tests for bos_daemon package import behavior"
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Package Imports ≡ Test
# 内涵 ≝ {Test, Package, Imports}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestPackageImports)}
# 功能 ⊢ {Test_Package, Package_Imports, Imports_Init}
# =============================================================================



import importlib
import sys


def test_bos_daemon_package_lazy_imports_main():
    """Canonical package import should not pre-load daemon main eagerly."""
    for mod in list(sys.modules.keys()):
        if mod == "nucleus.Z_Microkernel.infrastructure.bos_daemon" or mod.startswith(
            "nucleus.Z_Microkernel.infrastructure.bos_daemon."
        ):
            del sys.modules[mod]

    bos_daemon = importlib.import_module("nucleus.Z_Microkernel.infrastructure.bos_daemon")

    assert "nucleus.Z_Microkernel.infrastructure.bos_daemon.main" not in sys.modules

    _ = bos_daemon.BosDaemon

    assert "nucleus.Z_Microkernel.infrastructure.bos_daemon.main" in sys.modules


def test_canonical_package_lazy_imports_main() -> None:
    """Canonical package import must lazily resolve BosDaemon without short-name hacks."""
    for mod in list(sys.modules.keys()):
        if mod == "nucleus.Z_Microkernel.infrastructure.bos_daemon" or mod.startswith(
            "nucleus.Z_Microkernel.infrastructure.bos_daemon."
        ):
            del sys.modules[mod]

    bos_daemon = importlib.import_module("nucleus.Z_Microkernel.infrastructure.bos_daemon")

    assert "nucleus.Z_Microkernel.infrastructure.bos_daemon.main" not in sys.modules

    _ = bos_daemon.BosDaemon

    assert "nucleus.Z_Microkernel.infrastructure.bos_daemon.main" in sys.modules
