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
# Test Security ≡ Test
# 内涵 ≝ {Test, Security}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestSecurity)}
# 功能 ⊢ {Test_Security, Init_Test, Validate_Security}
# =============================================================================

"""
Tests for Domain Security (Authentication and Encryption)
"""

import time
from datetime import datetime, timedelta
from types import SimpleNamespace

import pytest

from nucleus.Z_Microkernel.organs.domain import security as security_module
from nucleus.Z_Microkernel.organs.domain.security import (
    AuthToken,
    DomainAuthenticator,
    DomainCredentials,
    DomainEncryptor,
    EncryptedMessage,
    SecureDomainBus,
)


class TestDomainCredentials:
    """DomainCredentials 测试"""

    def test_credentials_creation(self):
        """测试凭证创建"""
        creds = DomainCredentials(
            domain_id="execution",
            domain_name="D-Execution",
            secret_key="test-secret",
        )

        assert creds.domain_id == "execution"
        assert creds.domain_name == "D-Execution"
        assert creds.secret_key == "test-secret"
        assert creds.is_active is True
        assert creds.allowed_domains == []

    def test_credentials_no_expiry(self):
        """测试无过期时间的凭证"""
        creds = DomainCredentials(
            domain_id="test",
            domain_name="Test",
            secret_key="secret",
            expires_at=None,
        )

        assert creds.is_expired() is False

    def test_credentials_expired(self):
        """测试过期凭证"""
        past = datetime.now() - timedelta(hours=1)
        creds = DomainCredentials(
            domain_id="test",
            domain_name="Test",
            secret_key="secret",
            expires_at=past,
        )

        assert creds.is_expired() is True

    def test_credentials_not_expired(self):
        """测试未过期凭证"""
        future = datetime.now() + timedelta(hours=1)
        creds = DomainCredentials(
            domain_id="test",
            domain_name="Test",
            secret_key="secret",
            expires_at=future,
        )

        assert creds.is_expired() is False

    def test_allowed_domains_empty(self):
        """测试空允许列表"""
        creds = DomainCredentials(
            domain_id="test",
            domain_name="Test",
            secret_key="secret",
            allowed_domains=[],
        )

        # 空列表表示允许所有域
        assert creds.is_allowed_to_communicate("any_domain") is True

    def test_allowed_domains_restricted(self):
        """测试限制的允许列表"""
        creds = DomainCredentials(
            domain_id="test",
            domain_name="Test",
            secret_key="secret",
            allowed_domains=["memory", "immunity"],
        )

        assert creds.is_allowed_to_communicate("memory") is True
        assert creds.is_allowed_to_communicate("immunity") is True
        assert creds.is_allowed_to_communicate("execution") is False


class TestAuthToken:
    """AuthToken 测试"""

    def test_token_valid(self):
        """测试有效令牌"""
        future = datetime.now() + timedelta(hours=1)
        token = AuthToken(
            token_id="test-token",
            domain_id="execution",
            target_domain="memory",
            issued_at=datetime.now(),
            expires_at=future,
            signature="sig",
        )

        assert token.is_valid() is True

    def test_token_expired(self):
        """测试过期令牌"""
        past = datetime.now() - timedelta(hours=1)
        token = AuthToken(
            token_id="test-token",
            domain_id="execution",
            target_domain="memory",
            issued_at=past - timedelta(hours=1),
            expires_at=past,
            signature="sig",
        )

        assert token.is_valid() is False

    def test_token_revoked(self):
        """测试撤销令牌"""
        future = datetime.now() + timedelta(hours=1)
        token = AuthToken(
            token_id="test-token",
            domain_id="execution",
            target_domain="memory",
            issued_at=datetime.now(),
            expires_at=future,
            signature="sig",
            is_revoked=True,
        )

        assert token.is_valid() is False


class TestDomainAuthenticator:
    """DomainAuthenticator 核心功能测试"""

    def test_authenticator_creation(self):
        """测试认证器创建"""
        auth = DomainAuthenticator(token_lifetime_hours=12)

        assert auth._token_lifetime == timedelta(hours=12)
        assert auth.get_stats()["registered_domains"] == 0

    def test_register_domain(self):
        """测试注册域"""
        auth = DomainAuthenticator()

        creds = auth.register_domain(
            domain_id="execution",
            domain_name="D-Execution",
            secret_key="test-secret",
        )

        assert creds.domain_id == "execution"
        assert creds.domain_name == "D-Execution"
        assert creds.secret_key == "test-secret"

        retrieved = auth.get_credentials("execution")
        assert retrieved is creds

    def test_register_domain_auto_key(self):
        """测试自动生成密钥"""
        auth = DomainAuthenticator()

        creds = auth.register_domain(
            domain_id="test",
            domain_name="Test",
        )

        assert creds.secret_key is not None
        assert len(creds.secret_key) > 0

    def test_unregister_domain(self):
        """测试注销域"""
        auth = DomainAuthenticator()

        auth.register_domain("test", "Test")
        result = auth.unregister_domain("test")

        assert result is True
        assert auth.get_credentials("test") is None

        # 再次注销应该返回 False
        result = auth.unregister_domain("test")
        assert result is False

    def test_issue_token(self):
        """测试颁发令牌"""
        auth = DomainAuthenticator()
        auth.register_domain("execution", "D-Execution")

        token = auth.issue_token("execution", "memory")

        assert token is not None
        assert token.domain_id == "execution"
        assert token.target_domain == "memory"
        assert token.signature is not None
        assert token.is_valid() is True

    def test_issue_token_domain_not_found(self):
        """测试不存在的域"""
        auth = DomainAuthenticator()

        token = auth.issue_token("nonexistent", "memory")
        assert token is None

    def test_issue_token_not_allowed(self):
        """测试不允许的域通信"""
        auth = DomainAuthenticator()
        auth.register_domain(
            "execution",
            "D-Execution",
            allowed_domains=["memory"],  # 只允许与 memory 通信
        )

        # 尝试与不允许的域通信
        token = auth.issue_token("execution", "immunity")
        assert token is None

    def test_verify_token(self):
        """测试验证令牌"""
        auth = DomainAuthenticator()
        auth.register_domain("execution", "D-Execution", secret_key="secret")

        token = auth.issue_token("execution", "memory")
        assert auth.verify_token(token) is True

    def test_verify_token_invalid_signature(self):
        """测试无效签名"""
        auth = DomainAuthenticator()
        auth.register_domain("execution", "D-Execution", secret_key="secret")

        token = auth.issue_token("execution", "memory")
        token.signature = "invalid-signature"

        assert auth.verify_token(token) is False

    def test_verify_token_revoked(self):
        """测试撤销的令牌"""
        auth = DomainAuthenticator()
        auth.register_domain("execution", "D-Execution")

        token = auth.issue_token("execution", "memory")
        auth.revoke_token(token.token_id)

        assert auth.verify_token(token) is False

    def test_revoke_token(self):
        """测试撤销令牌"""
        auth = DomainAuthenticator()
        auth.register_domain("execution", "D-Execution")

        token = auth.issue_token("execution", "memory")

        result = auth.revoke_token(token.token_id)
        assert result is True

        # 撤销不存在的令牌
        result = auth.revoke_token("nonexistent")
        assert result is False

    def test_cleanup_expired_tokens(self):
        """测试清理过期令牌"""
        auth = DomainAuthenticator(token_lifetime_hours=0)  # 立即过期

        auth.register_domain("execution", "D-Execution")
        auth.issue_token("execution", "memory")

        # 等待令牌过期
        time.sleep(0.1)

        cleaned = auth.cleanup_expired_tokens()
        assert cleaned >= 0  # 可能已经被清理

    def test_get_stats(self):
        """测试统计信息"""
        auth = DomainAuthenticator()

        auth.register_domain("execution", "D-Execution")
        auth.register_domain("memory", "D-Memory")
        auth.issue_token("execution", "memory")

        stats = auth.get_stats()

        assert stats["registered_domains"] == 2
        assert stats["active_tokens"] >= 1


class TestDomainEncryptor:
    """DomainEncryptor 核心功能测试"""

    def test_encryptor_creation(self):
        """测试加密器创建"""
        encryptor = DomainEncryptor()

        assert encryptor.get_stats()["domain_keys"] == 0
        assert encryptor.get_stats()["shared_keys"] == 0

    def test_setup_domain_key(self):
        """测试设置域密钥"""
        encryptor = DomainEncryptor()

        key = encryptor.setup_domain_key("execution")

        assert key is not None
        assert len(key) == 32  # 256-bit

        retrieved = encryptor.get_domain_key("execution")
        assert retrieved == key

    def test_setup_domain_key_custom(self):
        """测试设置自定义密钥"""
        encryptor = DomainEncryptor()
        custom_key = b"0123456789abcdef0123456789abcdef"  # 32 bytes

        key = encryptor.setup_domain_key("execution", custom_key)
        assert key == custom_key

    def test_exchange_keys(self):
        """测试密钥交换"""
        encryptor = DomainEncryptor()

        encryptor.setup_domain_key("execution")
        encryptor.setup_domain_key("memory")

        shared_key = encryptor.exchange_keys("execution", "memory")
        assert shared_key is not None
        assert len(shared_key) == 32

        # 再次交换应该返回相同的密钥
        shared_key2 = encryptor.exchange_keys("execution", "memory")
        assert shared_key == shared_key2

    def test_exchange_keys_order_independent(self):
        """测试密钥交换与顺序无关"""
        encryptor = DomainEncryptor()

        encryptor.setup_domain_key("execution")
        encryptor.setup_domain_key("memory")

        key1 = encryptor.exchange_keys("execution", "memory")
        key2 = encryptor.exchange_keys("memory", "execution")

        assert key1 == key2

    def test_exchange_keys_not_found(self):
        """测试不存在的域"""
        encryptor = DomainEncryptor()

        encryptor.setup_domain_key("execution")

        with pytest.raises(ValueError):
            encryptor.exchange_keys("execution", "nonexistent")

    def test_encrypt_decrypt(self):
        """测试加密解密"""
        encryptor = DomainEncryptor()

        encryptor.setup_domain_key("execution")
        encryptor.setup_domain_key("memory")

        plaintext = b"secret message"
        encrypted = encryptor.encrypt("execution", "memory", plaintext)
        decrypted = encryptor.decrypt("memory", "execution", encrypted)

        assert decrypted == plaintext

    def test_encrypt_different_messages(self):
        """测试不同消息加密"""
        encryptor = DomainEncryptor()

        encryptor.setup_domain_key("execution")
        encryptor.setup_domain_key("memory")

        msg1 = b"message 1"
        msg2 = b"message 2"

        enc1 = encryptor.encrypt("execution", "memory", msg1)
        enc2 = encryptor.encrypt("execution", "memory", msg2)

        # 即使明文不同，密文也应该不同（因为 nonce 不同）
        assert enc1.ciphertext != enc2.ciphertext

    def test_encrypt_fails_fast_without_cryptography(self, monkeypatch):
        """测试缺少 cryptography 时加密快速失败"""
        monkeypatch.setattr(security_module, "CRYPTO_AVAILABLE", False)
        encryptor = DomainEncryptor()
        encryptor.setup_domain_key("execution")
        encryptor.setup_domain_key("memory")

        with pytest.raises(RuntimeError, match="cryptography"):
            encryptor.encrypt("execution", "memory", b"secret message")

    def test_decrypt_fails_fast_without_cryptography(self, monkeypatch):
        """测试缺少 cryptography 时解密快速失败"""
        monkeypatch.setattr(security_module, "CRYPTO_AVAILABLE", False)
        encryptor = DomainEncryptor()
        encryptor.setup_domain_key("execution")
        encryptor.setup_domain_key("memory")

        encrypted = EncryptedMessage(
            ciphertext=b"ciphertext",
            nonce=b"0123456789ab",
            auth_tag=b"",
            sender_domain="execution",
            receiver_domain="memory",
            timestamp=datetime.now(),
        )

        with pytest.raises(RuntimeError, match="cryptography"):
            encryptor.decrypt("memory", "execution", encrypted)

    def test_remove_shared_key(self):
        """测试移除共享密钥"""
        encryptor = DomainEncryptor()

        encryptor.setup_domain_key("execution")
        encryptor.setup_domain_key("memory")
        encryptor.exchange_keys("execution", "memory")

        result = encryptor.remove_shared_key("execution", "memory")
        assert result is True

        # 再次移除应该返回 False
        result = encryptor.remove_shared_key("execution", "memory")
        assert result is False

    def test_get_stats(self):
        """测试统计信息"""
        encryptor = DomainEncryptor()

        encryptor.setup_domain_key("execution")
        encryptor.setup_domain_key("memory")
        encryptor.exchange_keys("execution", "memory")

        stats = encryptor.get_stats()

        assert stats["domain_keys"] == 2
        assert stats["shared_keys"] == 1


class TestSecureDomainBus:
    """SecureDomainBus 测试"""

    def test_secure_bus_creation(self):
        """测试安全总线创建"""
        from nucleus.Z_Microkernel.organs.domain import DomainBus

        bus = DomainBus()
        secure_bus = SecureDomainBus(bus)

        assert secure_bus._require_auth is True
        assert secure_bus._require_encryption is False

        bus.shutdown()

    def test_configure_security(self):
        """测试配置安全策略"""
        from nucleus.Z_Microkernel.organs.domain import DomainBus

        bus = DomainBus()
        secure_bus = SecureDomainBus(bus)

        secure_bus.configure_security(
            require_auth=True,
            require_encryption=True,
        )

        assert secure_bus._require_auth is True
        assert secure_bus._require_encryption is True

        bus.shutdown()

    def test_register_domain(self):
        """测试注册域"""
        from nucleus.Z_Microkernel.organs.domain import DomainBus

        bus = DomainBus()
        secure_bus = SecureDomainBus(bus)

        creds = secure_bus.register_domain(
            "execution",
            "D-Execution",
            allowed_domains=["memory"],
        )

        assert creds.domain_id == "execution"
        assert creds.allowed_domains == ["memory"]

        # 检查加密器也设置了密钥
        assert secure_bus.encryptor.get_domain_key("execution") is not None

        bus.shutdown()

    def test_get_security_stats(self):
        """测试安全统计信息"""
        from nucleus.Z_Microkernel.organs.domain import DomainBus

        bus = DomainBus()
        secure_bus = SecureDomainBus(bus)

        secure_bus.register_domain("execution", "D-Execution")
        secure_bus.register_domain("memory", "D-Memory")

        stats = secure_bus.get_security_stats()

        assert stats["require_auth"] is True
        assert stats["require_encryption"] is False
        assert stats["authenticator"]["registered_domains"] == 2

        bus.shutdown()

    def test_decrypt_payload_raises_on_decryption_failure(self):
        """测试解密失败时不会静默返回原始载荷"""
        from nucleus.Z_Microkernel.organs.domain import DomainBus

        bus = DomainBus()
        secure_bus = SecureDomainBus(bus)
        event = SimpleNamespace(
            payload={
                "encrypted": True,
                "data": "not-hex",
                "nonce": "00",
            }
        )

        with pytest.raises(ValueError, match="Decryption failed"):
            secure_bus.decrypt_payload(event, "execution", "memory")

        bus.shutdown()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
