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
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent.parent.parent.parent
INFRA = ROOT / "nucleus" / "Z-Microkernel" / "infrastructure"

for p in [str(ROOT), str(INFRA)]:
    if p not in sys.path:
        sys.path.insert(0, p)


def test_bos_daemon_package_lazy_imports_main():
    """Package import should not pre-load ``bos_daemon.main`` before ``-m`` execution."""
    for mod in list(sys.modules.keys()):
        if mod == "bos_daemon" or mod.startswith("bos_daemon."):
            del sys.modules[mod]

    for p in [str(ROOT), str(INFRA)]:
        if p not in sys.path:
            sys.path.insert(0, p)

    spec = importlib.util.spec_from_file_location(
        "bos_daemon",
        INFRA / "bos_daemon" / "__init__.py",
        submodule_search_locations=[str(INFRA / "bos_daemon")],
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules["bos_daemon"] = module
    spec.loader.exec_module(module)
    bos_daemon = module

    assert "bos_daemon.main" not in sys.modules

    _ = bos_daemon.BosDaemon

    assert "bos_daemon.main" in sys.modules


def test_canonical_package_lazy_imports_main() -> None:
    """Canonical package import must lazily resolve BosDaemon without short-name hacks."""
    for mod in list(sys.modules.keys()):
        if mod == "nucleus.Z_Microkernel.infrastructure.bos_daemon" or mod.startswith(
            "nucleus.Z_Microkernel.infrastructure.bos_daemon."
        ):
            del sys.modules[mod]

    import nucleus.Z_Microkernel.infrastructure.bos_daemon as bos_daemon

    assert "nucleus.Z_Microkernel.infrastructure.bos_daemon.main" not in sys.modules

    _ = bos_daemon.BosDaemon

    assert "nucleus.Z_Microkernel.infrastructure.bos_daemon.main" in sys.modules
