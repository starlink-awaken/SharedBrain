"""
Root conftest for tests/unit to ensure project root is on sys.path.
"""

import importlib
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
ensure_project_root_on_sys_path = importlib.import_module(
    "tests.unit.bootstrap"
).ensure_project_root_on_sys_path

ensure_project_root_on_sys_path(PROJECT_ROOT)
