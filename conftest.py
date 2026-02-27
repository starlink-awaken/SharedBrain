"""Root conftest.py — ensures repo root lib/ takes priority over scripts/lib/."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).parent

def pytest_configure(config):  # noqa: ANN001
    """Re-prioritise sys.path so ROOT/lib/ wins over 10-support/01-scripts/lib/."""
    # Remove ROOT if already present (might be at wrong position)
    _root_str = str(ROOT)
    while _root_str in sys.path:
        sys.path.remove(_root_str)
    # Insert at front so ROOT/lib/ is found before any scripts lib/
    sys.path.insert(0, _root_str)
