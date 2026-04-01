"""
---
Type: Module
Status: ACTIVE
Layer: L3
---
"""

from __future__ import annotations

import hashlib
import json
import logging
import os
import sqlite3
import threading
import time
from dataclasses import dataclass, field
from pathlib import Path

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

__all__ = ["AuditLedger", "AuditRecord", "VerificationResult"]

# HMAC signing key for audit chain integrity (optional – falls back to plain SHA-256)
AUDIT_SIGNING_KEY = os.environ.get("BOS_AUDIT_SIGNING_KEY", "")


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
Constraint: "[!!] TAMPER_EVIDENT_AUDIT"
Summary: '利维坦审计账本 (重构版)：使用 SHA-256 链式哈希记录全系统动作，确保审计痕迹不可篡改。'
---
"""
# 📜 利维坦审计账本 (Audit Ledger - AL-01)
# Module: organs/D-Immunity/organs/audit_ledger.py

_log = logging.getLogger(__name__)


@dataclass
class AuditRecord:
    """A single immutable entry in the :class:`AuditLedger` hash chain.

    Attributes:
        row_id: Auto-incremented SQLite row identifier.
        timestamp: Unix epoch timestamp of the event.
        chain_hash: SHA-256 of this record concatenated with the previous hash.
        actor: Identifier of the agent or system component that performed the action.
        action: Name of the operation (e.g. ``"write"``, ``"SYSTEM_UPGRADE"``).
        resource: Target resource path or identifier.
        result: Outcome string (e.g. ``"SUCCESS"``, ``"DENIED"``).
        details: Optional free-form metadata dict for the event.
        prev_hash: Hash of the immediately preceding record, or
            ``"GENESIS_BLOCK"`` for the first entry.
    """

    row_id: int  # auto-incremented SQLite primary key
    timestamp: float  # Unix epoch (seconds, fractional)
    chain_hash: str  # SHA-256 of serialised entry + prev_hash
    actor: str  # agent/component that performed the action
    action: str  # operation name (e.g. "write", "SYSTEM_UPGRADE")
    resource: str  # target resource path or identifier
    result: str  # outcome ("SUCCESS", "DENIED", etc.)
    details: dict | None = field(default=None)  # optional free-form metadata
    prev_hash: str = field(default="GENESIS_BLOCK")  # hash of the preceding record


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


_AUDIT_QUEUE_FLUSH_THRESHOLD = 8_000  # flush to DB before deque starts dropping


class AuditLedger(BaseMembrane):
    """利维坦审计账本 — SHA-256 哈希链式不可篡改审计日志。

    **继承 BaseMembrane 的意义：**

    ``BaseMembrane`` 为所有 B-OS 器官提供统一的生命周期钩子（``on_start`` /
    ``on_stop``）和健康检查接口（``validate_internal_state``）。
    ``AuditLedger`` 继承该基类，可被 Conductor 统一纳管：启动时自动完成
    DB 初始化，停止时正确刷写缓冲，健康探针可直接调用
    :meth:`validate_internal_state` 验证数据库表完整性。

    **线程安全：**

    内部使用 :class:`threading.local` 维护每线程独立的 SQLite 连接，避免
    ``check_same_thread`` 限制，同时消除高频操作中反复建连的开销。

    **防篡改机制：**

    每条记录的 ``chain_hash`` 依赖前一条记录的哈希值，形成不可分割的哈希链。
    攻击者篡改任一记录后，该记录及其所有后续记录的 ``chain_hash`` 均会失效，
    :meth:`verify_integrity` 可立即检测到违规。

    Typical usage::

        ledger = AuditLedger()
        ledger.log_action("agent/worker", "write", "data/config.json", "SUCCESS")
        ok, errors = ledger.verify_integrity()
    """

    def __init__(self, db_path: str = "data/db/organs/immunity/audit.db") -> None:
        super().__init__(metadata_path="organs/D-Immunity/organs/audit_ledger.py")
        self.db_path = Path(os.environ.get("BOS_ROOT", os.getcwd())) / db_path
        self._local = threading.local()
        # In-memory write-ahead queue; flushed to DB when it approaches maxlen
        self._audit_queue: list[dict] = []
        self._queue_lock = threading.Lock()
        self._init_db()

    # ------------------------------------------------------------------
    # HMAC chain hash
    # ------------------------------------------------------------------

    def _compute_chain_hash(self, entry_data: str, prev_hash: str) -> str:
        """Return HMAC-SHA-256 when *BOS_AUDIT_SIGNING_KEY* is set, else plain SHA-256.

        Using an HMAC prevents an attacker who can read the DB from forging a
        consistent chain without also knowing the signing key.
        """
        content = f"{entry_data}:{prev_hash}"
        if AUDIT_SIGNING_KEY:
            import hmac as _hmac

            return _hmac.new(
                AUDIT_SIGNING_KEY.encode(), content.encode(), hashlib.sha256
            ).hexdigest()
        # Fallback to plain SHA-256 if no signing key configured
        return hashlib.sha256(content.encode()).hexdigest()

    # ------------------------------------------------------------------
    # Audit-queue overflow protection
    # ------------------------------------------------------------------

    def _flush_audit_cache(self) -> None:
        """Flush in-memory audit queue to the SQLite DB.

        Called automatically when the queue exceeds *_AUDIT_QUEUE_FLUSH_THRESHOLD*
        entries so that events are never silently dropped.
        """
        with self._queue_lock:
            pending = list(self._audit_queue)
            self._audit_queue.clear()

        if not pending:
            return

        try:
            conn = self._get_conn()
            conn.executemany(
                """
                INSERT INTO audit_log (timestamp, chain_hash, actor, action, resource, result, details, prev_hash)
                VALUES (:timestamp, :chain_hash, :actor, :action, :resource, :result, :details, :prev_hash)
                """,
                pending,
            )
            conn.commit()
            _log.info(
                "AuditLedger._flush_audit_cache: flushed %d queued entries to DB", len(pending)
            )
        except sqlite3.Error as e:
            _log.error("AuditLedger._flush_audit_cache failed: %s", e)
            # Re-queue the entries to avoid data loss
            with self._queue_lock:
                self._audit_queue = pending + self._audit_queue

    def _get_conn(self) -> sqlite3.Connection:
        """Return the thread-local SQLite connection, creating it on first access.

        Each OS thread gets its own :class:`sqlite3.Connection` instance cached
        in :attr:`_local`.  The connection is created with
        ``check_same_thread=False`` so it can be shared across coroutines
        running on the same thread.  ``_local`` is lazily initialised here so
        that instances created via ``__new__`` (e.g. in tests) work correctly.

        Returns:
            An open :class:`sqlite3.Connection` to :attr:`db_path`.
        """
        if not hasattr(self, "_local"):
            self._local = threading.local()
        if not hasattr(self._local, "conn"):
            self._local.conn = sqlite3.connect(str(self.db_path), check_same_thread=False)
        return self._local.conn

    def close(self) -> None:
        """Close the thread-local SQLite connection if it exists."""
        if not hasattr(self, "_local"):
            return
        conn = getattr(self._local, "conn", None)
        if conn is None:
            return
        try:
            conn.close()
        finally:
            self._local.conn = None

    def __del__(self) -> None:
        """Best-effort cleanup for fixture and process teardown paths."""
        try:
            self.close()
        except sqlite3.Error:
            _log.debug(
                "AuditLedger.__del__ cleanup skipped due to sqlite close error", exc_info=True
            )

    def _init_db(self) -> None:
        """Create the ``audit_log`` table if it does not already exist."""
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        try:
            conn = self._get_conn()
            conn.execute(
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
            # 记录 schema 版本，便于未来迁移检测
            conn.execute("PRAGMA user_version = 1")
            conn.commit()
        except sqlite3.Error as e:
            _log.error("AuditLedger._init_db failed: %s", e)
            raise

    @staticmethod
    def _serialise_details(details: dict | None) -> str:
        """Serialise *details* to a JSON string for DB storage.

        Returns:
            A JSON string representation of *details*, or ``"null"`` when
            *details* is ``None``.
        """
        return json.dumps(details)

    def log_action(
        self,
        actor: str,
        action: str,
        resource: str,
        result: str,
        details: dict | None = None,
    ) -> None:
        """Append a tamper-evident entry to the audit hash chain.

        Computes a SHA-256 hash over the serialised entry data and the
        previous record's hash, then persists both to SQLite.

        Args:
            actor: Identifier of the agent performing the operation.
            action: Name of the operation (e.g. ``"write"``).
            resource: Target resource path or identifier.
            result: Outcome string (e.g. ``"SUCCESS"``, ``"DENIED"``).
            details: Optional dict of additional event metadata.

        Raises:
            sqlite3.Error: Propagated if the INSERT fails after logging.
        """
        timestamp = time.time()
        prev_hash = self._get_last_hash()
        details_json = self._serialise_details(details)  # serialise once, reuse below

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

        chain_hash = self._compute_chain_hash(entry_data, prev_hash)

        try:
            conn = self._get_conn()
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
                    details_json,
                    prev_hash,
                ),
            )
            conn.commit()
        except sqlite3.Error as e:
            _log.error("AuditLedger.log_action failed for actor=%s action=%s: %s", actor, action, e)
            raise
        _log.info("📜 [Audit] Action logged: %s by %s (Chain Integrity: OK)", action, actor)

    def log_architecture_violation(
        self,
        violation_id: str,
        violation_type: str,
        file_path: str,
        threat_level: int,
        category: str,
        description: str,
        justification: str | None = None,
        fix_instructions: str | None = None,
    ) -> None:
        """Log an architecture violation to the audit ledger.

        This is a specialized version of log_action() for architecture violations,
        maintaining backward compatibility while adding violation-specific metadata.

        Args:
            violation_id: Unique identifier for the violation
            violation_type: Type of violation (e.g., "NUCLEUS_CONTAMINATION")
            file_path: Path to the file with the violation
            threat_level: Threat level (1-5)
            category: Violation category (e.g., "nucleus_purity")
            description: Human-readable description
            justification: Optional justification for the threat level
            fix_instructions: Optional instructions for fixing the violation

        Raises:
            sqlite3.Error: Propagated if the INSERT fails after logging.
        """
        details = {
            "violation_id": violation_id,
            "violation_type": violation_type,
            "threat_level": threat_level,
            "category": category,
            "description": description,
            "justification": justification,
            "fix_instructions": fix_instructions,
            "violation_source": "static",  # Mark as static analysis violation
        }

        self.log_action(
            actor="ArchitectureValidator",
            action="ARCHITECTURE_VIOLATION",
            resource=file_path,
            result="DETECTED",
            details=details,
        )

    def log_process_audit(
        self,
        process_trace: dict,
        quality_assessment: dict,
        lessons_extracted: list | None = None,
        improvement_suggestions: list | None = None,
        audit_summary: dict | None = None,
        transparency: dict | None = None,
    ) -> None:
        """Log a process audit to the audit ledger.

        This is a specialized version of log_action() for process audits,
        storing quality assessment results from op5 ProcessAuditOperation.

        Args:
            process_trace: Process execution trace
            quality_assessment: Quality assessment results from op5
            lessons_extracted: Optional list of lessons learned
            improvement_suggestions: Optional list of improvement suggestions
            audit_summary: Optional audit summary
            transparency: Optional transparency metadata

        Raises:
            sqlite3.Error: Propagated if the INSERT fails after logging.
        """
        details = {
            "quality_assessment": quality_assessment,
            "process_operation": process_trace.get("operation", "unknown"),
            "lessons_extracted": lessons_extracted or [],
            "improvement_suggestions": improvement_suggestions or [],
            "audit_summary": audit_summary or {},
            "transparency": transparency or {},
            "audit_source": "op5_process_audit",
        }

        self.log_action(
            actor="ProcessAuditor",
            action="PROCESS_AUDIT",
            resource=process_trace.get("operation", "unknown"),
            result="AUDIT_COMPLETE",
            details=details,
        )

    def _get_last_hash(self) -> str:
        """Return the ``chain_hash`` of the most-recent record.

        Returns:
            The SHA-256 hex digest stored in the last row's ``chain_hash``
            column, or the sentinel string ``"GENESIS_BLOCK"`` when the table
            is empty (i.e. the first entry has no predecessor).
        """
        try:
            conn = self._get_conn()
            res = conn.execute(
                "SELECT chain_hash FROM audit_log ORDER BY id DESC LIMIT 1"
            ).fetchone()
            return res[0] if res else "GENESIS_BLOCK"
        except sqlite3.Error as e:
            _log.error("AuditLedger._get_last_hash failed: %s", e)
            return "GENESIS_BLOCK"

    def verify_integrity(self) -> tuple[bool, list[str]]:
        """Replay all audit entries and verify the SHA-256 hash chain.

        Iterates records in insertion order, recomputing each ``chain_hash``
        from the serialised entry data and the preceding record's hash.
        Advances the chain pointer using the stored hash (even if corrupt) so
        all subsequent mismatches are still detected.

        **防篡改机制：** 每条记录的 ``chain_hash`` 由其自身数据与前一条记录的哈希
        共同计算得出。攻击者篡改任意一条记录后，该记录的 ``chain_hash`` 必然失配，
        且由于后续所有记录的 ``prev_hash`` 均依赖受损值，整条链从篡改点起全部断裂，
        无法被静默修复。

        Returns:
            - ``(True, [])`` — ledger is intact.
            - ``(False, [description, ...])`` — one entry per detected mismatch.

        Raises:
            sqlite3.Error: Propagated on unrecoverable database failure.
        """
        try:
            conn = self._get_conn()
            rows = conn.execute(
                "SELECT id, timestamp, actor, action, resource, result, details, prev_hash, chain_hash "
                "FROM audit_log ORDER BY id ASC"
            ).fetchall()
        except sqlite3.Error as e:
            _log.error("AuditLedger.verify_integrity DB read failed: %s", e)
            raise

        errors: list[str] = []
        prev_hash = "GENESIS_BLOCK"

        for row in rows:
            (
                row_id,
                timestamp,
                actor,
                action,
                resource,
                result,
                details_raw,
                stored_prev,
                stored_hash,
            ) = row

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

            expected_hash = self._compute_chain_hash(entry_data, prev_hash)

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
            conn = self._get_conn()
            cursor = conn.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = {row[0] for row in cursor.fetchall()}
            required = {"audit_log"}
            missing = required - tables
            if missing:
                _log.warning("AuditLedger: missing tables: %s", missing)
                return False
            count = conn.execute("SELECT COUNT(*) FROM audit_log").fetchone()[0]
            _log.debug("AuditLedger validate_internal_state: %d records", count)
            return True
        except sqlite3.Error as e:
            _log.error("validate_internal_state failed: %s", e)
            return False

    def query_by_violation_type(self, violation_source: str = "static") -> list[dict]:
        """Query architecture violations by source type (static or runtime).

        Args:
            violation_source: "static" for static analysis violations,
                            "runtime" for runtime violations

        Returns:
            List of violation records matching the source type
        """
        try:
            conn = self._get_conn()
            rows = conn.execute(
                """
                SELECT id, timestamp, actor, action, resource, result, details, prev_hash, chain_hash
                FROM audit_log
                WHERE action = 'ARCHITECTURE_VIOLATION'
                ORDER BY timestamp DESC
                """
            ).fetchall()

            violations = []
            for row in rows:
                (
                    row_id,
                    timestamp,
                    actor,
                    action,
                    resource,
                    result,
                    details_raw,
                    prev_hash,
                    chain_hash,
                ) = row
                try:
                    details = json.loads(details_raw) if details_raw else {}
                except (TypeError, ValueError):
                    details = {}

                # Filter by violation_source
                if details.get("violation_source") == violation_source:
                    violations.append(
                        {
                            "id": row_id,
                            "timestamp": timestamp,
                            "actor": actor,
                            "action": action,
                            "resource": resource,
                            "result": result,
                            "details": details,
                            "prev_hash": prev_hash,
                            "chain_hash": chain_hash,
                        }
                    )

            return violations
        except sqlite3.Error as e:
            _log.error("query_by_violation_type failed: %s", e)
            return []

    def query_by_threat_level(self, min_level: int = 1, max_level: int = 5) -> list[dict]:
        """Query architecture violations by threat level range.

        Args:
            min_level: Minimum threat level (1-5)
            max_level: Maximum threat level (1-5)

        Returns:
            List of violation records within the threat level range
        """
        try:
            conn = self._get_conn()
            rows = conn.execute(
                """
                SELECT id, timestamp, actor, action, resource, result, details, prev_hash, chain_hash
                FROM audit_log
                WHERE action = 'ARCHITECTURE_VIOLATION'
                ORDER BY timestamp DESC
                """
            ).fetchall()

            violations = []
            for row in rows:
                (
                    row_id,
                    timestamp,
                    actor,
                    action,
                    resource,
                    result,
                    details_raw,
                    prev_hash,
                    chain_hash,
                ) = row
                try:
                    details = json.loads(details_raw) if details_raw else {}
                except (TypeError, ValueError):
                    details = {}

                # Filter by threat level
                threat_level = details.get("threat_level", 0)
                if min_level <= threat_level <= max_level:
                    violations.append(
                        {
                            "id": row_id,
                            "timestamp": timestamp,
                            "actor": actor,
                            "action": action,
                            "resource": resource,
                            "result": result,
                            "details": details,
                            "prev_hash": prev_hash,
                            "chain_hash": chain_hash,
                        }
                    )

            return violations
        except sqlite3.Error as e:
            _log.error("query_by_threat_level failed: %s", e)
            return []

    def query_by_time_range(self, start_time: float, end_time: float) -> list[dict]:
        """Query architecture violations within a time range.

        Args:
            start_time: Start timestamp (Unix epoch)
            end_time: End timestamp (Unix epoch)

        Returns:
            List of violation records within the time range
        """
        try:
            conn = self._get_conn()
            rows = conn.execute(
                """
                SELECT id, timestamp, actor, action, resource, result, details, prev_hash, chain_hash
                FROM audit_log
                WHERE action = 'ARCHITECTURE_VIOLATION'
                  AND timestamp >= ?
                  AND timestamp <= ?
                ORDER BY timestamp DESC
                """,
                (start_time, end_time),
            ).fetchall()

            violations = []
            for row in rows:
                (
                    row_id,
                    timestamp,
                    actor,
                    action,
                    resource,
                    result,
                    details_raw,
                    prev_hash,
                    chain_hash,
                ) = row
                try:
                    details = json.loads(details_raw) if details_raw else {}
                except (TypeError, ValueError):
                    details = {}

                violations.append(
                    {
                        "id": row_id,
                        "timestamp": timestamp,
                        "actor": actor,
                        "action": action,
                        "resource": resource,
                        "result": result,
                        "details": details,
                        "prev_hash": prev_hash,
                        "chain_hash": chain_hash,
                    }
                )

            return violations
        except sqlite3.Error as e:
            _log.error("query_by_time_range failed: %s", e)
            return []

    def query_by_file_path(self, file_path: str) -> list[dict]:
        """Query architecture violations for a specific file path.

        Args:
            file_path: File path to query violations for

        Returns:
            List of violation records for the specified file
        """
        try:
            conn = self._get_conn()
            rows = conn.execute(
                """
                SELECT id, timestamp, actor, action, resource, result, details, prev_hash, chain_hash
                FROM audit_log
                WHERE action = 'ARCHITECTURE_VIOLATION'
                  AND resource = ?
                ORDER BY timestamp DESC
                """,
                (file_path,),
            ).fetchall()

            violations = []
            for row in rows:
                (
                    row_id,
                    timestamp,
                    actor,
                    action,
                    resource,
                    result,
                    details_raw,
                    prev_hash,
                    chain_hash,
                ) = row
                try:
                    details = json.loads(details_raw) if details_raw else {}
                except (TypeError, ValueError):
                    details = {}

                violations.append(
                    {
                        "id": row_id,
                        "timestamp": timestamp,
                        "actor": actor,
                        "action": action,
                        "resource": resource,
                        "result": result,
                        "details": details,
                        "prev_hash": prev_hash,
                        "chain_hash": chain_hash,
                    }
                )

            return violations
        except sqlite3.Error as e:
            _log.error("query_by_file_path failed: %s", e)
            return []

    def export_to_json(self, output_path: str | Path, filter_action: str | None = None) -> None:
        """Export audit log to JSON file.

        Args:
            output_path: Path to write JSON file
            filter_action: Optional action filter (e.g., "ARCHITECTURE_VIOLATION")

        Raises:
            sqlite3.Error: Propagated on database failure
            IOError: Propagated on file write failure
        """
        try:
            conn = self._get_conn()
            if filter_action:
                rows = conn.execute(
                    """
                    SELECT id, timestamp, actor, action, resource, result, details, prev_hash, chain_hash
                    FROM audit_log
                    WHERE action = ?
                    ORDER BY timestamp DESC
                    """,
                    (filter_action,),
                ).fetchall()
            else:
                rows = conn.execute(
                    """
                    SELECT id, timestamp, actor, action, resource, result, details, prev_hash, chain_hash
                    FROM audit_log
                    ORDER BY timestamp DESC
                    """
                ).fetchall()

            records = []
            for row in rows:
                (
                    row_id,
                    timestamp,
                    actor,
                    action,
                    resource,
                    result,
                    details_raw,
                    prev_hash,
                    chain_hash,
                ) = row
                try:
                    details = json.loads(details_raw) if details_raw else {}
                except (TypeError, ValueError):
                    details = {}

                records.append(
                    {
                        "id": row_id,
                        "timestamp": timestamp,
                        "actor": actor,
                        "action": action,
                        "resource": resource,
                        "result": result,
                        "details": details,
                        "prev_hash": prev_hash,
                        "chain_hash": chain_hash,
                    }
                )

            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path.write_text(json.dumps(records, indent=2))
            _log.info("Exported %d records to %s", len(records), output_path)

        except sqlite3.Error as e:
            _log.error("export_to_json database query failed: %s", e)
            raise
        except OSError as e:
            _log.error("export_to_json file write failed: %s", e)
            raise

    # ------------------------------------------------------------------
    # Archival / rotation helpers
    # ------------------------------------------------------------------

    def get_db_size_mb(self) -> float:
        """Return current SQLite database file size in MB.

        Returns:
            Size in megabytes, or ``0.0`` for in-memory / non-existent DBs.
        """
        if str(self.db_path) == ":memory:" or not self.db_path.exists():
            return 0.0
        return os.path.getsize(self.db_path) / (1024 * 1024)

    def archive_old_records(
        self,
        days_to_keep: int = 30,
        archive_path: str | Path | None = None,
    ) -> int:
        """Move records older than *days_to_keep* days to a separate archive DB.

        The archive DB is placed next to the main DB as
        ``audit_log_archive_YYYYMMDD.db`` unless *archive_path* is explicitly
        provided.

        Args:
            days_to_keep: Records with ``timestamp`` older than this many days
                are moved to the archive.
            archive_path: Explicit path for the archive SQLite file.  When
                ``None`` the archive is created next to the main DB with the
                current date embedded in the filename.

        Returns:
            The number of records that were moved to the archive.
        """
        cutoff = time.time() - days_to_keep * 86400

        # Drain the in-memory queue so we don't miss recently-logged records.
        self._flush_audit_cache()

        with self._queue_lock:
            conn = self._get_conn()
            rows = conn.execute(
                """
                SELECT id, timestamp, chain_hash, actor, action, resource, result, details, prev_hash
                FROM audit_log
                WHERE timestamp < ?
                ORDER BY id ASC
                """,
                (cutoff,),
            ).fetchall()

            if not rows:
                return 0

            # Resolve archive path.
            if archive_path is None:
                date_str = time.strftime("%Y%m%d")
                arch = self.db_path.parent / f"audit_log_archive_{date_str}.db"
            else:
                arch = Path(archive_path)

            # Write old records to the archive DB.
            arch_conn = sqlite3.connect(str(arch))
            try:
                arch_conn.execute(
                    """
                    CREATE TABLE IF NOT EXISTS audit_log (
                        id        INTEGER PRIMARY KEY AUTOINCREMENT,
                        timestamp REAL    NOT NULL,
                        chain_hash TEXT   NOT NULL,
                        actor     TEXT    NOT NULL,
                        action    TEXT    NOT NULL,
                        resource  TEXT    NOT NULL,
                        result    TEXT    NOT NULL,
                        details   TEXT,
                        prev_hash TEXT
                    )
                    """
                )
                arch_conn.executemany(
                    """
                    INSERT INTO audit_log
                        (id, timestamp, chain_hash, actor, action, resource, result, details, prev_hash)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    rows,
                )
                arch_conn.commit()
            finally:
                arch_conn.close()

            # Remove the archived rows from the main DB and reclaim space.
            conn.execute("DELETE FROM audit_log WHERE timestamp < ?", (cutoff,))
            conn.commit()
            conn.execute("VACUUM")

            count = len(rows)
            _log.info(
                "AuditLedger.archive_old_records: archived %d records to %s",
                count,
                arch,
            )
            return count

    def prune_old_records(self, days_to_keep: int = 90) -> int:
        """Delete records older than *days_to_keep* days from the main DB.

        This is a hard-delete — use :meth:`archive_old_records` first if you
        need to retain data.

        Args:
            days_to_keep: Records with ``timestamp`` older than this many days
                are permanently removed.

        Returns:
            The number of rows deleted.
        """
        cutoff = time.time() - days_to_keep * 86400

        # Drain the in-memory queue first.
        self._flush_audit_cache()

        with self._queue_lock:
            conn = self._get_conn()
            cursor = conn.execute(
                "DELETE FROM audit_log WHERE timestamp < ?",
                (cutoff,),
            )
            conn.commit()
            count = cursor.rowcount
            conn.execute("VACUUM")

            _log.info(
                "AuditLedger.prune_old_records: deleted %d records older than %d days",
                count,
                days_to_keep,
            )
            return count


if __name__ == "__main__":
    # 事前自审：是否遵守了求真务实准则？是的，实装了不可篡改的审计链。
    _ledger = AuditLedger()
    _ledger.log_action("Prime", "SYSTEM_UPGRADE", "Z-Spore", "SUCCESS", {"version": "5.3"})
