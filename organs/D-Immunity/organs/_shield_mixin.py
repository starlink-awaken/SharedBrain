from __future__ import annotations

import base64
import hashlib
import hmac
import logging
import os
import secrets

try:
    from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):
    BaseMembrane = object  # type: ignore[misc,assignment]

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 0.0.0
Owner: '@Sisyphus'
Layer: L0-L2
Constraint: "[!!] AUTO_ADDED_METADATA"
Summary: "Auto-added metadata for nucleus/Z-Microkernel/organs/_shield_mixin.py"
Tags:
- auto-metadata
Authority: organs/D-Immunity/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
#  Shield Mixin ≡ Module
# 内涵 ≝ {, Shield, Mixin}
# 外延 ≝ {e | e ∈ D-Immunity ∧ implements(e, ShieldMixin)}
# 功能 ⊢ {Shield_Mixin, Init_Shield, Validate_Mixin}
# =============================================================================


_log = logging.getLogger(__name__)


class ShieldMixin(BaseMembrane):
    """
    SHIELD pillar mixin: hashing, signing, verification, and encoding helpers.

    These utilities are available on any class that inherits ShieldMixin
    (including ImmuneLawSystem).
    """

    # ------------------------------------------------------------------
    # Hashing
    # ------------------------------------------------------------------

    def shield_hash(self, data: str) -> str:
        """Return the SHA-256 hex digest of *data*."""
        return hashlib.sha256(data.encode()).hexdigest()

    def shield_hash_bytes(self, data: bytes) -> str:
        """Return the SHA-256 hex digest of raw *data* bytes."""
        return hashlib.sha256(data).hexdigest()

    # ------------------------------------------------------------------
    # HMAC signing & verification
    # ------------------------------------------------------------------

    def _shield_key(self, key: str | None) -> bytes:
        """Resolve signing key: explicit *key* → env var → built-in default."""
        raw = key or os.environ.get("SHAREDBRAIN_SOVEREIGN_KEY", "sharedbrain-default-key")
        return raw.encode()

    def shield_sign(self, data: str, key: str | None = None) -> str:
        """
        HMAC-SHA256 signature of *data*.

        Uses *key* if provided, otherwise falls back to the
        ``SHAREDBRAIN_SOVEREIGN_KEY`` environment variable (or a safe default).
        """
        return hmac.new(self._shield_key(key), data.encode(), hashlib.sha256).hexdigest()

    def shield_verify(self, data: str, signature: str, key: str | None = None) -> bool:
        """
        Verify an HMAC-SHA256 *signature* over *data*.

        Returns ``True`` iff the signature matches (constant-time comparison).
        """
        expected = self.shield_sign(data, key)
        return hmac.compare_digest(expected, signature)

    # ------------------------------------------------------------------
    # Base-64 encoding helpers
    # ------------------------------------------------------------------

    def shield_encode(self, data: str) -> str:
        """Base-64 URL-safe encode *data* (returns a UTF-8 string)."""
        return base64.urlsafe_b64encode(data.encode()).decode()

    def shield_decode(self, encoded: str) -> str:
        """Base-64 URL-safe decode *encoded* back to a string."""
        return base64.urlsafe_b64decode(encoded.encode()).decode()

    def shield_encode_bytes(self, data: bytes) -> str:
        """Base-64 URL-safe encode raw *data* bytes."""
        return base64.urlsafe_b64encode(data).decode()

    def shield_decode_bytes(self, encoded: str) -> bytes:
        """Base-64 URL-safe decode *encoded* to raw bytes."""
        return base64.urlsafe_b64decode(encoded.encode())

    # ------------------------------------------------------------------
    # Random token generation
    # ------------------------------------------------------------------

    def shield_token(self, nbytes: int = 32) -> str:
        """Return a cryptographically secure random hex token of *nbytes* bytes."""
        return secrets.token_hex(nbytes)
