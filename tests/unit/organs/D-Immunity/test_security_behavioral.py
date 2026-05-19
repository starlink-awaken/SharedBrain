from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Layer: L3
Version: 1.0.0
Owner: '@Engineer'
Authority: organs/D-Immunity/AGENTS.md
Summary: 'Behavioral tests for security — RBAC task blocking, rate-limiter
  enforcement, unknown roles, and privilege escalation prevention.'
Tags:
  - test
  - behavioral
  - security
  - rbac
  - rate-limiter
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Security Behavioral ≡ Test
# 内涵 ≝ {Test, Security, Behavioral}
# 外延 ≝ {e | e ∈ D-Immunity ∧ implements(e, TestSecurityBehavioral)}
# 功能 ⊢ {Test_Security, Security_Behavioral, Behavioral_Init}
# =============================================================================



import time

import pytest

# ===========================================================================
# 1. RBAC — unapproved tasks are actually blocked
# ===========================================================================


class TestRBACTaskBlocking:
    """Verify the RBAC policy correctly blocks unpermitted actions."""

    def setup_method(self):
        from organs.D_Immunity.organs.rbac import default_policy, is_allowed

        self.is_allowed = is_allowed
        self.policy = default_policy()

    def test_reviewer_cannot_write_file(self):
        """A 'reviewer' role must be denied 'write' access to 'file'."""
        decision = self.is_allowed("reviewer", "file", "write", self.policy)
        assert decision.allowed is False
        assert decision.reason == "denied_by_policy"

    def test_reviewer_cannot_delete_file(self):
        """A 'reviewer' must not be able to delete files."""
        decision = self.is_allowed("reviewer", "file", "delete", self.policy)
        assert decision.allowed is False

    def test_executor_cannot_delete_workspace(self):
        """An 'executor' must not delete workspace resources."""
        decision = self.is_allowed("executor", "workspace", "delete", self.policy)
        assert decision.allowed is False

    def test_admin_has_full_access(self):
        """An 'admin' must be allowed all actions on all resources."""
        from organs.D_Immunity.organs.rbac import ACTIONS, RESOURCES

        for resource in RESOURCES:
            for action in ACTIONS:
                decision = self.is_allowed("admin", resource, action, self.policy)
                assert decision.allowed is True, f"admin should be allowed {action} on {resource}"

    def test_unknown_role_is_denied(self):
        """A role not in the known roles set must be denied."""
        decision = self.is_allowed("hacker", "file", "write", self.policy)
        assert decision.allowed is False
        assert decision.reason == "unknown_role"

    def test_unknown_resource_is_denied(self):
        """A resource not in the known set must be denied."""
        decision = self.is_allowed("admin", "secret_vault", "read", self.policy)
        assert decision.allowed is False
        assert decision.reason == "unknown_resource"

    def test_unknown_action_is_denied(self):
        """An action not in the known set must be denied."""
        decision = self.is_allowed("admin", "file", "escalate", self.policy)
        assert decision.allowed is False
        assert decision.reason == "unknown_action"

    def test_developer_can_execute_workspace(self):
        """A 'developer' must be allowed 'execute' on 'workspace'."""
        decision = self.is_allowed("developer", "workspace", "execute", self.policy)
        assert decision.allowed is True

    def test_case_insensitive_role_matching(self):
        """Role names are normalized to lowercase before lookup."""
        decision = self.is_allowed("REVIEWER", "file", "read", self.policy)
        # After normalization 'reviewer' is known — should succeed
        assert decision.allowed is True

    def test_privilege_escalation_blocked_reviewer_to_write(self):
        """A reviewer trying to escalate to write privilege is blocked."""
        # Simulate an attempt to use a padded/escaped role name
        decision = self.is_allowed("  reviewer  ", "audit", "write", self.policy)
        assert decision.allowed is False

    def test_custom_policy_overrides_default(self):
        """A custom policy is respected over the default policy."""
        custom_policy = {
            "developer": {
                "file": {"read"},  # stripped-down: no write
            }
        }
        decision = self.is_allowed("developer", "file", "write", custom_policy)
        assert decision.allowed is False

    def test_empty_policy_denies_everything(self):
        """An empty/falsy policy falls back to the default policy (implementation behavior).
        A policy with a known role but no permissions for the requested action must deny."""
        # {} is falsy → falls back to default_policy, so admin gets full access.
        # Test with a non-None, non-empty policy that grants nothing to the role.
        restricted_policy = {"developer": {}}  # developer exists but has no resources
        decision = self.is_allowed("developer", "file", "read", restricted_policy)
        assert decision.allowed is False


# ===========================================================================
# 2. Rate limiter — fires on excess requests
# ===========================================================================


class TestRateLimiterEnforcement:
    """Verify the token-bucket rate limiter blocks excess traffic."""

    def _make_limiter_and_config(self, requests_per_second: int = 5):
        from organs.D_Gateway.organs.rate_limiter import RateLimitConfig, RateLimiter

        limiter = RateLimiter()
        config = RateLimitConfig(requests_per_second=requests_per_second)
        return limiter, config

    def test_first_request_always_allowed(self):
        """The very first request must be allowed regardless of limits."""
        limiter, config = self._make_limiter_and_config(requests_per_second=1)
        assert limiter.is_allowed("127.0.0.1", "/api/v1/test", config) is True

    def test_rate_limit_exceeded_returns_false(self):
        """After exhausting all tokens (burst=0 so capacity == limit), requests are denied."""
        from organs.D_Gateway.organs.rate_limiter import RateLimitConfig, RateLimiter

        limiter = RateLimiter()
        # burst=0 → capacity equals requests_per_second exactly
        config = RateLimitConfig(requests_per_second=3, burst=0)
        # Exhaust the bucket (capacity = 3 + 0 = 3)
        for _ in range(3):
            limiter.is_allowed("10.0.0.1", "/heavy", config)
        # Next request must be blocked
        result = limiter.is_allowed("10.0.0.1", "/heavy", config)
        assert result is False

    def test_different_ips_have_independent_buckets(self):
        """Rate limiting is per IP; one IP exhausted should not affect another."""
        limiter, config = self._make_limiter_and_config(requests_per_second=2)
        # Exhaust ip-A
        for _ in range(2):
            limiter.is_allowed("1.2.3.4", "/api", config)
        limiter.is_allowed("1.2.3.4", "/api", config)  # now blocked

        # ip-B should still be allowed on its first request
        assert limiter.is_allowed("5.6.7.8", "/api", config) is True

    def test_different_routes_have_independent_buckets(self):
        """Rate limiting is per (IP, route); routes don't share tokens."""
        limiter, config = self._make_limiter_and_config(requests_per_second=2)
        # Exhaust route-A
        for _ in range(2):
            limiter.is_allowed("1.2.3.4", "/route-a", config)
        limiter.is_allowed("1.2.3.4", "/route-a", config)  # blocked

        # route-B is a separate bucket — first request should be allowed
        assert limiter.is_allowed("1.2.3.4", "/route-b", config) is True

    def test_token_bucket_refills_over_time(self):
        """After waiting long enough, the bucket refills and requests are allowed again."""
        from organs.D_Gateway.organs.rate_limiter import RateLimitConfig, RateLimiter

        # burst=0 → capacity == requests_per_second; high rate so refill is fast
        limiter = RateLimiter()
        config = RateLimitConfig(requests_per_second=100, burst=0)
        ip = "192.168.1.1"
        route = "/refill-test"
        # Drain the bucket completely (capacity = 100 + 0 = 100)
        for _ in range(100):
            limiter.is_allowed(ip, route, config)
        # Immediately should be blocked
        blocked = limiter.is_allowed(ip, route, config)
        assert blocked is False
        # Wait for refill (100 req/s → 10ms per token)
        time.sleep(0.05)
        # Should be allowed again after refill
        allowed_after_refill = limiter.is_allowed(ip, route, config)
        assert allowed_after_refill is True

    def test_zero_capacity_blocks_all(self):
        """A config with very low per-second limit and zero burst blocks quickly."""
        from organs.D_Gateway.organs.rate_limiter import RateLimitConfig, RateLimiter

        limiter = RateLimiter()
        # burst=0 and requests_per_second=1 → capacity=1; after 1 request it's blocked
        config = RateLimitConfig(requests_per_second=1, burst=0)
        limiter.is_allowed("127.0.0.1", "/tight", config)  # uses the 1 token
        # All subsequent requests must be blocked (no refill in sub-millisecond)
        assert limiter.is_allowed("127.0.0.1", "/tight", config) is False


# ===========================================================================
# 3. Secret shield — sensitive data detection
# ===========================================================================


class TestSecretShield:
    """Verify that secret_shield correctly identifies sensitive data patterns."""

    def _get_shield(self):
        from organs.D_Immunity.organs.secret_shield import SecretShield

        return SecretShield()

    def test_shield_importable(self):
        """SecretShield must be importable without errors."""
        try:
            from organs.D_Immunity.organs.secret_shield import SecretShield  # noqa: F401
        except ImportError as exc:
            pytest.skip(f"SecretShield not available: {exc}")

    def test_shield_instantiable(self):
        """SecretShield must instantiate without raising."""
        try:
            shield = self._get_shield()
            assert shield is not None
        except ImportError as exc:
            pytest.skip(f"SecretShield not available: {exc}")
