"""Conftest for Z-Microkernel tests — ensures project root on sys.path."""
from __future__ import annotations

import os
import sys
from pathlib import Path

# tests/unit/nucleus/Z-Microkernel/conftest.py → project root
_root = str(Path(__file__).resolve().parents[4])

for _p in [
    _root,
    os.path.join(_root, "nucleus", "Z-Microkernel"),
    os.path.join(_root, "nucleus", "Z-Microkernel", "infrastructure"),
]:
    if _p not in sys.path:
        sys.path.insert(0, _p)

os.environ.setdefault("BOS_ROOT", _root)
