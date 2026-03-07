"""Integration test fixtures for SharedBrain B-OS.

Note: These tests are intentionally excluded from the default testpaths
(``tests/unit``) and must be run explicitly::

    python3 -m pytest tests/integration/ --override-ini="addopts=" -v
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

# ---------------------------------------------------------------------------
# Ensure repo root is importable
# ---------------------------------------------------------------------------

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))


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
