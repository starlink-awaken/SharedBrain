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
# Test Credentials ≡ Test
# 内涵 ≝ {Test, Credentials}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestCredentials)}
# 功能 ⊢ {Test_Credentials, Init_Test, Validate_Credentials}
# =============================================================================

# ---
# domain: D-Harvest
# layer: test
# status: active
# ---
"""Credential storage encryption tests."""


import importlib
import json
import stat


def _reload_credential_modules(monkeypatch, security_tmp_path):
    monkeypatch.setenv("BOS_ROOT", str(security_tmp_path))
    secret_module = importlib.import_module("organs.D_Immunity.organs.secret_shield")
    importlib.reload(secret_module)
    credentials_module = importlib.import_module("organs.D_Harvest.sources.credentials")
    return importlib.reload(credentials_module)


def test_credentials_encrypted_at_rest(security_tmp_path, monkeypatch):
    """Credential JSON must be sealed on disk and not leak plaintext secrets."""
    module = _reload_credential_modules(monkeypatch, security_tmp_path)
    injector = module.CredentialInjector(credential_dir=security_tmp_path / "creds")
    credential = module.Credential(credential_type="api_key", value="test-key-123")

    assert injector.set_credential("alpha", credential) is True

    stored_path = security_tmp_path / "creds" / "alpha.json"
    stored_text = stored_path.read_text(encoding="utf-8")
    stored_payload = json.loads(stored_text)

    assert "test-key-123" not in stored_text
    assert stored_payload["value"] != "test-key-123"
    assert stat.S_IMODE(stored_path.stat().st_mode) == stat.S_IRUSR | stat.S_IWUSR


def test_credential_roundtrip_decryption(security_tmp_path, monkeypatch):
    """Store credentials, reload, and verify values match the original."""
    module = _reload_credential_modules(monkeypatch, security_tmp_path)
    injector = module.CredentialInjector(credential_dir=security_tmp_path / "creds")
    original = module.Credential(
        credential_type="oauth_token",
        value="token-abc-123",
        metadata={"scope": "read"},
    )

    assert injector.set_credential("beta", original) is True
    loaded = injector.get_credential("beta")

    assert loaded is not None
    assert loaded.value == "token-abc-123"
    assert loaded.credential_type == "oauth_token"
    assert loaded.metadata == {"scope": "read"}


def test_plaintext_credential_migrated_on_read(security_tmp_path, monkeypatch):
    """Legacy plaintext credentials are accepted once and re-sealed on read."""
    module = _reload_credential_modules(monkeypatch, security_tmp_path)
    credential_dir = security_tmp_path / "creds"
    credential_dir.mkdir()
    legacy_path = credential_dir / "legacy.json"
    legacy_path.write_text(
        json.dumps(
            {
                "credential_type": "api_key",
                "value": "legacy-secret",
                "expires_at": None,
                "metadata": {},
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    injector = module.CredentialInjector(credential_dir=credential_dir)
    loaded = injector.get_credential("legacy")

    assert loaded is not None
    assert loaded.value == "legacy-secret"

    migrated_payload = json.loads(legacy_path.read_text(encoding="utf-8"))
    assert migrated_payload["value"] != "legacy-secret"


def test_invalid_sealed_token_is_rejected(security_tmp_path, monkeypatch):
    """Corrupted sealed tokens are rejected instead of crashing the loader."""
    module = _reload_credential_modules(monkeypatch, security_tmp_path)
    credential_dir = security_tmp_path / "creds"
    credential_dir.mkdir()
    broken_path = credential_dir / "broken.json"
    broken_path.write_text(
        json.dumps(
            {
                "credential_type": "api_key",
                "value": "gAAAA-invalid-token",
                "expires_at": None,
                "metadata": {},
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    injector = module.CredentialInjector(credential_dir=credential_dir)
    assert injector.get_credential("broken") is None
