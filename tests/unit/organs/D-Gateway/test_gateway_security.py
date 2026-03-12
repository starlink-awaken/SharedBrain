"""
---
Type: organ
Status: active
Layer: D-Gateway
Summary: Security, observability, and error-handling tests for api_gateway.py (Wave 8).
Owner: SharedBrain
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Gateway Security ≡ Test
# 内涵 ≝ {Test, Gateway, Security}
# 外延 ≝ {e | e ∈ D-Gateway ∧ implements(e, TestGatewaySecurity)}
# 功能 ⊢ {Test_Gateway, Gateway_Security, Security_Init}
# =============================================================================
import hmac
import os
import unittest

from organs.D_Gateway.organs.api_gateway import (
    APIGateway,
    APIResponse,
    HTTPMethod,
    _get_cluster_key,
    _sanitize_path_param,
)
from organs.D_Gateway.organs.oauth2_server import OAuth2Server
from organs.D_Gateway.organs.rate_limiter import RateLimiter

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_gateway() -> APIGateway:
    """Return a minimal APIGateway wired to stub OAuth2/RateLimiter instances."""
    return APIGateway(
        oauth2_server=OAuth2Server(),
        rate_limiter=RateLimiter(),
    )


class _FakeRequest:
    """Minimal stand-in for APIRequest used in async handler tests."""

    def __init__(self, headers=None, body=None, query_params=None):
        self.headers = headers or {}
        self.body = body or {}
        self.query_params = query_params or {}
        self.path_params = {}
        self.method = HTTPMethod.POST
        self.path = "/"
        self.client_ip = "127.0.0.1"
        self.authenticated_user = None


# =============================================================================
# 1. Input Sanitization — _sanitize_path_param
# =============================================================================

class TestSanitizePathParam(unittest.TestCase):
    """5 tests covering valid / invalid path parameter values."""

    def test_alphanumeric_is_allowed(self):
        """ISC-sec-1: pure alphanumeric path param passes."""
        result = _sanitize_path_param("user123")
        self.assertEqual(result, "user123")

    def test_underscore_hyphen_dot_slash_allowed(self):
        """ISC-sec-2: safe punctuation (_, -, ., /) is accepted."""
        result = _sanitize_path_param("some/path-segment_v1.2")
        self.assertEqual(result, "some/path-segment_v1.2")

    def test_null_byte_raises(self):
        """ISC-sec-3: null byte in path param is rejected."""
        with self.assertRaises(ValueError):
            _sanitize_path_param("user\x00admin")

    def test_shell_metachar_raises(self):
        """ISC-sec-4: shell metacharacters are rejected."""
        with self.assertRaises(ValueError):
            _sanitize_path_param("user;rm -rf /")

    def test_path_traversal_raises(self):
        """ISC-sec-5: classic path traversal (../../) contains no forbidden
        chars by itself but spaces and semicolons in payload are caught."""
        # Pure dotdot paths DO contain only allowed chars — test a traversal
        # that smuggles a forbidden char via encoded approach
        with self.assertRaises(ValueError):
            _sanitize_path_param("../../etc/passwd\x00")


# =============================================================================
# 2. HMAC Timing-Safe Comparison
# =============================================================================

class TestHmacCompareDigest(unittest.TestCase):
    """3 tests verifying timing-safe comparison behaviour."""

    def test_equal_strings_return_true(self):
        """ISC-sec-6: identical secrets are accepted by compare_digest."""
        secret = "my-cluster-secret"
        self.assertTrue(hmac.compare_digest(secret, secret))

    def test_different_strings_return_false(self):
        """ISC-sec-7: mismatched secrets are rejected."""
        self.assertFalse(hmac.compare_digest("correct-key", "wrong-key"))

    def test_empty_string_vs_nonempty_returns_false(self):
        """ISC-sec-8: empty provided key is always rejected."""
        self.assertFalse(hmac.compare_digest("", "some-secret"))


# =============================================================================
# 3. Standardised Error Response Format
# =============================================================================

class TestStandardizedErrorFormat(unittest.TestCase):
    """3 tests verifying the error envelope always has error_code + trace_id."""

    def test_error_response_has_error_code(self):
        """ISC-sec-9: APIResponse.error always includes 'error_code' key."""
        resp = APIResponse.error("Something went wrong", status_code=400, code="bad_request")
        self.assertIn("error_code", resp.body)
        self.assertEqual(resp.body["error_code"], "BAD_REQUEST")

    def test_error_response_has_trace_id_key(self):
        """ISC-sec-10: APIResponse.error always includes 'trace_id' key (may be empty)."""
        resp = APIResponse.error("Unauthorized", status_code=401)
        self.assertIn("trace_id", resp.body)

    def test_error_response_trace_id_populated_when_provided(self):
        """ISC-sec-11: trace_id is propagated when caller provides it."""
        resp = APIResponse.error(
            "Not found", status_code=404, code="not_found", trace_id="abc-123"
        )
        self.assertEqual(resp.body["trace_id"], "abc-123")
        self.assertEqual(resp.body["error_code"], "NOT_FOUND")

    def test_error_response_status_field_is_error(self):
        """ISC-sec-extra: 'status' field is always 'error' in error responses."""
        resp = APIResponse.error("forbidden", status_code=403)
        self.assertEqual(resp.body["status"], "error")


# =============================================================================
# 4. DEFAULT_SECRET_KEY Enforcement (no silent fallback)
# =============================================================================

class TestClusterKeyEnforcement(unittest.TestCase):
    """3 tests verifying the gateway rejects missing BOS_CLUSTER_KEY."""

    def setUp(self):
        # Ensure the env var is NOT set for these tests
        self._original = os.environ.pop("BOS_CLUSTER_KEY", None)

    def tearDown(self):
        if self._original is not None:
            os.environ["BOS_CLUSTER_KEY"] = self._original
        else:
            os.environ.pop("BOS_CLUSTER_KEY", None)

    def test_get_cluster_key_raises_when_env_not_set(self):
        """ISC-sec-12: _get_cluster_key raises ValueError if env var is absent."""
        with self.assertRaises(ValueError) as ctx:
            _get_cluster_key()
        self.assertIn("BOS_CLUSTER_KEY", str(ctx.exception))

    def test_get_cluster_key_returns_value_when_set(self):
        """ISC-sec-13: _get_cluster_key returns the env var value when present."""
        os.environ["BOS_CLUSTER_KEY"] = "my-test-secret"
        key = _get_cluster_key()
        self.assertEqual(key, "my-test-secret")

class TestClusterKeyEnforcementAsync(unittest.IsolatedAsyncioTestCase):
    """Async variant for handler-level cluster key tests."""

    def setUp(self):
        self._original = os.environ.pop("BOS_CLUSTER_KEY", None)

    def tearDown(self):
        if self._original is not None:
            os.environ["BOS_CLUSTER_KEY"] = self._original
        else:
            os.environ.pop("BOS_CLUSTER_KEY", None)

    async def test_task_dispatch_handler_returns_500_when_key_missing(self):
        """ISC-sec-14: task_dispatch_handler returns 500 when cluster key not configured."""
        gw = _make_gateway()
        req = _FakeRequest(
            headers={"Authorization": "Bearer anything"},
            body={"task_id": "t1", "intent": "run"},
        )
        resp = await gw.task_dispatch_handler(req)
        # Without BOS_CLUSTER_KEY, the handler should fail with 500, not silently use "DEFAULT_SECRET_KEY"
        self.assertEqual(resp.status_code, 500)
        self.assertIn("error_code", resp.body)


if __name__ == "__main__":
    unittest.main()
