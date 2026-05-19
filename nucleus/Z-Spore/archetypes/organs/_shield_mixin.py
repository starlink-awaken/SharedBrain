from __future__ import annotations

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Copilot'
Authority: AGENTS.md
Layer: L0-L2
Summary: 'ILS SHIELD mixin archetype for hashing, signing, verification, and encoding.'
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
#  Shield Mixin ≡ Module
# 内涵 ≝ {, Shield, Mixin}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, ShieldMixin)}
# 功能 ⊢ {Shield_Mixin, Init_Shield, Validate_Mixin}
# =============================================================================



import base64
import hashlib
import hmac
import os
import secrets


class ShieldMixin:
    """SHIELD pillar mixin: hashing, signing, verification, and encoding helpers."""

    def shield_hash(self, data: str) -> str:
        return hashlib.sha256(data.encode()).hexdigest()

    def shield_hash_bytes(self, data: bytes) -> str:
        return hashlib.sha256(data).hexdigest()

    def _shield_key(self, key: str | None) -> bytes:
        raw = key or os.environ.get("SHAREDBRAIN_SOVEREIGN_KEY", "sharedbrain-default-key")
        return raw.encode()

    def shield_sign(self, data: str, key: str | None = None) -> str:
        return hmac.new(self._shield_key(key), data.encode(), hashlib.sha256).hexdigest()

    def shield_verify(self, data: str, signature: str, key: str | None = None) -> bool:
        expected = self.shield_sign(data, key)
        return hmac.compare_digest(expected, signature)

    def shield_encode(self, data: str) -> str:
        return base64.urlsafe_b64encode(data.encode()).decode()

    def shield_decode(self, encoded: str) -> str:
        return base64.urlsafe_b64decode(encoded.encode()).decode()

    def shield_encode_bytes(self, data: bytes) -> str:
        return base64.urlsafe_b64encode(data).decode()

    def shield_decode_bytes(self, encoded: str) -> bytes:
        return base64.urlsafe_b64decode(encoded.encode())

    def shield_token(self, nbytes: int = 32) -> str:
        return secrets.token_hex(nbytes)
