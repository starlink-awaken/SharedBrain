"""Root conftest.py — bootstraps SharedBrain import paths for all tests."""
from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).parent

# Provide test-only stub values for security env vars so tests that import
# sovereign modules don't abort with ZKPoAKeyError due to missing env vars.
_TEST_ENV_DEFAULTS = {
    "SHAREDBRAIN_S4_SECRET": "sharedbrain-test-secret-placeholder-32ch",
    "SHAREDBRAIN_SOVEREIGN_KEY": "sharedbrain-test-sovereign-key-placeholder",
}
for _key, _val in _TEST_ENV_DEFAULTS.items():
    os.environ.setdefault(_key, _val)


def pytest_configure(config):  # noqa: ANN001
    """Bootstrap all SharedBrain source roots via lib.bootstrap (RFC-014)."""
    # Ensure ROOT is in sys.path so lib.bootstrap is importable
    root_str = str(ROOT)
    while root_str in sys.path:
        sys.path.remove(root_str)
    sys.path.insert(0, root_str)
    # Use centralized bootstrap to add all source roots
    import lib.bootstrap  # noqa: F401, E402  # isort: skip
    # Pre-load cortex package so test_chat_sse.py's sys.modules.setdefault()
    # finds the real package already cached instead of injecting a MagicMock.
    import cortex  # noqa: F401, E402  # isort: skip


@pytest.fixture
def shared_brain_config(tmp_path):
    """Provide a minimal SharedBrain config YAML for performance/config tests."""
    config = {
        "pulsar": {
            "interval": 300,
            "timeout": 60,
            "paths": {
                "event_db": "07-memory/02-state/event_log.db",
                "matrix_data": "08-infrastructure/matrix.json",
            },
        },
        "governor": {
            "max_degradation_level": 3,
            "context_load_threshold": 0.8,
        },
        "logging": {
            "level": "INFO",
            "file": {"path": "logs/system.log"},
        },
        "paths": {
            "relative": "data/events.db",
            "absolute": "/tmp/test.db",
        },
        "cache": {
            "max_size": 100,
            "ttl": 300,
        },
    }
    cfg_file = tmp_path / "sharedbrain_test_config.yaml"
    with cfg_file.open("w") as f:
        yaml.dump(config, f)
    return cfg_file


class _SimpleBenchmark:
    """Minimal benchmark shim used when pytest-benchmark is not installed."""

    def __call__(self, func, *args, **kwargs):
        return func(*args, **kwargs)


@pytest.fixture
def benchmark():
    """Fallback benchmark fixture when pytest-benchmark is not installed."""
    try:
        import pytest_benchmark  # noqa: F401
        pytest.skip("pytest-benchmark installed but not injected via this path")
    except ImportError:
        return _SimpleBenchmark()
