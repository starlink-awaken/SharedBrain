"""
---
Type: Test
Status: ACTIVE
Version: 0.1.0
Owner: '@Copilot'
Layer: D-Memory
Summary: Unit tests for MemoryGateway — token management and capacity limits
---
"""
import sys

sys.path.insert(0, "organs/D-Memory/organs")

import pytest


class TestMemoryGateway:
    """MemoryGateway test suite — token lifecycle and capacity enforcement."""

    @pytest.fixture
    def gw(self):
        """Return a fresh MemoryGateway instance for each test."""
        from memory_gateway import MemoryGateway

        return MemoryGateway()

    # --- Basic token lifecycle ---

    def test_issue_access_pass_returns_uri_and_token(self, gw):
        uri, token = gw.issue_access_pass("worker-1", "analyst")
        assert uri.startswith("bos://memory/")
        assert isinstance(token, str) and len(token) > 0

    def test_revoke_token_returns_true_on_first_call(self, gw):
        _, token = gw.issue_access_pass("worker-2", "researcher")
        assert gw.revoke_token(token) is True

    def test_revoke_token_returns_false_on_second_call(self, gw):
        _, token = gw.issue_access_pass("worker-3", "analyst")
        gw.revoke_token(token)
        assert gw.revoke_token(token) is False

    def test_revoked_token_raises_permission_error(self, gw):
        uri, token = gw.issue_access_pass("worker-4", "analyst")
        gw.revoke_token(token)
        with pytest.raises(PermissionError):
            gw._verify_token(token)

    # --- Capacity limit ---

    def test_active_tokens_capacity_limit(self, gw):
        """active_tokens must never exceed _MAX_ACTIVE_TOKENS."""
        cap = gw._MAX_ACTIVE_TOKENS
        # Issue cap + 5 tokens to trigger eviction
        for i in range(cap + 5):
            gw._generate_token(f"worker-{i}", "analyst")
        assert len(gw.active_tokens) <= cap, (
            f"active_tokens grew beyond cap ({cap}): {len(gw.active_tokens)}"
        )

    def test_active_tokens_evicts_oldest(self):
        """The oldest token should be evicted when capacity is exceeded."""
        from memory_gateway import MemoryGateway

        gw = MemoryGateway()
        # Set a tiny cap for this test
        object.__setattr__(gw, "_MAX_ACTIVE_TOKENS", 3) if False else None
        gw._MAX_ACTIVE_TOKENS = 3  # type: ignore[misc]
        tokens = [gw._generate_token(f"w-{i}", "analyst") for i in range(3)]
        first_token = tokens[0]
        # Issue one more — should evict the first
        gw._generate_token("w-overflow", "analyst")
        assert first_token not in gw.active_tokens, "Oldest token must be evicted"
        assert len(gw.active_tokens) <= 3

    # --- Cleanup ---

    def test_cleanup_expired_tokens_removes_stale(self, gw):
        import time

        uri, token = gw.issue_access_pass("worker-5", "analyst")
        # Manually expire the token
        with gw._tokens_lock:
            gw.active_tokens[token]["expiry"] = time.time() - 1
        removed = gw._cleanup_expired_tokens()
        assert removed >= 1
        assert token not in gw.active_tokens
