# ---
# domain: D-Monitoring
# layer: test
# status: active
# ---
from __future__ import annotations

from tests.unit.organs._compat_loader import load_dash_named_test_module

__test__ = False

load_dash_named_test_module(__file__, "D-Monitoring", "test_prometheus_bridge.py")
