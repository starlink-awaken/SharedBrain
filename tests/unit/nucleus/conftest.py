# ---
# domain: tests
# layer: test
# status: active
# ---
"""
Conftest for nucleus unit tests.

Ensures the real project root is at the front of sys.path so that
``nucleus.Z_Microkernel`` (resolved via the ``Z_Microkernel → Z-Microkernel``
symlink) is importable, and that ``tests/unit/nucleus/`` does NOT shadow the
real ``nucleus`` package when pytest runs in prepend-import mode.
"""
from __future__ import annotations

import logging
import sys
from pathlib import Path

_log = logging.getLogger(__name__)

# Repo root: tests/unit/nucleus/conftest.py → ../../../../
_root = Path(__file__).resolve().parent.parent.parent.parent

# Inject canonical paths at the FRONT of sys.path so the real nucleus package
# takes priority over the tests/unit/nucleus/ shadow package that pytest's
# prepend-import mode creates.
for _path in [
    str(_root),
    str(_root / "nucleus" / "Z-Microkernel"),
    str(_root / "nucleus" / "Z-Microkernel" / "infrastructure"),
]:
    if _path not in sys.path:
        sys.path.insert(0, _path)

_log.debug("nucleus conftest: sys.path prepended with %s", _root)
