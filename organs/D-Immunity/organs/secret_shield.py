"""
---
Type: Module
Status: ACTIVE
Layer: L3
---
"""

from __future__ import annotations

import logging
import os
from pathlib import Path

from cryptography.fernet import Fernet

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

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
    def __init__(self, key_path: str = ".secret_key"):
        super().__init__(metadata_path="organs/D-Immunity/organs/secret_shield.py")
        self.root = Path(os.environ.get("BOS_ROOT", os.getcwd()))
        self.key_file = self.root / key_path
        self.cipher = self._init_cipher()

    def _init_cipher(self) -> Fernet:
        if not self.key_file.exists():
            key = Fernet.generate_key()
            self.key_file.write_bytes(key)
            _log.info("🛡️ [Shield] 已生成新的物理秘钥: {self.key_file}")
        else:
            key = self.key_file.read_bytes()
        return Fernet(key)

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
    secret = "sk-antigravity-test-12345"
    token = Shield.seal(secret)
    _log.info("🔒 [Shield] 已加密: {token[:20]}...")
    _log.info("🔓 [Shield] 已还原: {Shield.reveal(token)}")
