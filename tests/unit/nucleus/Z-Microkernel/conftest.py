"""Conftest for Z-Microkernel tests — ensures project root on sys.path."""
from __future__ import annotations

import pytest

from tests.unit.bootstrap import ensure_nucleus_paths_on_sys_path


@pytest.hookimpl
def pytest_configure(config):  # noqa: ARG001
    ensure_nucleus_paths_on_sys_path()
