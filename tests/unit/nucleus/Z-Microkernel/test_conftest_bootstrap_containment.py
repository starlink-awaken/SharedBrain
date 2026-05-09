from __future__ import annotations

import importlib.util
import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[4]
CONFTST_PATH = PROJECT_ROOT / "tests/unit/nucleus/Z-Microkernel/conftest.py"
BOOTSTRAP_PATHS = (
    str(PROJECT_ROOT),
    str(PROJECT_ROOT / "nucleus" / "Z-Microkernel"),
    str(PROJECT_ROOT / "nucleus" / "Z-Microkernel" / "infrastructure"),
)


def _load_microkernel_conftest_module():
    spec = importlib.util.spec_from_file_location("microkernel_conftest_target", CONFTST_PATH)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_microkernel_conftest_defers_bootstrap_until_pytest_configure(monkeypatch) -> None:
    for path in BOOTSTRAP_PATHS:
        while path in sys.path:
            sys.path.remove(path)
    monkeypatch.delenv("BOS_ROOT", raising=False)

    # Snapshot sys.path so we can verify the conftest only adds the expected
    # bootstrap entries (pytest itself may have already inserted the project
    # root, so we cannot assert its total absence).
    paths_before = list(sys.path)

    module = _load_microkernel_conftest_module()

    # Importing conftest should not bootstrap paths/env at module scope.
    assert os.environ.get("BOS_ROOT") is None
    unexpected_on_import = set(sys.path) - set(paths_before)
    assert not unexpected_on_import, f"Unexpected paths added on import: {unexpected_on_import}"

    # Bootstrap should happen only when pytest_configure executes.
    module.pytest_configure(config=None)
    assert os.environ.get("BOS_ROOT") == str(PROJECT_ROOT)
    for path in BOOTSTRAP_PATHS:
        assert path in sys.path

    unexpected_after_configure = set(sys.path) - set(paths_before) - set(BOOTSTRAP_PATHS)
    assert not unexpected_after_configure, (
        f"Unexpected paths added after configure: {unexpected_after_configure}"
    )
