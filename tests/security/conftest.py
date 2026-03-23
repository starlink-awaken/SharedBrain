# ---
# domain: D-Immunity
# layer: test
# status: active
# ---
"""Security test suite shared fixtures."""

from __future__ import annotations

import os

import pytest


@pytest.fixture
def security_tmp_path(tmp_path):
    """Isolated temporary directory for security test artifacts."""
    return tmp_path


@pytest.fixture
def mock_key_file(security_tmp_path):
    """Creates a temporary encryption key file."""
    key_path = security_tmp_path / ".test_key"
    key_path.write_bytes(os.urandom(32))
    return key_path


@pytest.fixture
def mock_credentials_file(security_tmp_path):
    """Creates a temporary credentials JSON file for testing."""
    creds_path = security_tmp_path / "credentials.json"
    creds_path.write_text('{"api_key": "test-key-123", "secret": "hunter2"}')
    return creds_path


@pytest.fixture
def mock_secret_file(security_tmp_path):
    """Creates a temporary secret file for SecretShield testing."""
    path = security_tmp_path / ".bos_secret"
    path.write_text("super-secret-data-!@#$%")
    return path
