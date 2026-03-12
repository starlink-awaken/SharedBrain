"""
---
Type: Module
Status: ACTIVE
Layer: L3
---
"""
from __future__ import annotations

import json
import logging
import sqlite3
import uuid
from datetime import UTC, datetime
from typing import Any

from nucleus.Z_Microkernel.utilities.sqlite_utils import managed_connection

from .role_memory_model import MemoryItem, MemoryType, RoleMemoryContext

try:
    from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
except ImportError:
    try:
        from nucleus.Z_Microkernel.gateways.base_membrane import (
            BaseMembrane,  # type: ignore[no-redef]
        )
    except ImportError:
        class BaseMembrane:  # type: ignore[no-redef]
            """Fallback stub when nucleus is not importable."""
            def __init__(self, metadata_path: str = "unknown", **kwargs) -> None:
                pass
            def validate_internal_state(self) -> bool:
                return True


"""
---
Type: Organ
Status: ACTIVE
Version: 0.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: "[!!] AUTO_ADDED_METADATA"
Summary: 'Auto-added metadata for organs/D-Memory/organs/role_memory_manager.py'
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

_log = logging.getLogger(__name__)
logger = logging.getLogger(__name__)

# Configure logging
logger = logging.getLogger(__name__)


class RoleMemoryManager(BaseMembrane):
    """
    Manages loading, saving, and syncing role memories.
    """

    def __init__(self, db_path: str):
        super().__init__(metadata_path="organs/D-Memory/organs/role_memory_manager.py")
        self.db_path = db_path
        self._init_db()

    def validate_internal_state(self) -> bool:
        """BaseMembrane compliance: verify DB is accessible."""
        try:
            with managed_connection(sqlite3.connect(self.db_path)) as conn:
                conn.execute("SELECT 1")
            return True
        except Exception:  # noqa: BLE001
            return False

    def _init_db(self):
        """Ensure memory tables exist"""
        with managed_connection(sqlite3.connect(self.db_path)) as conn:
            try:
                # Enable foreign keys and WAL mode
                conn.execute("PRAGMA foreign_keys = ON;")
                conn.execute("PRAGMA journal_mode = WAL;")

                conn.execute(
                    """
                    CREATE TABLE IF NOT EXISTS role_memories (
                        memory_id TEXT PRIMARY KEY,
                        role_id TEXT NOT NULL,
                        type TEXT NOT NULL,
                        content TEXT NOT NULL,
                        created_at REAL NOT NULL,
                        updated_at REAL NOT NULL,
                        metadata TEXT,
                        FOREIGN KEY (role_id) REFERENCES role_profiles(role_id)
                    )
                """
                )
                conn.execute("CREATE INDEX IF NOT EXISTS idx_mem_role ON role_memories(role_id)")
                conn.execute("CREATE INDEX IF NOT EXISTS idx_mem_type ON role_memories(type)")
                conn.execute(
                    "CREATE INDEX IF NOT EXISTS idx_mem_updated ON role_memories(updated_at)"
                )
                conn.commit()
            except sqlite3.Error as e:
                logger.error(f"Failed to init memory db: {e}")

    def load_context(self, role_id: str, limit: int = 10) -> RoleMemoryContext:
        """
        Load active memory context for a role.
        """
        context = RoleMemoryContext(role_id=role_id)

        with managed_connection(sqlite3.connect(self.db_path)) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()

            # Load working memory (recent)
            cursor.execute(
                """
                SELECT * FROM role_memories
                WHERE role_id = ? AND type = ?
                ORDER BY updated_at DESC LIMIT ?
            """,
                (role_id, MemoryType.WORKING.value, limit),
            )
            context.working_memory = [self._row_to_memory(row) for row in cursor.fetchall()]

            # Load episodic (recent)
            cursor.execute(
                """
                SELECT * FROM role_memories
                WHERE role_id = ? AND type = ?
                ORDER BY created_at DESC LIMIT ?
            """,
                (role_id, MemoryType.EPISODIC.value, limit),
            )
            context.recent_episodic = [self._row_to_memory(row) for row in cursor.fetchall()]

            # Semantic and Procedural might need more complex retrieval (e.g. vector search in future)
            # For now, load recently accessed/updated
            cursor.execute(
                """
                SELECT * FROM role_memories
                WHERE role_id = ? AND type = ?
                ORDER BY updated_at DESC LIMIT ?
            """,
                (role_id, MemoryType.SEMANTIC.value, limit),
            )
            context.relevant_semantic = [self._row_to_memory(row) for row in cursor.fetchall()]

            cursor.execute(
                """
                SELECT * FROM role_memories
                WHERE role_id = ? AND type = ?
                ORDER BY updated_at DESC LIMIT ?
            """,
                (role_id, MemoryType.PROCEDURAL.value, limit),
            )
            context.active_procedural = [self._row_to_memory(row) for row in cursor.fetchall()]

        return context

    def save_memory(self, memory: MemoryItem) -> str:
        """
        Save a single memory item.
        """
        with managed_connection(sqlite3.connect(self.db_path)) as conn:
            cursor = conn.cursor()

            # Upsert
            cursor.execute(
                """
                INSERT OR REPLACE INTO role_memories (
                    memory_id, role_id, type, content, created_at, updated_at, metadata
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
                (
                    memory.memory_id,
                    memory.role_id,
                    memory.type.value,
                    json.dumps(memory.content),
                    memory.created_at.timestamp(),
                    memory.updated_at.timestamp(),
                    json.dumps(memory.metadata),
                ),
            )
            conn.commit()
            return memory.memory_id

    def add_working_memory(self, role_id: str, content: Any, metadata: dict = None) -> str:
        """Helper to add working memory"""
        memory_id = str(uuid.uuid4())
        item = MemoryItem(
            memory_id=memory_id,
            role_id=role_id,
            type=MemoryType.WORKING,
            content=content,
            created_at=datetime.now(UTC),
            updated_at=datetime.now(UTC),
            metadata=metadata or {},
        )
        return self.save_memory(item)

    def add_episodic_memory(self, role_id: str, content: Any, metadata: dict = None) -> str:
        """Helper to add episodic memory"""
        memory_id = str(uuid.uuid4())
        item = MemoryItem(
            memory_id=memory_id,
            role_id=role_id,
            type=MemoryType.EPISODIC,
            content=content,
            created_at=datetime.now(UTC),
            updated_at=datetime.now(UTC),
            metadata=metadata or {},
        )
        return self.save_memory(item)

    def clear_working_memory(self, role_id: str):
        """Clear working memory for a role (e.g. on session end if transient)"""
        # Strategy: archive it to episodic or just delete?
        # For now, let's keep it but maybe mark as archived in metadata?
        # Or just delete if strictly transient. Let's delete for now as per "Transient" definition.
        with managed_connection(sqlite3.connect(self.db_path)) as conn:
            conn.execute(
                "DELETE FROM role_memories WHERE role_id = ? AND type = ?",
                (role_id, MemoryType.WORKING.value),
            )
            conn.commit()

    def _row_to_memory(self, row) -> MemoryItem:
        data = dict(row)
        return MemoryItem(
            memory_id=data["memory_id"],
            role_id=data["role_id"],
            type=MemoryType(data["type"]),
            content=json.loads(data["content"]),
            created_at=datetime.fromtimestamp(data["created_at"], tz=UTC),
            updated_at=datetime.fromtimestamp(data["updated_at"], tz=UTC),
            metadata=json.loads(data["metadata"]) if data["metadata"] else {},
        )
