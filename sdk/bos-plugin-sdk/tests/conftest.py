"""Pytest configuration and fixtures."""

import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

import pytest

from bos_plugin_sdk.context import PluginContext


@pytest.fixture
def plugin_context():
    """Provide a test plugin context."""
    return PluginContext(
        workspace="/tmp/test",
        metadata={"test": True}
    )


@pytest.fixture
def minimal_plugin_class():
    """Provide a minimal plugin class for testing."""
    from bos_plugin_sdk.plugin import BosPlugin

    class MinimalPlugin(BosPlugin):
        plugin_id = "test-minimal"
        plugin_version = "1.0.0"
        plugin_name = "Test Plugin"

        def execute(self, **kwargs) -> dict:
            return {"status": "success"}

    return MinimalPlugin
