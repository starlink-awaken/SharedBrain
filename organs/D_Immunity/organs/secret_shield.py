from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Layer: L3
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""


import logging
import os
import stat
from pathlib import Path

from cryptography.fernet import Fernet

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Immunity_Organ ≡ Security_System
# 内涵 ≝ {Scan, Detect, Heal, Protect}
# 外延 ≝ {i | i ∈ D-Immunity ∧ protects(i, System)}
# 功能 ⊢ {ScanThreats, DetectViolations, HealSystem}
# =============================================================================

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Gemini-CLI'
Authority: organs/D-Immunity/AGENTS.md
Layer: L3
Constraint: "[!!] FERNET_SECRET_SHIELD"
Summary: '机密护盾 (重构版)：使用 Fernet 对系统敏感数据（如 API Key、Token）进行对称加密存储。'
---
"""
# 🛡️ 机密护盾 (Secret Shield - SS-01)
# 源自先祖逻辑: MetaSharedBrain/08-infrastructure/03-core/Security/encryption.py

_log = logging.getLogger(__name__)


class SecretShield(BaseMembrane):
    def __init__(self, key_path: str = ".secret_key") -> None:
        super().__init__(metadata_path="organs/D-Immunity/organs/secret_shield.py")
        self.root = Path(os.environ.get("BOS_ROOT", os.getcwd()))
        self.key_file = self.root / key_path
        self.cipher = self._init_cipher()

    def _init_cipher(self) -> Fernet:
        # Prefer environment variable over file-based key
        env_key = os.environ.get("FERNET_KEY")
        if env_key:
            _log.info("🛡️ [Shield] 从环境变量 FERNET_KEY 加载密钥")
            return Fernet(env_key.encode() if isinstance(env_key, str) else env_key)

        self.key_file.parent.mkdir(parents=True, exist_ok=True)
        self._check_key_permissions()

        if not self.key_file.exists():
            key = Fernet.generate_key()
            try:
                fd = os.open(
                    self.key_file,
                    os.O_WRONLY | os.O_CREAT | os.O_EXCL,
                    stat.S_IRUSR | stat.S_IWUSR,
                )
            except FileExistsError:
                key = self.key_file.read_bytes()
            else:
                with os.fdopen(fd, "wb") as key_handle:
                    key_handle.write(key)
                _log.info(f"🛡️ [Shield] 已生成新的物理秘钥: {self.key_file}")
        else:
            key = self.key_file.read_bytes()
        self._harden_key_permissions()
        return Fernet(key)

    def _check_key_permissions(self) -> None:
        """Log and warn if key file has overly permissive access."""
        desired_mode = stat.S_IRUSR | stat.S_IWUSR
        if self.key_file.exists():
            current_mode = stat.S_IMODE(self.key_file.stat().st_mode)
            if current_mode & ~desired_mode:
                _log.warning(
                    f"🛡️ [Shield] 秘钥文件权限过宽 (octal={oct(current_mode)})，存在未授权访问风险: {self.key_file}"
                )

    def _harden_key_permissions(self) -> None:
        """Keep the master key private to the current user."""
        desired_mode = stat.S_IRUSR | stat.S_IWUSR
        current_mode = stat.S_IMODE(self.key_file.stat().st_mode)
        if current_mode != desired_mode:
            self.key_file.chmod(desired_mode)
            _log.info(f"🛡️ [Shield] 已收紧秘钥文件权限: {self.key_file}")

    def seal(self, data: str) -> str:
        """加密数据 (Seal)"""
        return self.cipher.encrypt(data.encode()).decode()

    def reveal(self, token: str) -> str:
        """解密数据 (Reveal)"""
        return self.cipher.decrypt(token.encode()).decode()

    def validate_internal_state(self) -> bool:
        return self.key_file.exists()


Shield = SecretShield()

if __name__ == "__main__":
    # 事前自审：是否遵守了工具优先准则？是的，使用了 cryptography 标准库。
    # 动作是否真实？是的，生成物理秘钥文件并进行加解密测试。
    secret = "sk-antigravity-test-12345"  # noqa: S105 — demo-only placeholder, not a real key
    token = Shield.seal(secret)
    _log.info(f"🔒 [Shield] 已加密: {token[:20]}...")
    _log.info(f"🔓 [Shield] 已还原: {Shield.reveal(token)}")
