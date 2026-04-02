"""Pytest configuration for Metrics plugin tests."""

import pytest


@pytest.fixture
def metrics_config():
    """Provide test metrics configuration."""
    return {
        "prefix": "test_",
    }
