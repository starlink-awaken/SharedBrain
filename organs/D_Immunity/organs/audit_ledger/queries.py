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
# Queries ≡ Module
# 内涵 ≝ {Queries}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Queries)}
# 功能 ⊢ {Init_Queries, Execute_Queries, Validate_Queries}
# =============================================================================

# ---
# domain: D-Immunity
# layer: organ
# status: active
# ---

import json
import logging
import sqlite3
from pathlib import Path

_log = logging.getLogger(__name__)


class AuditQueryMixin:
    """Mixin providing query, filter and export capabilities for the audit ledger.

    Expects the host class to expose ``_get_conn() -> sqlite3.Connection``.
    """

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
