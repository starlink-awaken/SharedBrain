"""Root conftest.py — bootstraps SharedBrain import paths for all tests."""
from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).parent

# Provide test-only stub values for security env vars so tests that import
# sovereign modules don't abort with ZKPoAKeyError due to missing env vars.
_TEST_ENV_DEFAULTS = {
    "SHAREDBRAIN_S4_SECRET": "sharedbrain-test-secret-placeholder-32ch",
    "SHAREDBRAIN_SOVEREIGN_KEY": "sharedbrain-test-sovereign-key-placeholder",
}
for _key, _val in _TEST_ENV_DEFAULTS.items():
    os.environ.setdefault(_key, _val)


def pytest_configure(config):  # noqa: ANN001
    """Bootstrap all SharedBrain source roots via lib.bootstrap (RFC-014)."""
    # Ensure ROOT is in sys.path so lib.bootstrap is importable
    root_str = str(ROOT)
    while root_str in sys.path:
        sys.path.remove(root_str)
    sys.path.insert(0, root_str)
    # Use centralized bootstrap to add all source roots
    import lib.bootstrap  # noqa: F401
