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
# History ≡ Module
# 内涵 ≝ {History}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, History)}
# 功能 ⊢ {Init_History, Execute_History, Validate_History}
# =============================================================================

# ---
# domain: D-Memory
# layer: organ
# status: active
# ---

import json
import os
import time
from pathlib import Path

from organs.D_Memory.organs.storage_dal import SQLiteRelationalProvider


class HistoryMixin:
    """History persistence and coverage tracking helpers."""

    test_history_db: str

    def _init_history_db(self) -> None:
        """Initialize test history database schema."""
        db_path = Path(self.test_history_db)
        db_path.parent.mkdir(parents=True, exist_ok=True)

        self._history_db = SQLiteRelationalProvider(str(db_path))
        self._history_db.execute("PRAGMA journal_mode=WAL")
        self._history_db.execute("PRAGMA foreign_keys=ON")

        self._history_db.execute(
            """
            CREATE TABLE IF NOT EXISTS test_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                test_file TEXT NOT NULL,
                test_function TEXT,
                passed INTEGER NOT NULL,
                duration REAL NOT NULL,
                timestamp REAL NOT NULL,
                changed_files TEXT NOT NULL,
                failure_reason TEXT
            )
        """
        )
        self._history_db.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_test_history_file
            ON test_history(test_file)
        """
        )
        self._history_db.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_test_history_timestamp
            ON test_history(timestamp)
        """
        )
        self._history_db.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_test_history_passed
            ON test_history(passed)
        """
        )
        self._history_db.execute(
            """
            CREATE TABLE IF NOT EXISTS entity_coverage (
                entity_id TEXT NOT NULL,
                test_file TEXT NOT NULL,
                test_function TEXT,
                coverage_type TEXT NOT NULL,
                PRIMARY KEY (entity_id, test_file, test_function)
            )
        """
        )
        self._history_db.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_coverage_entity
            ON entity_coverage(entity_id)
        """
        )

    def _get_history_connection(self) -> object:
        """Get database connection for history."""
        return self._history_db.open_connection(check_same_thread=False)

    def update_test_history(self, test_results: dict[str, dict]) -> bool:
        """Update test execution history for future selections."""
        with self._get_history_connection() as conn:
            for test_file, result in test_results.items():
                conn.execute(
                    """
                    INSERT INTO test_history
                    (test_file, test_function, passed, duration, timestamp, changed_files, failure_reason)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        test_file,
                        result.get("test_function"),
                        1 if result.get("passed", False) else 0,
                        result.get("duration", 0.0),
                        result.get("timestamp", time.time()),
                        json.dumps(result.get("changed_files", [])),
                        result.get("failure_reason"),
                    ),
                )

            conn.commit()

        self._deduct_metabolic_tax(amount=0.1 + len(test_results) * 0.01)
        return True

    def get_test_coverage_for_entity(self, entity_id: str) -> list[str]:
        """Get tests that cover a specific entity."""
        test_files: set[str] = set()

        with self._get_history_connection() as conn:
            cursor = conn.execute(
                "SELECT test_file FROM entity_coverage WHERE entity_id = ?",
                (entity_id,),
            )
            for row in cursor.fetchall():
                test_files.add(row["test_file"])

        entity = self.store.get_entity(entity_id)
        if entity:
            entity_name = entity.name.lower()
            root_path = Path(os.environ.get("BOS_ROOT", "."))
            tests_dir = root_path / "tests"

            if tests_dir.exists():
                for pattern in self._test_patterns:
                    for test_file in tests_dir.rglob(pattern):
                        test_name = test_file.stem.lower()
                        if entity_name in test_name or test_name.replace("test_", "") in entity_name:
                            test_files.add(str(test_file.relative_to(root_path)))

        return sorted(test_files)

    def register_test_coverage(
        self,
        test_file: str,
        test_function: str | None,
        entity_ids: list[str],
        coverage_type: str = "direct",
    ) -> bool:
        """Register that a test covers certain entities."""
        with self._get_history_connection() as conn:
            for entity_id in entity_ids:
                conn.execute(
                    """
                    INSERT OR REPLACE INTO entity_coverage
                    (entity_id, test_file, test_function, coverage_type)
                    VALUES (?, ?, ?, ?)
                    """,
                    (entity_id, test_file, test_function, coverage_type),
                )

            conn.commit()

        return True

    def analyze_test_failure_patterns(self, test_file: str) -> dict:
        """Analyze failure patterns for a specific test."""
        with self._get_history_connection() as conn:
            cursor = conn.execute(
                """
                SELECT passed, duration, timestamp, changed_files
                FROM test_history
                WHERE test_file = ?
                ORDER BY timestamp DESC
                LIMIT 100
                """,
                (test_file,),
            )
            runs = cursor.fetchall()

        if not runs:
            return {"error": "No history found"}

        total_runs = len(runs)
        failures = sum(1 for run in runs if not run["passed"])
        failure_files: dict[str, int] = {}

        for run in runs:
            if not run["passed"]:
                for changed_file in json.loads(run["changed_files"]):
                    failure_files[changed_file] = failure_files.get(changed_file, 0) + 1

        common_failure_files = sorted(failure_files.items(), key=lambda item: item[1], reverse=True)[
            :10
        ]

        return {
            "total_runs": total_runs,
            "failures": failures,
            "failure_rate": failures / max(total_runs, 1),
            "avg_duration": sum(run["duration"] for run in runs) / max(total_runs, 1),
            "common_failure_files": common_failure_files,
            "is_flaky": failures > 0 and failures < total_runs * 0.5,
        }
