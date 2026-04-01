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
# Test Oauth2 Server ≡ Test
# 内涵 ≝ {Test, Oauth2, Server}
# 外延 ≝ {e | e ∈ D-Gateway ∧ implements(e, TestOauth2Server)}
# 功能 ⊢ {Test_Oauth2, Oauth2_Server, Server_Init}
# =============================================================================

"""
Tests for OAuth2Server — token lifecycle, thread safety, and cleanup.

TDD-compliant per Nine Articles, Article III.
Covers: issuance, validation, expiry, revocation, cleanup, thread safety.
"""

import importlib.util
import threading
import time
from importlib import import_module
from pathlib import Path

import pytest

if __package__ in {None, ""}:
    bootstrap_path = Path(__file__).with_name("bootstrap.py")
    spec = importlib.util.spec_from_file_location(
        "tests_unit_organs_bootstrap",
        bootstrap_path,
    )
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load bootstrap helper from {bootstrap_path}")
    bootstrap_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bootstrap_module)
    ensure_project_root_on_sys_path = bootstrap_module.ensure_project_root_on_sys_path
else:
    ensure_project_root_on_sys_path = import_module(
        f"{__package__}.bootstrap"
    ).ensure_project_root_on_sys_path

ensure_project_root_on_sys_path(Path(__file__).resolve().parents[4])

from organs.D_Gateway.organs.auth_models import (
    AuthenticatedUser,
    GrantType,
    InvalidTokenError,
    OAuth2Client,
    TokenExpiredError,
    TokenRevokedError,
)
from organs.D_Gateway.organs.oauth2_server import OAuth2Server

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture()
def server() -> OAuth2Server:
    """OAuth2Server with deterministic JWT secret for reproducible tests."""
    return OAuth2Server(
        jwt_secret="test-secret-key-that-is-long-enough-for-sha256-minimum",
        jwt_issuer="test-issuer",
        access_token_lifetime=3600,
        refresh_token_lifetime=86400,
    )


@pytest.fixture()
def client(server: OAuth2Server) -> OAuth2Client:
    """Registered client with client_credentials grant."""
    c = OAuth2Client(
        client_name="test-client",
        client_secret="correct-secret",
        grant_types=[GrantType.CLIENT_CREDENTIALS, GrantType.AUTHORIZATION_CODE],
        scopes={"read", "write"},
    )
    server.register_client(c)
    return c


@pytest.fixture()
def token(server: OAuth2Server, client: OAuth2Client):
    """Issued OAuth2Token via client_credentials."""
    return server.issue_token(
        client_id=client.client_id,
        client_secret="correct-secret",
        grant_type=GrantType.CLIENT_CREDENTIALS,
        scope="read",
    )


# ===========================================================================
# 1. Token issuance
# ===========================================================================


class TestIssueToken:
    def test_issue_token_returns_jwt(self, server, client):
        """issue_token must return an OAuth2Token whose access_token is a JWT string."""
        tok = server.issue_token(
            client_id=client.client_id,
            client_secret="correct-secret",
            grant_type=GrantType.CLIENT_CREDENTIALS,
            scope="read",
        )
        # JWT has exactly 3 dot-separated segments
        assert isinstance(tok.access_token, str)
        assert tok.access_token.count(".") == 2

    def test_issue_token_includes_refresh_token(self, server, client):
        """Issued token must include a non-empty refresh_token."""
        tok = server.issue_token(
            client_id=client.client_id,
            client_secret="correct-secret",
            grant_type=GrantType.CLIENT_CREDENTIALS,
        )
        assert tok.refresh_token and len(tok.refresh_token) > 20

    def test_issue_token_wrong_secret_raises(self, server, client):
        """Wrong client_secret must raise AuthenticationError."""
        from organs.D_Gateway.organs.auth_models import AuthenticationError

        with pytest.raises(AuthenticationError):
            server.issue_token(
                client_id=client.client_id,
                client_secret="WRONG",
                grant_type=GrantType.CLIENT_CREDENTIALS,
            )

    def test_issue_token_unknown_client_raises(self, server):
        """Unknown client_id must raise AuthenticationError."""
        from organs.D_Gateway.organs.auth_models import AuthenticationError

        with pytest.raises(AuthenticationError):
            server.issue_token(
                client_id="ghost",
                client_secret="x",
                grant_type=GrantType.CLIENT_CREDENTIALS,
            )


# ===========================================================================
# 2. Token validation
# ===========================================================================


class TestValidateToken:
    def test_validate_valid_token(self, server, client, token):
        """validate_token on a fresh token must return an AuthenticatedUser."""
        user = server.validate_token(token.access_token)
        assert isinstance(user, AuthenticatedUser)
        assert user.user_id == client.client_id

    def test_validate_token_safe_valid_returns_user(self, server, client, token):
        """validate_token_safe on a fresh token must return AuthenticatedUser (not None)."""
        user = server.validate_token_safe(token.access_token)
        assert user is not None
        assert isinstance(user, AuthenticatedUser)

    def test_validate_expired_token_returns_none(self, server, client):
        """validate_token_safe on an expired token must return None."""
        # Issue a token that expires immediately
        short_server = OAuth2Server(
            jwt_secret="test-secret-key-that-is-long-enough-for-sha256-minimum",
            jwt_issuer="test-issuer",
            access_token_lifetime=1,  # 1 second
        )
        short_server.register_client(client)
        tok = short_server.issue_token(
            client_id=client.client_id,
            client_secret="correct-secret",
            grant_type=GrantType.CLIENT_CREDENTIALS,
            scope="read",
        )
        # Wait for expiry
        time.sleep(2)
        result = short_server.validate_token_safe(tok.access_token)
        assert result is None

    def test_validate_expired_token_raises(self, server, client):
        """validate_token (raising version) on an expired token must raise TokenExpiredError."""
        short_server = OAuth2Server(
            jwt_secret="test-secret-key-that-is-long-enough-for-sha256-minimum",
            jwt_issuer="test-issuer",
            access_token_lifetime=1,
        )
        short_server.register_client(client)
        tok = short_server.issue_token(
            client_id=client.client_id,
            client_secret="correct-secret",
            grant_type=GrantType.CLIENT_CREDENTIALS,
        )
        time.sleep(2)
        with pytest.raises(TokenExpiredError):
            short_server.validate_token(tok.access_token)

    def test_validate_invalid_signature_raises(self, server, client):
        """Tampered JWT signature must raise InvalidTokenError."""
        tok = server.issue_token(
            client_id=client.client_id,
            client_secret="correct-secret",
            grant_type=GrantType.CLIENT_CREDENTIALS,
        )
        # Tamper the signature (last segment)
        parts = tok.access_token.split(".")
        parts[2] = "invalidsignature"
        tampered = ".".join(parts)
        with pytest.raises(InvalidTokenError):
            server.validate_token(tampered)

    def test_validate_invalid_signature_safe_returns_none(self, server, client):
        """validate_token_safe on tampered JWT must return None."""
        tok = server.issue_token(
            client_id=client.client_id,
            client_secret="correct-secret",
            grant_type=GrantType.CLIENT_CREDENTIALS,
        )
        parts = tok.access_token.split(".")
        parts[2] = "invalidsignature"
        tampered = ".".join(parts)
        assert server.validate_token_safe(tampered) is None


# ===========================================================================
# 3. Refresh
# ===========================================================================


class TestRefreshAccessToken:
    def test_refresh_access_token_returns_new_token(self, server, client, token):
        refreshed = server.refresh_access_token(token.refresh_token)

        assert refreshed.access_token != token.access_token
        assert refreshed.refresh_token != token.refresh_token


# ===========================================================================
# 3. Revocation
# ===========================================================================


class TestRevokeToken:
    def test_revoke_token(self, server, client, token):
        """After revocation validate_token must raise TokenRevokedError."""
        server.revoke_token(token.access_token)
        with pytest.raises(TokenRevokedError):
            server.validate_token(token.access_token)

    def test_revoke_token_safe_returns_none(self, server, client, token):
        """After revocation validate_token_safe must return None."""
        server.revoke_token(token.access_token)
        assert server.validate_token_safe(token.access_token) is None

    def test_revoke_refresh_token_removes_from_store(self, server, client, token):
        """Revoking the refresh token must remove it from _tokens."""
        refresh = token.refresh_token
        server.revoke_token(refresh)
        with server._lock:
            assert refresh not in server._tokens


# ===========================================================================
# 4. Cleanup
# ===========================================================================


class TestCleanupExpiredTokens:
    def test_cleanup_expired_tokens(self, server, client):
        """cleanup_expired_tokens must remove expired tokens and return count."""
        short_server = OAuth2Server(
            jwt_secret="test-secret-key-that-is-long-enough-for-sha256-minimum",
            jwt_issuer="test-issuer",
            access_token_lifetime=1,  # is_expired uses access_token_lifetime via expires_in
            refresh_token_lifetime=86400,
        )
        short_server.register_client(client)

        # Issue 3 tokens
        for _ in range(3):
            short_server.issue_token(
                client_id=client.client_id,
                client_secret="correct-secret",
                grant_type=GrantType.CLIENT_CREDENTIALS,
            )

        # Verify 3 tokens stored
        with short_server._lock:
            assert len(short_server._tokens) == 3

        # Wait for access_token_lifetime expiry (is_expired checks issued_at + expires_in)
        time.sleep(2)

        removed = short_server.cleanup_expired_tokens()
        assert removed == 3
        with short_server._lock:
            assert len(short_server._tokens) == 0

    def test_cleanup_no_expired_returns_zero(self, server, client, token):
        """cleanup_expired_tokens on fresh tokens must return 0."""
        removed = server.cleanup_expired_tokens()
        assert removed == 0


# ===========================================================================
# 5. Thread safety
# ===========================================================================


class TestThreadSafety:
    def test_thread_safety_concurrent_issuance(self, server, client):
        """Two threads issuing tokens simultaneously must not raise or corrupt state."""
        errors: list[Exception] = []
        issued: list = []

        def _issue():
            try:
                tok = server.issue_token(
                    client_id=client.client_id,
                    client_secret="correct-secret",
                    grant_type=GrantType.CLIENT_CREDENTIALS,
                    scope="read",
                )
                issued.append(tok)
            except Exception as exc:  # noqa: BLE001
                errors.append(exc)

        threads = [threading.Thread(target=_issue) for _ in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=5)

        assert errors == [], f"Thread errors: {errors}"
        assert len(issued) == 10

    def test_thread_safety_concurrent_revocation(self, server, client):
        """Concurrent revocation of the same token must not raise."""
        tok = server.issue_token(
            client_id=client.client_id,
            client_secret="correct-secret",
            grant_type=GrantType.CLIENT_CREDENTIALS,
        )

        errors: list[Exception] = []

        def _revoke():
            try:
                server.revoke_token(tok.access_token)
            except Exception as exc:  # noqa: BLE001
                errors.append(exc)

        threads = [threading.Thread(target=_revoke) for _ in range(5)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=5)

        assert errors == [], f"Thread errors: {errors}"
