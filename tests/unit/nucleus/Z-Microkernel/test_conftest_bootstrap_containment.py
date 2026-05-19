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
# Test Conftest Bootstrap Containment ≡ Test
# 内涵 ≝ {Test, Conftest, Bootstrap, Containment}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestConftestBootstrapContainment)}
# 功能 ⊢ {Test_Conftest, Conftest_Bootstrap, Bootstrap_Init}
# =============================================================================


import os
import sys
from pathlib import Path

from tests.unit.bootstrap import ensure_project_root_on_sys_path, load_module_from_path

PROJECT_ROOT = Path(__file__).resolve().parents[4]
CONFTST_PATH = PROJECT_ROOT / "tests/unit/nucleus/Z-Microkernel/conftest.py"
BOOTSTRAP_PATHS = (
    str(PROJECT_ROOT),
    str(PROJECT_ROOT / "nucleus" / "Z-Microkernel"),
    str(PROJECT_ROOT / "nucleus" / "Z-Microkernel" / "infrastructure"),
)
ensure_project_root_on_sys_path(PROJECT_ROOT)


def _load_microkernel_conftest_module():
    return load_module_from_path("microkernel_conftest_target", CONFTST_PATH)


def test_microkernel_conftest_defers_bootstrap_until_pytest_configure(monkeypatch) -> None:
    for path in BOOTSTRAP_PATHS:
        while path in sys.path:
            sys.path.remove(path)
    monkeypatch.delenv("BOS_ROOT", raising=False)

    # Snapshot sys.path so we can verify the conftest only adds the expected
    # bootstrap entries (pytest itself may have already inserted the project
    # root, so we cannot assert its total absence).
    paths_before = list(sys.path)

    module = _load_microkernel_conftest_module()

    # Importing conftest should not bootstrap paths/env at module scope.
    assert os.environ.get("BOS_ROOT") is None
    unexpected_on_import = set(sys.path) - set(paths_before)
    assert not unexpected_on_import, f"Unexpected paths added on import: {unexpected_on_import}"

    # Bootstrap should happen only when pytest_configure executes.
    module.pytest_configure(config=None)
    assert os.environ.get("BOS_ROOT") == str(PROJECT_ROOT)
    for path in BOOTSTRAP_PATHS:
        assert path in sys.path

    unexpected_after_configure = set(sys.path) - set(paths_before) - set(BOOTSTRAP_PATHS)
    assert not unexpected_after_configure, (
        f"Unexpected paths added after configure: {unexpected_after_configure}"
    )
