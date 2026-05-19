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
