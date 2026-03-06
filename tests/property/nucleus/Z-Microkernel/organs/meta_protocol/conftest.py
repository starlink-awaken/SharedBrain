"""
Pytest configuration for Meta-Protocol property-based tests.
"""

import pytest
from hypothesis import settings

# Register Hypothesis profile for meta-protocol tests
settings.register_profile(
    "meta_protocol",
    max_examples=100,
    deadline=None,
    print_blob=True
)

# Load the profile
settings.load_profile("meta_protocol")


@pytest.fixture
def test_config():
    """Provide a minimal test configuration."""
    from types import SimpleNamespace

    return SimpleNamespace(
        version="2.0.0",
        perspectives=["test_perspective_1", "test_perspective_2"],
        scenarios=["test_scenario_1", "test_scenario_2"],
        boundary=SimpleNamespace(
            dead_loop_threshold=3,
            escalation_required=True
        )
    )
