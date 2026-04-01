# ---
# domain: D-Execution
# layer: test
# status: active
# ---
from __future__ import annotations

from pathlib import Path


def test_engine_tests_do_not_define_nested_package_marker() -> None:
    engine_init = Path(__file__).with_name("engine") / "__init__.py"
    assert not engine_init.exists()
