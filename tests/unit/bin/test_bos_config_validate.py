from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Authority: bin/AGENTS.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Bos Config Validate ≡ Test
# 内涵 ≝ {Test, Bos, Config, Validate}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestBosConfigValidate)}
# 功能 ⊢ {Test_Bos, Bos_Config, Config_Init}
# =============================================================================



import bin.bos_config_validate as validator
from nucleus.Z_Microkernel.organs.state_mgmt_encrypted import generate_encryption_key


def test_password_like_encryption_key_requires_salt(monkeypatch) -> None:
    monkeypatch.setenv("BOS_STATEMGMT_ENCRYPTION_KEY", "password-like-secret")
    monkeypatch.delenv("BOS_STATEMGMT_SALT", raising=False)

    result = validator.check_environment_variables()

    assert result["status"] == "ERROR"
    assert any("BOS_STATEMGMT_SALT is required" in error for error in result["errors"])


def test_direct_encryption_key_without_salt_is_allowed(monkeypatch) -> None:
    monkeypatch.setenv("BOS_STATEMGMT_ENCRYPTION_KEY", generate_encryption_key())
    monkeypatch.delenv("BOS_STATEMGMT_SALT", raising=False)

    result = validator.check_environment_variables()

    assert result["status"] == "OK"
    assert result["errors"] == []
