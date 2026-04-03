"""Pytest configuration for Notion plugin tests."""

import pytest


@pytest.fixture
def notion_token():
    """Provide test Notion token."""
    return "secret_test_token_12345"
