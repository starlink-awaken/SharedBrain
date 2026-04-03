"""Pytest configuration for GitHub plugin tests."""

import pytest


@pytest.fixture
def github_token():
    """Provide test GitHub token."""
    return "ghp_test_token_12345"


@pytest.fixture
def repo_info():
    """Provide sample repository info."""
    return {
        "owner": "sharedbrain",
        "repo": "b-os",
    }
