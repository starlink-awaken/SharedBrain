from __future__ import annotations

import base64
import hashlib
import logging

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):

    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, *args: object, **kwargs: object) -> None:
            pass


"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for signature_validator.py'
Tags:
- auto-metadata
Authority: organs/D-Immunity/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Signature Validator ≡ Validator
# 内涵 ≝ {Signature, Validator}
# 外延 ≝ {e | e ∈ D-Immunity ∧ implements(e, SignatureValidator)}
# 功能 ⊢ {Signature_Validator, Init_Signature, Validate_Validator}
# =============================================================================


"""
数字签名验证器

职责:
1. 验证配置文件的数字签名
2. 验证规则文件的数字签名
3. 生成和验证签名

算法：RSA-2048 + SHA256
密钥管理：通过密钥管理系统 (KMS)
"""

_log = logging.getLogger(__name__)


class SignatureValidator(BaseMembrane):
    """
    数字签名验证器

    职责:
    1. 验证配置文件的数字签名
    2. 验证规则文件的数字签名
    3. 生成和验证签名

    算法：RSA-2048 + SHA256
    密钥管理：通过密钥管理系统 (KMS)
    """

    def __init__(
        self, public_key_path: str | None = None, private_key_path: str | None = None
    ) -> None:
        super().__init__()
        self._public_key = None
        self._private_key = None
        self._cryptography_available = False

        # 尝试加载 cryptography 库
        try:
            from cryptography.exceptions import InvalidSignature
            from cryptography.hazmat.backends import default_backend
            from cryptography.hazmat.primitives import hashes, serialization
            from cryptography.hazmat.primitives.asymmetric import padding, rsa

            self._cryptography_available = True
            self._hashes = hashes
            self._serialization = serialization
            self._rsa = rsa
            self._padding = padding
            self._default_backend = default_backend
            self._InvalidSignature = InvalidSignature

        except ImportError:
            # cryptography 库不可用时使用简单哈希验证 (仅用于测试)
            self._cryptography_available = False

        if public_key_path:
            self._public_key = self._load_public_key(public_key_path)

        if private_key_path:
            self._private_key = self._load_private_key(private_key_path)

    def _load_public_key(self, path: str) -> object | None:
        """加载公钥"""
        if not self._cryptography_available:
            return None

        with open(path, "rb") as f:
            return self._serialization.load_pem_public_key(
                f.read(), backend=self._default_backend()
            )

    def _load_private_key(self, path: str) -> object | None:
        """加载私钥"""
        if not self._cryptography_available:
            return None

        with open(path, "rb") as f:
            return self._serialization.load_pem_private_key(
                f.read(), password=None, backend=self._default_backend()
            )

    def sign(self, content: bytes) -> str:
        """
        生成数字签名

        Args:
            content: 待签名的内容

        Returns:
            Base64 编码的签名
        """
        if not self._private_key:
            if not self._cryptography_available:
                # 降级模式：使用简单哈希
                return base64.b64encode(hashlib.sha256(content).digest()).decode("utf-8")
            # 没有私钥但有 cryptography 时，生成一个简单哈希作为降级
            return base64.b64encode(hashlib.sha256(content).digest()).decode("utf-8")

        signature = self._private_key.sign(
            content,
            self._padding.PSS(
                mgf=self._padding.MGF1(self._hashes.SHA256()),
                salt_length=self._padding.PSS.MAX_LENGTH,
            ),
            self._hashes.SHA256(),
        )

        return base64.b64encode(signature).decode("utf-8")

    def verify(self, content: bytes, signature: str) -> bool:
        """
        验证数字签名

        Args:
            content: 原始内容
            signature: Base64 编码的签名

        Returns:
            验证是否通过
        """
        if not self._public_key:
            if not self._cryptography_available:
                # 降级模式：使用简单哈希验证
                expected_signature = base64.b64encode(hashlib.sha256(content).digest()).decode(
                    "utf-8"
                )
                return expected_signature == signature
            # 没有公钥但有 cryptography 时，使用简单哈希验证
            expected_signature = base64.b64encode(hashlib.sha256(content).digest()).decode("utf-8")
            return expected_signature == signature

        try:
            signature_bytes = base64.b64decode(signature)

            self._public_key.verify(
                signature_bytes,
                content,
                self._padding.PSS(
                    mgf=self._padding.MGF1(self._hashes.SHA256()),
                    salt_length=self._padding.PSS.MAX_LENGTH,
                ),
                self._hashes.SHA256(),
            )

            return True
        except self._InvalidSignature:
            return False
        except (OSError, ValueError, TypeError) as e:
            _log.debug("signature verification error: %s", e)
            return False

    def sign_yaml_file(self, yaml_path: str, signature_path: str) -> None:
        """
        对 YAML 文件生成签名

        Args:
            yaml_path: YAML 文件路径
            signature_path: 签名文件路径
        """
        with open(yaml_path, "rb") as f:
            content = f.read()

        signature = self.sign(content)

        with open(signature_path, "w") as f:
            f.write(signature)

    def verify_yaml_file(self, yaml_path: str, signature_path: str) -> bool:
        """
        验证 YAML 文件的签名

        Args:
            yaml_path: YAML 文件路径
            signature_path: 签名文件路径

        Returns:
            验证是否通过
        """
        with open(yaml_path, "rb") as f:
            content = f.read()

        with open(signature_path) as f:
            signature = f.read()

        return self.verify(content, signature)

    def generate_key_pair(self, private_key_path: str, public_key_path: str) -> None:
        """
        生成新的密钥对

        Args:
            private_key_path: 私钥保存路径
            public_key_path: 公钥保存路径
        """
        if not self._cryptography_available:
            raise RuntimeError("cryptography 库不可用，无法生成密钥对")

        # 生成私钥
        private_key = self._rsa.generate_private_key(
            public_exponent=65537, key_size=2048, backend=self._default_backend()
        )

        # 保存私钥
        with open(private_key_path, "wb") as f:
            f.write(
                private_key.private_bytes(
                    encoding=self._serialization.Encoding.PEM,
                    format=self._serialization.PrivateFormat.PKCS8,
                    encryption_algorithm=self._serialization.NoEncryption(),
                )
            )

        # 生成公钥
        public_key = private_key.public_key()

        # 保存公钥
        with open(public_key_path, "wb") as f:
            f.write(
                public_key.public_bytes(
                    encoding=self._serialization.Encoding.PEM,
                    format=self._serialization.PublicFormat.SubjectPublicKeyInfo,
                )
            )

        # 加载密钥
        self._private_key = private_key
        self._public_key = public_key
