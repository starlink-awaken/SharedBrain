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
# Test Mcp Auth ≡ Test
# 内涵 ≝ {Test, Mcp, Auth}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestMcpAuth)}
# 功能 ⊢ {Test_Mcp, Mcp_Auth, Auth_Init}
# =============================================================================

# ---
# domain: D-Gateway
# layer: unit
# status: active
# version: 1.0.0
# ---
"""
Unit tests for MCP Authentication Middleware.

Tests Bearer token generation, validation, and expiration handling.
"""


import os
import time
import unittest
from unittest.mock import patch

import organs.D_Gateway.organs.mcp_auth as mcp_auth_module
from organs.D_Gateway.organs.mcp_auth import (
    MCPAuthError,
    MCPAuthMiddleware,
    get_auth_middleware,
)


class TestMCPAuthMiddleware(unittest.TestCase):
    """Test cases for MCP Authentication Middleware."""

    def setUp(self):
        """Set up test fixtures."""
        self.sovereign_key = "test-sovereign-key-for-testing"
        self.auth = MCPAuthMiddleware(sovereign_key=self.sovereign_key, token_ttl=3600)

    def test_generate_token_format(self):
        """Test that generated tokens have correct format."""
        token = self.auth.generate_token()

        # Token should contain exactly one dot separating payload and signature
        self.assertIn(".", token)
        parts = token.split(".")
        self.assertEqual(len(parts), 2)

        payload_b64, signature = parts
        # Both parts should be non-empty
        self.assertGreater(len(payload_b64), 0)
        self.assertGreater(len(signature), 0)

    def test_generate_token_includes_nonce(self):
        """Test that generated tokens include unique nonce."""
        token1 = self.auth.generate_token()
        token2 = self.auth.generate_token()

        # Tokens should be different due to random nonce
        self.assertNotEqual(token1, token2)

    def test_valid_token_authentication(self):
        """Test that valid token passes authentication."""
        token = self.auth.generate_token()
        headers = {"Authorization": f"Bearer {token}"}

        # Should not raise any exception
        payload = self.auth.authenticate_request(headers)

        # Payload should contain exp and nonce
        self.assertIn("exp", payload)
        self.assertIn("nonce", payload)

    def test_missing_authorization_header(self):
        """Test that missing Authorization header is rejected."""
        headers = {}

        with self.assertRaises(MCPAuthError) as ctx:
            self.auth.authenticate_request(headers)

        self.assertEqual(ctx.exception.code, MCPAuthMiddleware.ERR_UNAUTHORIZED)
        self.assertIn("Missing Authorization", ctx.exception.message)

    def test_invalid_authorization_type(self):
        """Test that non-Bearer authorization is rejected."""
        headers = {"Authorization": "Basic some_credentials"}

        with self.assertRaises(MCPAuthError) as ctx:
            self.auth.authenticate_request(headers)

        self.assertEqual(ctx.exception.code, MCPAuthMiddleware.ERR_UNAUTHORIZED)
        self.assertIn("expected Bearer", ctx.exception.message)

    def test_empty_token(self):
        """Test that empty token is rejected."""
        headers = {"Authorization": "Bearer "}

        with self.assertRaises(MCPAuthError) as ctx:
            self.auth.authenticate_request(headers)

        self.assertEqual(ctx.exception.code, MCPAuthMiddleware.ERR_INVALID_TOKEN)

    def test_invalid_signature(self):
        """Test that token with invalid signature is rejected."""
        # Generate valid token
        valid_token = self.auth.generate_token()

        # Tamper with signature
        payload, sig = valid_token.rsplit(".", 1)
        tampered_token = f"{payload}.invalid_signature_12345"

        headers = {"Authorization": f"Bearer {tampered_token}"}

        with self.assertRaises(MCPAuthError) as ctx:
            self.auth.authenticate_request(headers)

        self.assertEqual(ctx.exception.code, MCPAuthMiddleware.ERR_INVALID_TOKEN)
        self.assertIn("signature", ctx.exception.message.lower())

    def test_token_expiration(self):
        """Test that expired tokens are rejected."""
        # Create middleware with very short TTL
        short_lived_auth = MCPAuthMiddleware(
            sovereign_key=self.sovereign_key,
            token_ttl=1  # 1 second TTL
        )

        token = short_lived_auth.generate_token()
        headers = {"Authorization": f"Bearer {token}"}

        # Wait for token to expire
        time.sleep(1.5)

        with self.assertRaises(MCPAuthError) as ctx:
            short_lived_auth.authenticate_request(headers)

        self.assertEqual(ctx.exception.code, MCPAuthMiddleware.ERR_TOKEN_EXPIRED)
        self.assertIn("expired", ctx.exception.message.lower())

    def test_malformed_token_missing_signature(self):
        """Test that token without signature is rejected."""
        headers = {"Authorization": "Bearer payload_without_signature"}

        with self.assertRaises(MCPAuthError) as ctx:
            self.auth.authenticate_request(headers)

        self.assertEqual(ctx.exception.code, MCPAuthMiddleware.ERR_INVALID_TOKEN)

    def test_different_keys_reject_same_token(self):
        """Test that token is only valid for the key that generated it."""
        token = self.auth.generate_token()

        # Create middleware with different key
        different_auth = MCPAuthMiddleware(
            sovereign_key="different-sovereign-key",
            token_ttl=3600
        )

        headers = {"Authorization": f"Bearer {token}"}

        with self.assertRaises(MCPAuthError) as ctx:
            different_auth.authenticate_request(headers)

        self.assertEqual(ctx.exception.code, MCPAuthMiddleware.ERR_INVALID_TOKEN)


class TestAuthMiddlewareSingleton(unittest.TestCase):
    """Test cases for global auth middleware singleton."""

    def setUp(self):
        """Reset singleton between singleton-specific test cases."""
        self._original_auth = mcp_auth_module._auth_middleware
        mcp_auth_module._auth_middleware = None

    def tearDown(self):
        """Restore singleton after singleton-specific test cases."""
        mcp_auth_module._auth_middleware = self._original_auth

    def test_singleton_returns_same_instance(self):
        """Test that get_auth_middleware returns the same instance."""
        auth1 = get_auth_middleware()
        auth2 = get_auth_middleware()

        self.assertIs(auth1, auth2)

    def test_singleton_uses_default_key(self):
        """Test that singleton loads SOVEREIGN_KEY from config."""
        auth = get_auth_middleware()

        # Generate a token
        token = auth.generate_token()

        # Token should be valid with the same instance
        headers = {"Authorization": f"Bearer {token}"}
        payload = auth.authenticate_request(headers)

        self.assertIn("exp", payload)
        self.assertIn("nonce", payload)

    def test_singleton_uses_env_key_when_config_import_is_unavailable(self):
        """Test env fallback remains available without importing D-Memory config."""

        original_import = __import__

        def guarded_import(name, globals=None, locals=None, fromlist=(), level=0):
            if name == "organs.D_Memory.organs.config":
                raise ImportError("config unavailable")
            return original_import(name, globals, locals, fromlist, level)

        with patch.dict(os.environ, {"SHAREDBRAIN_SOVEREIGN_KEY": "env-fallback-key"}, clear=False):
            with patch("builtins.__import__", side_effect=guarded_import):
                auth = get_auth_middleware()
                key = auth._get_sovereign_key()

        self.assertEqual(key, "env-fallback-key")


class TestTokenPayloadStructure(unittest.TestCase):
    """Test cases for token payload structure."""

    def setUp(self):
        """Set up test fixtures."""
        self.auth = MCPAuthMiddleware(sovereign_key="test-key")

    def test_payload_contains_exp_timestamp(self):
        """Test that payload contains expiration as Unix timestamp."""
        token = self.auth.generate_token(ttl=3600)
        headers = {"Authorization": f"Bearer {token}"}

        payload = self.auth.authenticate_request(headers)

        # exp should be a number (Unix timestamp)
        self.assertIsInstance(payload["exp"], int)

        # exp should be in the future
        self.assertGreater(payload["exp"], time.time())

        # exp should be approximately 1 hour from now
        expected_exp = int(time.time()) + 3600
        self.assertAlmostEqual(payload["exp"], expected_exp, delta=2)

    def test_payload_contains_nonce_string(self):
        """Test that payload contains nonce as string."""
        token = self.auth.generate_token()
        headers = {"Authorization": f"Bearer {token}"}

        payload = self.auth.authenticate_request(headers)

        # nonce should be a string
        self.assertIsInstance(payload["nonce"], str)
        # nonce should be non-empty (default is 32 hex chars)
        self.assertGreater(len(payload["nonce"]), 0)


if __name__ == "__main__":
    unittest.main()
