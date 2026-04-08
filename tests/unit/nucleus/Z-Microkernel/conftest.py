"""Conftest for Z-Microkernel tests — bootstrap import paths during pytest setup."""
from __future__ import annotations

import os
import sys
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parents[4]
_BOOTSTRAP_PATHS = (
    str(_PROJECT_ROOT),
    os.path.join(_PROJECT_ROOT, "nucleus", "Z-Microkernel"),
    os.path.join(_PROJECT_ROOT, "nucleus", "Z-Microkernel", "infrastructure"),
)


def configure_test_bootstrap() -> str:
    """Apply import-path bootstrap only when pytest configures this test subtree."""
    project_root = str(_PROJECT_ROOT)
    for path in _BOOTSTRAP_PATHS:
        if path not in sys.path:
            sys.path.insert(0, path)

    os.environ.setdefault("BOS_ROOT", project_root)
    return project_root


def pytest_configure(config) -> None:  # noqa: ARG001
    configure_test_bootstrap()
