# ---
# domain: D-Immunity
# layer: test
# status: active
# ---
"""JWT expiry placeholder tests."""

import pytest


@pytest.mark.skip(reason="JWT validator not yet integrated — TODO: integrate nucleus/Z_Security/JWTValidator")
def test_token_without_expiry_rejected():
    """JWT with no 'exp' claim is rejected."""
    pytest.xfail("Pending JWT validator integration")


@pytest.mark.skip(reason="JWT validator not yet integrated")
def test_expired_token_rejected():
    """Token expired 1 second ago is rejected."""
    pytest.xfail("Pending JWT validator integration")


@pytest.mark.skip(reason="JWT validator not yet integrated")
def test_valid_token_accepted():
    """Token with future expiry is accepted."""
    pytest.xfail("Pending JWT validator integration")


@pytest.mark.skip(reason="JWT validator not yet integrated")
def test_expired_token_with_leeway_accepted():
    """Token within clock-skew leeway is accepted."""
    pytest.xfail("Pending JWT validator integration")
