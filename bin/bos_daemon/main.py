"""Thin shim — delegates to the canonical bos_daemon.api package.

The full FastAPI application now lives at ``bos_daemon/api.py``.
This file is kept for backward compatibility so existing imports of the form
``from bin.bos_daemon.main import app`` continue to work without change.
"""

# ruff: noqa: F401
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from bos_daemon.api import app  # noqa: F401 — re-exported for backward compat

