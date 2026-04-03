# ---
# domain: D-Economy
# layer: test
# status: active
# ---
from __future__ import annotations

from tests.unit.organs._compat_loader import load_dash_named_test_module

__test__ = False

load_dash_named_test_module(__file__, "D-Economy", "test_economic_governor_quality.py")
