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

"""
Root conftest for tests/unit to ensure project root is on sys.path.
"""

import importlib
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
ensure_project_root_on_sys_path = importlib.import_module(
    "tests.unit.bootstrap"
).ensure_project_root_on_sys_path


@pytest.hookimpl
def pytest_configure(config):  # noqa: ARG001
    ensure_project_root_on_sys_path(PROJECT_ROOT)
