"""Root conftest.py — bootstraps SharedBrain import paths for all tests."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).parent

def pytest_configure(config):  # noqa: ANN001
    """Bootstrap all SharedBrain source roots via lib.bootstrap (RFC-014)."""
    # Ensure ROOT is in sys.path so lib.bootstrap is importable
    root_str = str(ROOT)
    while root_str in sys.path:
        sys.path.remove(root_str)
    sys.path.insert(0, root_str)
    # Use centralized bootstrap to add all source roots
    import lib.bootstrap  # noqa: F401
