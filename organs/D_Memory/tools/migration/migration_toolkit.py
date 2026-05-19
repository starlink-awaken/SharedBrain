from __future__ import annotations

import json
import logging
import sqlite3
from datetime import datetime

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):

    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, *args: object, **kwargs: object) -> None:
            pass


_log = logging.getLogger(__name__)


"""
---
Type: Organ
Status: ACTIVE
Version: 0.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: "[!!] AUTO_ADDED_METADATA"
Summary: 'Auto-added metadata for organs/D-Memory/tools/migration/migration_toolkit.py'
Tags:
- auto-metadata
Authority: organs/D-Memory/AGENTS.md
---
"""

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Memory_Organ ≡ Memory_System
# 内涵 ≝ {Store, Retrieve, Index, Compact}
# 外延 ≝ {m | m ∈ D-Memory ∧ persists(m, Knowledge)}
# 功能 ⊢ {StoreMemories, RetrieveMemories, MaintainIndex}
# =============================================================================

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


class DataExporter(BaseMembrane):
    """
    Exports data from old systems or raw tables to JSON for migration.
    This is a template/skeleton as we don't have a populated "old" system yet.
    """

    def __init__(self, source_db_path: str) -> None:
        super().__init__()
        self.source_db_path = source_db_path

    def export_table(self, table_name: str, output_file: str) -> None:
        """Generic table export"""
        logger.info(f"Exporting table {table_name} to {output_file}")
        try:
            with sqlite3.connect(self.source_db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                cursor.execute(f"SELECT * FROM {table_name}")
                rows = cursor.fetchall()

                data = [dict(row) for row in rows]

                with open(output_file, "w") as f:
                    json.dump(data, f, indent=2, default=str)

            logger.info(f"Exported {len(data)} rows")
        except (OSError, ValueError, TypeError) as e:
            logger.error(f"Export failed: {e}")


class DataImporter(BaseMembrane):
    """
    Imports data into the new Role System.
    """

    def __init__(self, target_db_path: str) -> None:
        super().__init__()
        self.target_db_path = target_db_path

    def import_roles(self, json_file: str) -> None:
        """Import roles from JSON"""
        logger.info(f"Importing roles from {json_file}")
        try:
            with open(json_file) as f:
                roles = json.load(f)

            with sqlite3.connect(self.target_db_path) as conn:
                cursor = conn.cursor()
                count = 0
                for role in roles:
                    # Adapt to new schema if needed
                    cursor.execute(
                        """
                        INSERT OR REPLACE INTO role_profiles (
                            role_id, name, type, version, personality,
                            permissions, state, metadata, created_at, updated_at
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                        (
                            role.get("role_id"),
                            role.get("name"),
                            role.get("type"),
                            role.get("version", 1),
                            json.dumps(role.get("personality", {})),
                            json.dumps(role.get("permissions", {})),
                            json.dumps(role.get("state", {})),
                            json.dumps(role.get("metadata", {})),
                            role.get("created_at", datetime.now().timestamp()),
                            role.get("updated_at", datetime.now().timestamp()),
                        ),
                    )
                    count += 1
                conn.commit()
            logger.info(f"Imported {count} roles")
        except (sqlite3.Error, OSError, ValueError) as e:
            logger.error(f"Import failed: {e}")


class MigrationValidator(BaseMembrane):
    """
    Validates data consistency after migration.
    """

    def __init__(self, source_db: str, target_db: str) -> None:
        super().__init__()
        self.source_db = source_db
        self.target_db = target_db

    def validate_counts(self, table_map: dict[str, str]) -> None:
        """Check row counts match"""
        logger.info("Validating row counts...")
        try:
            with (
                sqlite3.connect(self.source_db) as src_conn,
                sqlite3.connect(self.target_db) as tgt_conn,
            ):
                for src_table, tgt_table in table_map.items():
                    src_count = src_conn.execute(f"SELECT COUNT(*) FROM {src_table}").fetchone()[0]
                    tgt_count = tgt_conn.execute(f"SELECT COUNT(*) FROM {tgt_table}").fetchone()[0]

                    if src_count == tgt_count:
                        logger.info(f"MATCH: {src_table}({src_count}) -> {tgt_table}({tgt_count})")
                    else:
                        logger.warning(
                            f"MISMATCH: {src_table}({src_count}) -> {tgt_table}({tgt_count})"
                        )
        except (sqlite3.Error, OSError, ValueError) as e:
            logger.error(f"Validation failed: {e}")
