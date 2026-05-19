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
# Conftest ≡ Test
# 内涵 ≝ {Conftest}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, Conftest)}
# 功能 ⊢ {Init_Conftest, Execute_Conftest, Validate_Conftest}
# =============================================================================

# ---
# domain: tests
# layer: test
# status: active
# ---
"""
Conftest for nucleus unit tests.

Ensures the real project root is at the front of sys.path so that
``nucleus.Z_Microkernel`` (resolved via the ``Z_Microkernel → Z-Microkernel``
symlink) is importable, and that ``tests/unit/nucleus/`` does NOT shadow the
real ``nucleus`` package when pytest runs in prepend-import mode.
"""


import importlib
import logging
from pathlib import Path

import pytest

_log = logging.getLogger(__name__)

ensure_nucleus_paths_on_sys_path = importlib.import_module(
    "tests.unit.bootstrap"
).ensure_nucleus_paths_on_sys_path

# Repo root: tests/unit/nucleus/conftest.py → ../../../../
_root = Path(__file__).resolve().parent.parent.parent.parent

# Inject canonical paths at the FRONT of sys.path so the real nucleus package
# takes priority over the tests/unit/nucleus/ shadow package that pytest's
# prepend-import mode creates.
@pytest.hookimpl
def pytest_configure(config):  # noqa: ARG001
    ensure_nucleus_paths_on_sys_path(_root)
    _log.debug("nucleus conftest: sys.path prepended with %s", _root)
