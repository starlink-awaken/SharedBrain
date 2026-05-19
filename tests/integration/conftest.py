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

"""Integration test fixtures for SharedBrain B-OS.

Note: These tests are intentionally excluded from the default testpaths
(``tests/unit``) and must be run explicitly::

    python3 -m pytest tests/integration/ --override-ini="addopts=" -v
"""


from pathlib import Path

import pytest

from tests.integration.bootstrap import ensure_project_root_on_sys_path

# ---------------------------------------------------------------------------
# Ensure repo root is importable
# ---------------------------------------------------------------------------

_REPO_ROOT = Path(__file__).resolve().parents[2]


@pytest.hookimpl
def pytest_configure(config):  # noqa: ARG001
    ensure_project_root_on_sys_path(_REPO_ROOT)


# ---------------------------------------------------------------------------
# Session-scoped fixtures
# ---------------------------------------------------------------------------


@pytest.fixture(scope="session")
def repo_root() -> Path:
    """Return the absolute path to the repository root."""
    return _REPO_ROOT


# ---------------------------------------------------------------------------
# Function-scoped fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def tmp_config_dir(tmp_path: Path) -> Path:
    """Temporary config directory for integration tests."""
    config = tmp_path / "config"
    config.mkdir()
    return config


@pytest.fixture
def isolated_env(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Isolated environment: temp dirs for all B-OS data paths.

    Sets ``BOS_DATA_DIR``, ``BOS_CONFIG_DIR``, and ``BOS_PLUGIN_DIR`` env-vars
    to isolated sub-directories inside *tmp_path* so tests never touch the
    real user's home directory.

    Returns:
        The ``tmp_path`` base directory (parent of all three data dirs).
    """
    for subdir in ("data", "config", "plugins"):
        path = tmp_path / subdir
        path.mkdir()
        monkeypatch.setenv(f"BOS_{subdir.upper()}_DIR", str(path))
    return tmp_path
