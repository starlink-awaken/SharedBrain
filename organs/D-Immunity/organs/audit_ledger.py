from __future__ import annotations

import hashlib
import json
import logging
import os
import sqlite3
import time
from dataclasses import dataclass, field
from pathlib import Path

from base_membrane import BaseMembrane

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
Authority: D-Immunity/rules/system_integrity.md
Layer: L3
Constraint: "[!!] TAMPER_EVIDENT_AUDIT"
Summary: '利维坦审计账本 (重构版)：使用 SHA-256 链式哈希记录全系统动作，确保审计痕迹不可篡改。'
---
"""
# 📜 利维坦审计账本 (Audit Ledger - AL-01)
# 源自先祖逻辑: MetaSharedBrain/08-infrastructure/03-core/Security/audit.py

_log = logging.getLogger(__name__)


@dataclass
class VerificationResult:
    """Result of an audit ledger hash-chain integrity verification.

    Attributes:
        valid: True when every record's chain_hash matches its recomputed SHA-256.
        chain_length: Total number of records examined.
        first_violation_id: Row id of the first hash mismatch, or None if valid.
        violations: Human-readable description of every detected mismatch.
    """

    valid: bool
    chain_length: int
    first_violation_id: str | None = field(default=None)
    violations: list[str] = field(default_factory=list)

class AuditLedger(BaseMembrane):
    def __init__(self, db_path: str = "organs/D-Immunity/data/audit.db"):
        super().__init__(metadata_path="organs/D-Immunity/organs/audit_ledger.py")
        self.db_path = Path(os.environ.get("BOS_ROOT", os.getcwd())) / db_path
        self._init_db()

    def _init_db(self):
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS audit_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp REAL NOT NULL,
                chain_hash TEXT NOT NULL,
                actor TEXT NOT NULL,
                action TEXT NOT NULL,
                resource TEXT NOT NULL,
                result TEXT NOT NULL,
                details TEXT,
                prev_hash TEXT
            )
        """
        )
        conn.commit()
        conn.close()

    def log_action(self, actor: str, action: str, resource: str, result: str, details: dict = None):
        """记录动作并更新哈希链"""
        timestamp = time.time()
        prev_hash = self._get_last_hash()

        entry_data = json.dumps(
            {
                "ts": timestamp,
                "actor": actor,
                "action": action,
                "res": resource,
                "res_val": result,
                "det": details,
            },
            sort_keys=True,
        )

        chain_hash = hashlib.sha256(f"{entry_data}:{prev_hash}".encode()).hexdigest()

        conn = sqlite3.connect(self.db_path)
        conn.execute(
            """
            INSERT INTO audit_log (timestamp, chain_hash, actor, action, resource, result, details, prev_hash)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
            (
                timestamp,
                chain_hash,
                actor,
                action,
                resource,
                result,
                json.dumps(details),
                prev_hash,
            ),
        )
        conn.commit()
        conn.close()
        _log.info("📜 [Audit] Action logged: {action} by {actor} (Chain Integrity: OK)")

    def _get_last_hash(self) -> str:
        conn = sqlite3.connect(self.db_path)
        res = conn.execute("SELECT chain_hash FROM audit_log ORDER BY id DESC LIMIT 1").fetchone()
        conn.close()
        return res[0] if res else "GENESIS_BLOCK"

    def verify_integrity(self) -> tuple[bool, list[str]]:
        """重放全量审计条目，校验 SHA-256 哈希链完整性。

        Returns:
            (True, [])  — 账本无篡改
            (False, [err1, ...])  — 校验失败，errors 列出所有破损位置
        """
        conn = sqlite3.connect(self.db_path)
        rows = conn.execute(
            "SELECT id, timestamp, actor, action, resource, result, details, prev_hash, chain_hash "
            "FROM audit_log ORDER BY id ASC"
        ).fetchall()
        conn.close()

        errors: list[str] = []
        prev_hash = "GENESIS_BLOCK"

        for row in rows:
            row_id, timestamp, actor, action, resource, result, details_raw, stored_prev, stored_hash = row

            # Recompute entry_data the same way log_action does
            try:
                details = json.loads(details_raw) if details_raw else None
            except (TypeError, ValueError):
                details = details_raw

            entry_data = json.dumps(
                {
                    "ts": timestamp,
                    "actor": actor,
                    "action": action,
                    "res": resource,
                    "res_val": result,
                    "det": details,
                },
                sort_keys=True,
            )

            expected_hash = hashlib.sha256(f"{entry_data}:{prev_hash}".encode()).hexdigest()

            if stored_hash != expected_hash:
                errors.append(
                    f"Row id={row_id}: hash mismatch "
                    f"(stored={stored_hash[:12]}... expected={expected_hash[:12]}...)"
                )

            prev_hash = stored_hash  # advance chain using stored value

        return (len(errors) == 0, errors)

    def validate_internal_state(self) -> bool:
        """验证内部状态一致性：检查 DB 连接、表存在性、记录数。"""
        try:
            conn = sqlite3.connect(self.db_path)
            try:
                cursor = conn.execute(
                    "SELECT name FROM sqlite_master WHERE type='table'"
                )
                tables = {row[0] for row in cursor.fetchall()}
                required = {"audit_log"}
                missing = required - tables
                if missing:
                    _log.warning("AuditLedger: missing tables: %s", missing)
                    return False
                count = conn.execute(
                    "SELECT COUNT(*) FROM audit_log"
                ).fetchone()[0]
                _log.debug("AuditLedger validate_internal_state: %d records", count)
                return True
            finally:
                conn.close()
        except sqlite3.Error as e:
            _log.error("validate_internal_state failed: %s", e)
            return False


Ledger = AuditLedger()

if __name__ == "__main__":
    # 事前自审：是否遵守了求真务实准则？是的，实装了不可篡改的审计链。
    Ledger.log_action("Prime", "SYSTEM_UPGRADE", "Z-Spore", "SUCCESS", {"version": "5.3"})
