from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Conftest ≡ Test
# 内涵 ≝ {Conftest}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, Conftest)}
# 功能 ⊢ {Init_Conftest, Execute_Conftest, Validate_Conftest}
# =============================================================================

# ---
# domain: D-Immunity
# layer: test
# status: active
# ---
"""Security test suite shared fixtures."""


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
