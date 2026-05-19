from __future__ import annotations

"""
---
Type: Kernel
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for security.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Security ≡ Module
# 内涵 ≝ {Security}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Security)}
# 功能 ⊢ {Init_Security, Execute_Security, Validate_Security}
# =============================================================================


"""
Domain Authentication and Encryption

Inter-domain security layer for authentication and encryption.
"""

import hashlib
import hmac
import logging
import secrets
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Any

_log = logging.getLogger(__name__)

try:
    from cryptography.hazmat.primitives import hashes, serialization  # noqa: F401
    from cryptography.hazmat.primitives.asymmetric import padding, rsa  # noqa: F401
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    from cryptography.hazmat.primitives.kdf.hkdf import HKDF
    from cryptography.x509 import load_pem_x509_certificate  # noqa: F401

    CRYPTO_AVAILABLE = True
except ImportError:
    CRYPTO_AVAILABLE = False

logger = logging.getLogger(__name__)


class AuthLevel(Enum):
    """认证级别"""

    NONE = "none"
    DOMAIN = "domain"  # 域级别认证
    SERVICE = "service"  # 服务级别认证
    MUTUAL = "mutual"  # 双向认证


class EncryptionMode(Enum):
    """加密模式"""

    NONE = "none"
    SYMMETRIC = "symmetric"  # AES-256
    ASYMMETRIC = "asymmetric"  # RSA


@dataclass
class DomainCredentials:
    """域凭证"""

    domain_id: str
    domain_name: str
    secret_key: str
    public_key: str | None = None
    private_key: str | None = None
    certificate: str | None = None
    allowed_domains: list[str] = field(default_factory=list)
    auth_level: AuthLevel = AuthLevel.DOMAIN
    created_at: datetime = field(default_factory=datetime.now)
    expires_at: datetime | None = None
    is_active: bool = True

    def is_expired(self) -> bool:
        """检查凭证是否过期"""
        if self.expires_at is None:
            return False
        return datetime.now() > self.expires_at

    def is_allowed_to_communicate(self, target_domain: str) -> bool:
        """检查是否允许与目标域通信"""
        if not self.allowed_domains:
            return True
        return target_domain in self.allowed_domains


@dataclass
class AuthToken:
    """认证令牌"""

    token_id: str
    domain_id: str
    target_domain: str
    issued_at: datetime
    expires_at: datetime
    signature: str
    payload: dict[str, Any] = field(default_factory=dict)
    is_revoked: bool = False

    def is_valid(self) -> bool:
        """检查令牌是否有效"""
        if self.is_revoked:
            return False
        if datetime.now() > self.expires_at:
            return False
        return True


@dataclass
class EncryptedMessage:
    """加密消息"""

    ciphertext: bytes
    nonce: bytes
    auth_tag: bytes
    sender_domain: str
    receiver_domain: str
    timestamp: datetime
    encryption_mode: EncryptionMode = EncryptionMode.SYMMETRIC

    def to_bytes(self) -> bytes:
        """转换为字节流"""
        return (
            self.ciphertext
            + self.nonce
            + self.auth_tag
            + self.sender_domain.encode()
            + self.receiver_domain.encode()
            + int(self.timestamp.timestamp()).to_bytes(8, "big")
        )


class DomainAuthenticator:
    """
    域间认证器

    职责:
    1. 管理域凭证
    2. 颁发和验证认证令牌
    3. 执行认证策略

    Example:
        >>> auth = DomainAuthenticator()
        >>>
        >>> # 注册域凭证
        >>> auth.register_domain(
        ...     domain_id="execution",
        ...     domain_name="D-Execution",
        ...     secret_key="secure-secret-key"
        ... )
        >>>
        >>> # 颁发令牌
        >>> token = auth.issue_token("execution", "memory")
        >>>
        >>> # 验证令牌
        >>> is_valid = auth.verify_token(token)
    """

    def __init__(self, token_lifetime_hours: int = 24):
        self._credentials: dict[str, DomainCredentials] = {}
        self._tokens: dict[str, AuthToken] = {}
        self._revoked_tokens: set[str] = set()
        self._token_lifetime = timedelta(hours=token_lifetime_hours)
        self._lock = __import__("threading").RLock()

    def register_domain(
        self,
        domain_id: str,
        domain_name: str,
        secret_key: str = None,
        allowed_domains: list[str] = None,
        auth_level: AuthLevel = AuthLevel.DOMAIN,
    ) -> DomainCredentials:
        """
        注册域凭证

        Args:
            domain_id: 域唯一标识
            domain_name: 域名称
            secret_key: 密钥，如果不提供则自动生成
            allowed_domains: 允许通信的域列表
            auth_level: 认证级别

        Returns:
            DomainCredentials: 域凭证
        """
        if secret_key is None:
            secret_key = secrets.token_urlsafe(32)

        credentials = DomainCredentials(
            domain_id=domain_id,
            domain_name=domain_name,
            secret_key=secret_key,
            allowed_domains=allowed_domains or [],
            auth_level=auth_level,
        )

        with self._lock:
            self._credentials[domain_id] = credentials

        logger.info(f"Registered domain: {domain_name} ({domain_id})")
        return credentials

    def unregister_domain(self, domain_id: str) -> bool:
        """注销域凭证"""
        with self._lock:
            if domain_id not in self._credentials:
                return False
            del self._credentials[domain_id]
            logger.info(f"Unregistered domain: {domain_id}")
            return True

    def get_credentials(self, domain_id: str) -> DomainCredentials | None:
        """获取域凭证"""
        with self._lock:
            return self._credentials.get(domain_id)

    def issue_token(
        self,
        source_domain_id: str,
        target_domain_id: str,
        payload: dict[str, Any] = None,
    ) -> AuthToken | None:
        """
        颁发认证令牌

        Args:
            source_domain_id: 源域 ID
            target_domain_id: 目标域 ID
            payload: 令牌载荷

        Returns:
            AuthToken: 认证令牌，如果源域不存在则返回 None
        """
        with self._lock:
            credentials = self._credentials.get(source_domain_id)
            if credentials is None:
                logger.error(f"Domain {source_domain_id} not found")
                return None

            # 检查是否允许与目标域通信
            if not credentials.is_allowed_to_communicate(target_domain_id):
                logger.error(
                    f"Domain {source_domain_id} is not allowed to communicate "
                    f"with {target_domain_id}"
                )
                return None

            # 创建令牌
            now = datetime.now()
            token_id = secrets.token_urlsafe(16)
            expires_at = now + self._token_lifetime

            # 生成签名
            signature_data = (
                f"{token_id}:{source_domain_id}:{target_domain_id}:{expires_at.isoformat()}"
            )
            signature = hmac.new(
                credentials.secret_key.encode(),
                signature_data.encode(),
                hashlib.sha256,
            ).hexdigest()

            token = AuthToken(
                token_id=token_id,
                domain_id=source_domain_id,
                target_domain=target_domain_id,
                issued_at=now,
                expires_at=expires_at,
                signature=signature,
                payload=payload or {},
            )

            self._tokens[token_id] = token
            logger.debug(f"Issued token for {source_domain_id} -> {target_domain_id}")
            return token

    def verify_token(self, token: AuthToken) -> bool:
        """
        验证认证令牌

        Args:
            token: 待验证的令牌

        Returns:
            bool: 令牌是否有效
        """
        with self._lock:
            # 检查令牌是否被撤销
            if token.token_id in self._revoked_tokens:
                logger.warning(f"Token {token.token_id} is revoked")
                return False

            # 检查令牌是否过期
            if not token.is_valid():
                logger.warning(f"Token {token.token_id} is expired or invalid")
                return False

            # 获取源域凭证
            credentials = self._credentials.get(token.domain_id)
            if credentials is None:
                logger.error(f"Domain {token.domain_id} not found")
                return False

            # 验证签名
            signature_data = f"{token.token_id}:{token.domain_id}:{token.target_domain}:{token.expires_at.isoformat()}"
            expected_signature = hmac.new(
                credentials.secret_key.encode(),
                signature_data.encode(),
                hashlib.sha256,
            ).hexdigest()

            if not hmac.compare_digest(token.signature, expected_signature):
                logger.warning(f"Token {token.token_id} has invalid signature")
                return False

            # 检查是否允许与目标域通信
            if not credentials.is_allowed_to_communicate(token.target_domain):
                logger.warning(
                    f"Domain {token.domain_id} is not allowed to communicate "
                    f"with {token.target_domain}"
                )
                return False

            logger.debug(f"Token {token.token_id} verified successfully")
            return True

    def revoke_token(self, token_id: str) -> bool:
        """撤销令牌"""
        with self._lock:
            if token_id not in self._tokens:
                return False
            self._tokens[token_id].is_revoked = True
            self._revoked_tokens.add(token_id)
            logger.info(f"Revoked token: {token_id}")
            return True

    def cleanup_expired_tokens(self) -> int:
        """清理过期令牌"""
        with self._lock:
            now = datetime.now()
            expired = [
                token_id for token_id, token in self._tokens.items() if now > token.expires_at
            ]

            for token_id in expired:
                del self._tokens[token_id]
                self._revoked_tokens.discard(token_id)

            if expired:
                logger.info(f"Cleaned up {len(expired)} expired tokens")

            return len(expired)

    def get_stats(self) -> dict[str, Any]:
        """获取认证器统计信息"""
        with self._lock:
            return {
                "registered_domains": len(self._credentials),
                "active_tokens": sum(1 for t in self._tokens.values() if t.is_valid()),
                "revoked_tokens": len(self._revoked_tokens),
                "expired_tokens": sum(1 for t in self._tokens.values() if not t.is_valid()),
            }


class DomainEncryptor:
    """
    域间加密器

    职责:
    1. 提供 AES-256-GCM 对称加密
    2. 提供 RSA 非对称加密
    3. 管理加密密钥

    Example:
        >>> encryptor = DomainEncryptor()
        >>>
        >>> # 设置域密钥
        >>> encryptor.setup_domain_key("execution")
        >>> encryptor.setup_domain_key("memory")
        >>>
        >>> # 交换密钥
        >>> encryptor.exchange_keys("execution", "memory")
        >>>
        >>> # 加密消息
        >>> encrypted = encryptor.encrypt(
        ...     "execution", "memory", b"secret data"
        ... )
        >>>
        >>> # 解密消息
        >>> decrypted = encryptor.decrypt("memory", "execution", encrypted)
    """

    def __init__(self):
        if not CRYPTO_AVAILABLE:
            logger.warning(
                "cryptography library not available; encryption requests will fail fast"
            )

        self._domain_keys: dict[str, bytes] = {}  # domain_id -> secret key
        self._shared_keys: dict[str, bytes] = {}  # "domain1:domain2" -> shared key
        self._lock = __import__("threading").RLock()

    @staticmethod
    def _require_strong_crypto(operation: str) -> None:
        """Require the cryptography backend for encryption/decryption."""
        if not CRYPTO_AVAILABLE:
            raise RuntimeError(
                f"cryptography library is required to {operation}; insecure fallback is disabled"
            )

    def setup_domain_key(self, domain_id: str, key: bytes = None) -> bytes:
        """
        设置域密钥

        Args:
            domain_id: 域 ID
            key: 密钥，如果不提供则自动生成

        Returns:
            bytes: 域密钥
        """
        if key is None:
            key = secrets.token_bytes(32)  # 256-bit key

        with self._lock:
            self._domain_keys[domain_id] = key

        logger.info(f"Setup key for domain: {domain_id}")
        return key

    def get_domain_key(self, domain_id: str) -> bytes | None:
        """获取域密钥"""
        with self._lock:
            return self._domain_keys.get(domain_id)

    def exchange_keys(self, domain1: str, domain2: str) -> bytes:
        """
        在两个域之间建立共享密钥

        使用 HKDF 从两个域的密钥派生共享密钥

        Args:
            domain1: 域 1 ID
            domain2: 域 2 ID

        Returns:
            bytes: 共享密钥
        """
        key_pair_id = ":".join(sorted([domain1, domain2]))

        with self._lock:
            if key_pair_id in self._shared_keys:
                return self._shared_keys[key_pair_id]

            key1 = self._domain_keys.get(domain1)
            key2 = self._domain_keys.get(domain2)

            if key1 is None or key2 is None:
                raise ValueError(f"Domain key not found for {domain1} or {domain2}")

            # 使用 HKDF 派生共享密钥
            if CRYPTO_AVAILABLE:
                shared_key = HKDF(
                    algorithm=hashes.SHA256(),
                    length=32,
                    salt=None,
                    info=f"shared-key-{key_pair_id}".encode(),
                ).derive(key1 + key2)
            else:
                # Fallback: simple hash-based derivation
                shared_key = hashlib.sha256(key1 + key2 + key_pair_id.encode()).digest()

            self._shared_keys[key_pair_id] = shared_key
            logger.debug(f"Established shared key for {domain1} <-> {domain2}")

            return shared_key

    def encrypt(
        self,
        sender_domain: str,
        receiver_domain: str,
        plaintext: bytes,
    ) -> EncryptedMessage:
        """
        加密消息

        Args:
            sender_domain: 发送域 ID
            receiver_domain: 接收域 ID
            plaintext: 明文数据

        Returns:
            EncryptedMessage: 加密消息

        Raises:
            ValueError: 如果共享密钥不存在
        """
        self._require_strong_crypto("encrypt domain payloads")
        shared_key = self.exchange_keys(sender_domain, receiver_domain)

        if CRYPTO_AVAILABLE:
            aesgcm = AESGCM(shared_key)
            nonce = secrets.token_bytes(12)  # 96-bit nonce
            ciphertext = aesgcm.encrypt(nonce, plaintext, None)

        return EncryptedMessage(
            ciphertext=ciphertext,
            nonce=nonce,
            auth_tag=b"",  # AES-GCM 将 tag 附加在 ciphertext 后面
            sender_domain=sender_domain,
            receiver_domain=receiver_domain,
            timestamp=datetime.now(),
            encryption_mode=EncryptionMode.SYMMETRIC,
        )

    def decrypt(
        self,
        receiver_domain: str,
        sender_domain: str,
        encrypted: EncryptedMessage,
    ) -> bytes:
        """
        解密消息

        Args:
            receiver_domain: 接收域 ID
            sender_domain: 发送域 ID
            encrypted: 加密消息

        Returns:
            bytes: 解密后的明文

        Raises:
            ValueError: 如果共享密钥不存在或解密失败
        """
        self._require_strong_crypto("decrypt domain payloads")
        shared_key = self.exchange_keys(sender_domain, receiver_domain)

        if CRYPTO_AVAILABLE:
            aesgcm = AESGCM(shared_key)
            try:
                plaintext = aesgcm.decrypt(encrypted.nonce, encrypted.ciphertext, None)
            except Exception as exc:
                raise ValueError("Encrypted payload authentication failed") from exc

        return plaintext

    def remove_shared_key(self, domain1: str, domain2: str) -> bool:
        """移除共享密钥"""
        key_pair_id = ":".join(sorted([domain1, domain2]))

        with self._lock:
            if key_pair_id in self._shared_keys:
                del self._shared_keys[key_pair_id]
                logger.debug(f"Removed shared key for {domain1} <-> {domain2}")
                return True
            return False

    def get_stats(self) -> dict[str, Any]:
        """获取加密器统计信息"""
        with self._lock:
            return {
                "domain_keys": len(self._domain_keys),
                "shared_keys": len(self._shared_keys),
                "crypto_available": CRYPTO_AVAILABLE,
            }


class SecureDomainBus:
    """
    安全域总线

    在 DomainBus 基础上增加认证和加密层

    Example:
        >>> from nucleus.Z_Microkernel.organs.domain import DomainBus
        >>>
        >>> bus = DomainBus()
        >>> secure_bus = SecureDomainBus(bus)
        >>>
        >>> # 注册域
        >>> secure_bus.register_domain("execution", "D-Execution")
        >>> secure_bus.register_domain("memory", "D-Memory")
        >>>
        >>> # 发布加密消息
        >>> await secure_bus.publish_secure(
        ...     "execution", "memory", event, encrypt=True
        ... )
    """

    def __init__(self, bus: Any):
        self.bus = bus
        self.authenticator = DomainAuthenticator()
        self.encryptor = DomainEncryptor()
        self._require_auth = True
        self._require_encryption = False
        self._lock = __import__("threading").RLock()

    def configure_security(
        self,
        require_auth: bool = True,
        require_encryption: bool = False,
    ) -> None:
        """
        配置安全策略

        Args:
            require_auth: 是否要求认证
            require_encryption: 是否要求加密
        """
        self._require_auth = require_auth
        self._require_encryption = require_encryption
        logger.info(f"Security configured: auth={require_auth}, encryption={require_encryption}")

    def register_domain(
        self,
        domain_id: str,
        domain_name: str,
        allowed_domains: list[str] = None,
    ) -> DomainCredentials:
        """注册域并设置密钥"""
        credentials = self.authenticator.register_domain(
            domain_id=domain_id,
            domain_name=domain_name,
            allowed_domains=allowed_domains,
        )
        self.encryptor.setup_domain_key(domain_id)
        return credentials

    async def publish_secure(
        self,
        source_domain: str,
        target_domain: str,
        event: Any,
        encrypt: bool = None,
    ) -> bool:
        """
        发布安全消息

        Args:
            source_domain: 源域 ID
            target_domain: 源域 ID
            event: 事件对象
            encrypt: 是否加密，如果为 None 则使用默认配置

        Returns:
            bool: 发布是否成功
        """
        if encrypt is None:
            encrypt = self._require_encryption

        # 认证检查
        if self._require_auth:
            credentials = self.authenticator.get_credentials(source_domain)
            if credentials is None:
                logger.error(f"Unauthenticated domain: {source_domain}")
                return False

            if not credentials.is_allowed_to_communicate(target_domain):
                logger.error(
                    f"Domain {source_domain} not allowed to communicate with {target_domain}"
                )
                return False

        # 加密
        if encrypt and event.payload:
            import json

            plaintext = json.dumps(event.payload).encode()
            encrypted = self.encryptor.encrypt(source_domain, target_domain, plaintext)
            event.payload = {
                "encrypted": True,
                "data": encrypted.ciphertext.hex(),
                "nonce": encrypted.nonce.hex(),
            }

        return await self.bus.publish(target_domain, event)

    def decrypt_payload(self, event: Any, source_domain: str, target_domain: str) -> dict[str, Any]:
        """
        解密消息载荷

        Args:
            event: 事件对象
            source_domain: 源域 ID
            target_domain: 目标域 ID

        Returns:
            Dict: 解密后的载荷
        """
        import json

        if not event.payload.get("encrypted"):
            return event.payload

        try:
            ciphertext = bytes.fromhex(event.payload["data"])
            nonce = bytes.fromhex(event.payload["nonce"])

            encrypted = EncryptedMessage(
                ciphertext=ciphertext,
                nonce=nonce,
                auth_tag=b"",
                sender_domain=source_domain,
                receiver_domain=target_domain,
                timestamp=datetime.now(),
            )

            plaintext = self.encryptor.decrypt(target_domain, source_domain, encrypted)
            return json.loads(plaintext)
        except Exception as e:
            logger.error(f"Decryption failed: {e}")
            raise ValueError("Decryption failed") from e

    def get_security_stats(self) -> dict[str, Any]:
        """获取安全统计信息"""
        return {
            "require_auth": self._require_auth,
            "require_encryption": self._require_encryption,
            "authenticator": self.authenticator.get_stats(),
            "encryptor": self.encryptor.get_stats(),
        }
