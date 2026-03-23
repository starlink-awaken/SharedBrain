# ---
# domain: D-Immunity
# layer: test
# status: active
# ---
"""SQL injection placeholder tests."""

import pytest


@pytest.mark.skip(reason="SQL validator not yet integrated — TODO: integrate nucleus/Z_Security/SQLWhitelistValidator")
def test_whitelisted_table_name_passes():
    """Known-good table names pass validation."""
    pytest.xfail("Pending SQL whitelist validator integration")


@pytest.mark.skip(reason="SQL validator not yet integrated")
def test_sql_injection_blocked_drop_table():
    """Malicious DROP TABLE injection is blocked."""
    pytest.xfail("Pending SQL whitelist validator integration")


@pytest.mark.skip(reason="SQL validator not yet integrated")
def test_sql_injection_blocked_union_select():
    """UNION-based injection is blocked."""
    pytest.xfail("Pending SQL whitelist validator integration")


@pytest.mark.skip(reason="SQL validator not yet integrated")
def test_whitelist_case_insensitive():
    """Table name validation is case-insensitive."""
    pytest.xfail("Pending SQL whitelist validator integration")


@pytest.mark.skip(reason="SQL validator not yet integrated")
def test_non_whitelisted_table_rejected():
    """Non-whitelisted table names are rejected."""
    pytest.xfail("Pending SQL whitelist validator integration")
