"""Conftest for Z-Microkernel tests — ensures project root on sys.path."""
from __future__ import annotations

from tests.unit.bootstrap import ensure_nucleus_paths_on_sys_path

ensure_nucleus_paths_on_sys_path()
