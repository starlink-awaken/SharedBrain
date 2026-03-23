# ---
# domain: D-Immunity
# layer: test
# status: active
# ---
"""SecretShield: file-permission hardening and encryption tests."""

from __future__ import annotations

import importlib
import stat

from cryptography.fernet import Fernet


def _reload_secret_shield(monkeypatch, security_tmp_path):
    monkeypatch.setenv("BOS_ROOT", str(security_tmp_path))
    module = importlib.import_module("organs.D_Immunity.organs.secret_shield")
    return importlib.reload(module)


def test_secret_file_permissions_strict(security_tmp_path, monkeypatch):
    """Secret key files must remain owner-readable/writable only."""
    module = _reload_secret_shield(monkeypatch, security_tmp_path)
    shield = module.SecretShield(key_path=".strict_key")
    mode = stat.S_IMODE(shield.key_file.stat().st_mode)
    assert mode == stat.S_IRUSR | stat.S_IWUSR


def test_secret_file_encrypted_at_rest(security_tmp_path, monkeypatch):
    """Sealed secrets are stored as tokens and reveal round-trips correctly."""
    module = _reload_secret_shield(monkeypatch, security_tmp_path)
    shield = module.SecretShield(key_path=".roundtrip_key")
    secret = "super-secret-data"
    token = shield.seal(secret)
    assert token != secret
    assert shield.reveal(token) == secret


def test_existing_insecure_key_file_is_hardened(security_tmp_path, monkeypatch):
    """Existing key files with loose permissions are automatically tightened."""
    key_path = security_tmp_path / ".legacy_key"
    key_path.write_bytes(Fernet.generate_key())
    key_path.chmod(0o644)

    module = _reload_secret_shield(monkeypatch, security_tmp_path)
    shield = module.SecretShield(key_path=".legacy_key")
    mode = stat.S_IMODE(shield.key_file.stat().st_mode)

    assert mode == stat.S_IRUSR | stat.S_IWUSR
