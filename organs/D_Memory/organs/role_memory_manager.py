from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Layer: L3
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""


import json
import logging
import uuid
from collections.abc import Mapping
from datetime import UTC, datetime
from typing import TypeAlias

from nucleus.Z_Spore.interfaces.memory_mount import MemoryMount
from organs.D_Memory.organs.storage_dal import SQLiteError, SQLiteRelationalProvider

from .role_memory_model import MemoryItem, MemoryType, RoleMemoryContext

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError as exc:
    raise RuntimeError(
        "RoleMemoryManager requires BaseMembrane; refusing to degrade silently "
        "to an in-module stub."
    ) from exc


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

JSONScalar: TypeAlias = str | int | float | bool | None
JSONValue: TypeAlias = JSONScalar | list["JSONValue"] | dict[str, "JSONValue"]
MemoryMetadata: TypeAlias = Mapping[str, JSONValue]


class RoleMemoryManager(BaseMembrane):
    """
    Manages loading, saving, and syncing role memories.
    """

    def __init__(self, db_path: str) -> None:
        super().__init__(metadata_path="organs/D-Memory/organs/role_memory_manager.py")
        self.db_path = db_path
        self._provider = SQLiteRelationalProvider(db_path)
        self._init_db()

    def validate_internal_state(self) -> bool:
        """BaseMembrane compliance: verify DB is accessible."""
        try:
            self._provider.execute("SELECT 1")
            return True
        except (SQLiteError, OSError):
            return False

    def _init_db(self) -> None:
        """Ensure memory tables exist"""
        try:
            # Enable WAL mode
            self._provider.execute("PRAGMA journal_mode = WAL;")

            self._provider.execute(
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
            self._provider.execute(
                "CREATE INDEX IF NOT EXISTS idx_mem_role ON role_memories(role_id)"
            )
            self._provider.execute("CREATE INDEX IF NOT EXISTS idx_mem_type ON role_memories(type)")
            self._provider.execute(
                "CREATE INDEX IF NOT EXISTS idx_mem_updated ON role_memories(updated_at)"
            )
        except SQLiteError as e:
            logger.error(f"Failed to init memory db: {e}")

    def load_context(self, role_id: str, limit: int = 10) -> RoleMemoryContext:
        """
        Load active memory context for a role.
        """
        context = RoleMemoryContext(role_id=role_id)

        # Load working memory (recent)
        rows = self._provider.fetch_all(
            """
            SELECT * FROM role_memories
            WHERE role_id = ? AND type = ?
            ORDER BY updated_at DESC LIMIT ?
        """,
            (role_id, MemoryType.WORKING.value, limit),
        )
        context.working_memory = [self._row_to_memory(row) for row in rows]

        # Load episodic (recent)
        rows = self._provider.fetch_all(
            """
            SELECT * FROM role_memories
            WHERE role_id = ? AND type = ?
            ORDER BY created_at DESC LIMIT ?
        """,
            (role_id, MemoryType.EPISODIC.value, limit),
        )
        context.recent_episodic = [self._row_to_memory(row) for row in rows]

        # Semantic and Procedural might need more complex retrieval (e.g. vector search in future)
        # For now, load recently accessed/updated
        rows = self._provider.fetch_all(
            """
            SELECT * FROM role_memories
            WHERE role_id = ? AND type = ?
            ORDER BY updated_at DESC LIMIT ?
        """,
            (role_id, MemoryType.SEMANTIC.value, limit),
        )
        context.relevant_semantic = [self._row_to_memory(row) for row in rows]

        rows = self._provider.fetch_all(
            """
            SELECT * FROM role_memories
            WHERE role_id = ? AND type = ?
            ORDER BY updated_at DESC LIMIT ?
        """,
            (role_id, MemoryType.PROCEDURAL.value, limit),
        )
        context.active_procedural = [self._row_to_memory(row) for row in rows]

        return context

    def save_memory(self, memory: MemoryItem) -> str:
        """
        Save a single memory item.
        """
        # Upsert
        self._provider.execute(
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
        return memory.memory_id

    def add_working_memory(
        self,
        role_id: str,
        content: JSONValue,
        metadata: MemoryMetadata | None = None,
    ) -> str:
        """Helper to add working memory"""
        memory_id = str(uuid.uuid4())
        item = MemoryItem(
            memory_id=memory_id,
            role_id=role_id,
            type=MemoryType.WORKING,
            content=content,
            created_at=datetime.now(UTC),
            updated_at=datetime.now(UTC),
            metadata=dict(metadata or {}),
        )
        return self.save_memory(item)

    def add_episodic_memory(
        self,
        role_id: str,
        content: JSONValue,
        metadata: MemoryMetadata | None = None,
    ) -> str:
        """Helper to add episodic memory"""
        memory_id = str(uuid.uuid4())
        item = MemoryItem(
            memory_id=memory_id,
            role_id=role_id,
            type=MemoryType.EPISODIC,
            content=content,
            created_at=datetime.now(UTC),
            updated_at=datetime.now(UTC),
            metadata=dict(metadata or {}),
        )
        return self.save_memory(item)

    def clear_working_memory(self, role_id: str) -> None:
        """Clear working memory for a role (e.g. on session end if transient)"""
        # Strategy: archive it to episodic or just delete?
        # For now, let's keep it but maybe mark as archived in metadata?
        # Or just delete if strictly transient. Let's delete for now as per "Transient" definition.
        self._provider.execute(
            "DELETE FROM role_memories WHERE role_id = ? AND type = ?",
            (role_id, MemoryType.WORKING.value),
        )

    def describe_node_mounts(
        self,
        node_id: str,
        role_id: str = "",
        owner_id: str = "",
        parent_node_id: str = "",
        hive_id: str = "",
        include_federated: bool = False,
    ) -> list[MemoryMount]:
        """Describe the memory views exposed for a node-scoped runtime."""
        effective_role_id = role_id or node_id
        effective_owner_id = owner_id or effective_role_id
        mounts = [
            MemoryMount(
                mount_type="runtime",
                mount_id=f"node-runtime:{node_id}",
                source=f"sqlite://node_memories/{node_id}/working",
                writable=True,
                role_id=effective_role_id,
                scope=node_id,
                owner_id=effective_owner_id,
                governance_scope=node_id,
            ),
            MemoryMount(
                mount_type="domain",
                mount_id=f"node-domain:{node_id}",
                source=f"sqlite://node_memories/{node_id}/semantic",
                role_id=effective_role_id,
                scope=node_id,
                owner_id=effective_owner_id,
                governance_scope=node_id,
            ),
        ]

        if hive_id:
            mounts.append(
                MemoryMount(
                    mount_type="hive",
                    mount_id=f"node-hive:{node_id}",
                    source=f"sqlite://node_memories/{node_id}/hive/{hive_id}",
                    role_id=effective_role_id,
                    scope=hive_id,
                    owner_id=effective_owner_id,
                    governance_scope=hive_id,
                )
            )

        if parent_node_id:
            mounts.append(
                MemoryMount(
                    mount_type="inherited",
                    mount_id=f"node-inherited:{node_id}",
                    source=f"sqlite://node_memories/{node_id}/inherited/{parent_node_id}",
                    role_id=effective_role_id,
                    scope=parent_node_id,
                    owner_id=effective_owner_id,
                    governance_scope=parent_node_id,
                )
            )

        if include_federated:
            mounts.append(
                MemoryMount(
                    mount_type="federated",
                    mount_id=f"node-federated:{node_id}",
                    source=f"bos://D-Memory/federated/{node_id}",
                    role_id=effective_role_id,
                    scope=node_id,
                    owner_id=effective_owner_id,
                    governance_scope=hive_id or node_id,
                )
            )

        return mounts

    def describe_role_mounts(self, role_id: str) -> list[MemoryMount]:
        """Describe the memory views exposed for a role-scoped runtime."""
        return [
            MemoryMount(
                mount_type="runtime",
                mount_id=f"role-runtime:{role_id}",
                source=f"sqlite://role_memories/{role_id}/working",
                writable=True,
                role_id=role_id,
                scope=role_id,
                owner_id=role_id,
                governance_scope=role_id,
            ),
            MemoryMount(
                mount_type="domain",
                mount_id=f"role-domain:{role_id}",
                source=f"sqlite://role_memories/{role_id}/semantic",
                role_id=role_id,
                scope=role_id,
                owner_id=role_id,
                governance_scope=role_id,
            ),
        ]

    def summarize_node_mounts(
        self,
        node_id: str,
        role_id: str = "",
        owner_id: str = "",
        parent_node_id: str = "",
        hive_id: str = "",
        include_federated: bool = False,
    ) -> dict[str, object]:
        """Return a node-scoped sovereign summary for exposed memory mounts."""
        mounts = self.describe_node_mounts(
            node_id=node_id,
            role_id=role_id,
            owner_id=owner_id,
            parent_node_id=parent_node_id,
            hive_id=hive_id,
            include_federated=include_federated,
        )
        return {
            "owner_id": owner_id or role_id or node_id,
            "primary_scope": node_id,
            "mount_types": sorted({mount.mount_type for mount in mounts}),
            "governance_scopes": sorted(
                {mount.governance_scope for mount in mounts if mount.governance_scope}
            ),
            "writable_mount_ids": [mount.mount_id for mount in mounts if mount.writable],
        }

    def summarize_role_mounts(self, role_id: str) -> dict[str, object]:
        """Return a role-scoped sovereign summary for exposed memory mounts."""
        mounts = self.describe_role_mounts(role_id)
        return {
            "owner_id": role_id,
            "primary_scope": role_id,
            "mount_types": sorted({mount.mount_type for mount in mounts}),
            "governance_scopes": sorted(
                {mount.governance_scope for mount in mounts if mount.governance_scope}
            ),
            "writable_mount_ids": [mount.mount_id for mount in mounts if mount.writable],
        }

    def describe_node_runtime(
        self,
        node_id: str,
        role_id: str = "",
        owner_id: str = "",
        parent_node_id: str = "",
        hive_id: str = "",
        include_federated: bool = False,
    ) -> dict[str, object]:
        """Return a lightweight sovereign read model for a node runtime."""
        context = self.load_context(node_id)
        return {
            "node_id": node_id,
            "role_id": role_id or node_id,
            "owner_id": owner_id or role_id or node_id,
            "parent_node_id": parent_node_id,
            "hive_id": hive_id,
            "mount_summary": self.summarize_node_mounts(
                node_id=node_id,
                role_id=role_id,
                owner_id=owner_id,
                parent_node_id=parent_node_id,
                hive_id=hive_id,
                include_federated=include_federated,
            ),
            "memory_counts": {
                "working": len(context.working_memory),
                "episodic": len(context.recent_episodic),
                "semantic": len(context.relevant_semantic),
                "procedural": len(context.active_procedural),
            },
        }

    def describe_role_runtime(self, role_id: str) -> dict[str, object]:
        """Return a lightweight sovereign read model for a role runtime."""
        context = self.load_context(role_id)
        return {
            "role_id": role_id,
            "mount_summary": self.summarize_role_mounts(role_id),
            "memory_counts": {
                "working": len(context.working_memory),
                "episodic": len(context.recent_episodic),
                "semantic": len(context.relevant_semantic),
                "procedural": len(context.active_procedural),
            },
        }

    def _row_to_memory(self, row: Mapping[str, object]) -> MemoryItem:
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
