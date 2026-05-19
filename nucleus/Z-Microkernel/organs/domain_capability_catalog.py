from __future__ import annotations

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L2
Domain: Z-Microkernel
Summary: 'Domain Capability Catalog - Unified discovery and registration for all domain extensions'
Tags: [extension, catalog, discovery, registry]
Authority: nucleus/Z-Microkernel/AGENTS.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Microkernel_Component ≡ Domain_Capability_Catalog
# 内涵 ≝ {Register, Discover, Query, Aggregate}
# 外延 ≝ {c | c ∈ Z-Microkernel ∧ catalogs(c, Domain_Extensions)}
# 功能 ⊢ {Unified_Discovery, Cross_Domain_Query, Capability_Matching}
# =============================================================================
import json
import logging
import sqlite3
import threading
import time
from dataclasses import dataclass, field
from typing import Any

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
from nucleus.Z_Microkernel.utilities.sqlite_utils import managed_connection
from nucleus.Z_Spore.interfaces.node_registration_view import NodeRegistrationView

_log = logging.getLogger(__name__)


@dataclass
class ExtensionRecord:
    """Standardized extension record across all domains."""

    extension_id: str
    domain: str  # e.g., "D-Execution", "D-Gateway"
    extension_type: str  # e.g., "plugin", "worker", "mcp_tool", "role"
    capabilities: list[str]
    endpoint: str  # BOS-URI endpoint
    metadata: dict[str, Any] = field(default_factory=dict)
    registered_at: float = field(default_factory=time.time)
    last_heartbeat: float = field(default_factory=time.time)
    status: str = "active"  # active, inactive, deprecated

    @property
    def governance_metadata(self) -> dict[str, Any]:
        """Return the normalized governance subset used by collective runtime."""
        keys = (
            "owner_id",
            "parent_node_id",
            "hive_id",
            "run_mode",
            "risk_tier",
            "governance_scope",
            "sovereignty_level",
            "tool_permissions",
            "memory_mounts",
            "control_plane",
            "controller_session_id",
            "controller_node_id",
            "template_id",
            "template_version",
            "source_type",
            "status",
        )
        return {key: self.metadata[key] for key in keys if key in self.metadata}

    def to_node_registration_view(self) -> NodeRegistrationView:
        """Project the catalog record into the normalized node-registration surface."""
        metadata = self.governance_metadata
        return NodeRegistrationView(
            node_id=self.extension_id,
            role_id=str(self.metadata.get("role_id", self.extension_id)),
            owner_id=str(metadata.get("owner_id", "")),
            parent_node_id=str(metadata.get("parent_node_id", "")),
            hive_id=str(metadata.get("hive_id", "")),
            run_mode=str(metadata.get("run_mode", "collective")),
            risk_tier=str(metadata.get("risk_tier", "standard")),
            governance_scope=str(metadata.get("governance_scope", "")),
            sovereignty_level=str(metadata.get("sovereignty_level", "")),
            tool_permissions=list(metadata.get("tool_permissions", [])),
            memory_mounts=list(metadata.get("memory_mounts", [])),
            control_plane=str(metadata.get("control_plane", "")),
            controller_session_id=str(metadata.get("controller_session_id", "")),
            controller_node_id=str(metadata.get("controller_node_id", "")),
            template_id=str(metadata.get("template_id", "")),
            template_version=str(metadata.get("template_version", "")),
            source_type=str(metadata.get("source_type", "capability_catalog")),
            status=str(metadata.get("status", self.status)),
        )

    @property
    def node_registration_metadata(self) -> dict[str, Any]:
        """Return the normalized node-governance registration view."""
        registration = self.to_node_registration_view().to_dict()
        return {
            **registration,
            "domain": self.domain,
            "extension_type": self.extension_type,
            "endpoint": self.endpoint,
        }


class DomainCapabilityCatalog(BaseMembrane):
    """
    Unified catalog for cross-domain extension discovery.

    Architecture Compliance:
    - Located in Z-Microkernel (L2) ✅
    - Aggregates registrations from all D-Domains via BOS-URI ✅
    - Provides read-only query interface to other domains ✅
    - Write interface restricted to Z-Microkernel ✅

    Usage:
        catalog = DomainCapabilityCatalog()

        # Register from D-Execution
        catalog.register_extension(
            extension_id="my-plugin",
            domain="D-Execution",
            extension_type="plugin",
            capabilities=["file_read", "text_process"],
            endpoint="bos://execution/plugin/my-plugin"
        )

        # Query from any domain
        results = catalog.discover(capabilities=["file_read"])
    """

    def __init__(self, db_path: str | None = None):
        super().__init__(metadata_path="nucleus/Z_Microkernel/organs/domain_capability_catalog.py")

        from nucleus.Z_Microkernel.organs.paths import ProjectPaths

        self.db_path = db_path or str(
            ProjectPaths.get_core_db_path("capability_catalog.db")
        )
        self._lock = threading.RLock()
        self._initialized = False

        self._initialize_schema()

    def _initialize_schema(self) -> None:
        """Initialize the catalog database schema."""
        with self._lock, managed_connection(
            sqlite3.connect(self.db_path, timeout=30)
        ) as conn:
            conn.execute("PRAGMA journal_mode=WAL")
            conn.execute("PRAGMA synchronous=NORMAL")

            # Main extensions table
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS extensions (
                    extension_id TEXT PRIMARY KEY,
                    domain TEXT NOT NULL,
                    extension_type TEXT NOT NULL,
                    capabilities TEXT NOT NULL,  -- JSON array
                    endpoint TEXT NOT NULL,
                    metadata TEXT NOT NULL,  -- JSON object
                    registered_at REAL NOT NULL,
                    last_heartbeat REAL NOT NULL,
                    status TEXT NOT NULL DEFAULT 'active'
                )
                """
            )

            # Indexes for efficient queries
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_ext_domain ON extensions(domain)"
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_ext_type ON extensions(extension_type)"
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_ext_status ON extensions(status)"
            )

            # Capability search index (full-text search)
            conn.execute(
                """
                CREATE VIRTUAL TABLE IF NOT EXISTS ext_fts USING fts5(
                    extension_id,
                    capabilities,
                    content='extensions',
                    content_rowid='rowid'
                )
                """
            )

            conn.commit()
            self._initialized = True
            _log.info("DomainCapabilityCatalog initialized at %s", self.db_path)

    def register_extension(
        self,
        extension_id: str,
        domain: str,
        extension_type: str,
        capabilities: list[str],
        endpoint: str,
        metadata: dict[str, Any] | None = None,
    ) -> bool:
        """
        Register an extension from any domain.

        Args:
            extension_id: Unique identifier (globally unique)
            domain: Source domain (e.g., "D-Execution")
            extension_type: Type classification
            capabilities: List of capability strings
            endpoint: BOS-URI endpoint for accessing this extension
            metadata: Optional additional metadata

        Returns:
            True if registered successfully
        """
        metadata = metadata or {}

        with self._lock, managed_connection(
            sqlite3.connect(self.db_path, timeout=30)
        ) as conn:
            try:
                conn.execute(
                    """
                    INSERT OR REPLACE INTO extensions
                    (extension_id, domain, extension_type, capabilities, endpoint,
                     metadata, registered_at, last_heartbeat, status)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        extension_id,
                        domain,
                        extension_type,
                        json.dumps(capabilities),
                        endpoint,
                        json.dumps(metadata),
                        time.time(),
                        time.time(),
                        "active",
                    ),
                )

                # Update FTS index
                conn.execute(
                    """
                    INSERT OR REPLACE INTO ext_fts (extension_id, capabilities)
                    VALUES (?, ?)
                    """,
                    (extension_id, " ".join(capabilities)),
                )

                conn.commit()
                _log.debug(
                    "Registered extension %s from %s", extension_id, domain
                )
                return True
            except sqlite3.Error as e:
                _log.error("Failed to register extension %s: %s", extension_id, e)
                return False

    def register_manifest(
        self,
        manifest: Any,
        *,
        domain: str,
        extension_type: str,
        metadata: dict[str, Any] | None = None,
    ) -> bool:
        """Register an extension-like manifest through the normalized node view."""
        merged_metadata = dict(metadata or {})
        registration_view = getattr(manifest, "registration_metadata", {}) or {}
        if isinstance(registration_view, dict):
            merged_metadata.update(registration_view)
        return self.register_extension(
            extension_id=str(manifest.extension_id),
            domain=domain,
            extension_type=extension_type,
            capabilities=list(manifest.capabilities),
            endpoint=str(manifest.endpoint),
            metadata=merged_metadata,
        )

    def unregister_extension(self, extension_id: str) -> bool:
        """Unregister an extension."""
        with self._lock, managed_connection(
            sqlite3.connect(self.db_path, timeout=30)
        ) as conn:
            try:
                conn.execute(
                    "DELETE FROM extensions WHERE extension_id = ?",
                    (extension_id,),
                )
                conn.execute(
                    "DELETE FROM ext_fts WHERE extension_id = ?",
                    (extension_id,),
                )
                conn.commit()
                _log.debug("Unregistered extension %s", extension_id)
                return True
            except sqlite3.Error as e:
                _log.error("Failed to unregister extension %s: %s", extension_id, e)
                return False

    def update_heartbeat(self, extension_id: str) -> bool:
        """Update the heartbeat timestamp for an extension."""
        with self._lock, managed_connection(
            sqlite3.connect(self.db_path, timeout=30)
        ) as conn:
            cursor = conn.execute(
                "UPDATE extensions SET last_heartbeat = ? WHERE extension_id = ?",
                (time.time(), extension_id),
            )
            conn.commit()
            return cursor.rowcount > 0

    def discover(
        self,
        capabilities: list[str] | None = None,
        domain: str | None = None,
        extension_type: str | None = None,
        status: str = "active",
    ) -> list[ExtensionRecord]:
        """
        Discover extensions matching criteria.

        Args:
            capabilities: Required capabilities (all must match)
            domain: Filter by domain
            extension_type: Filter by type
            status: Filter by status

        Returns:
            List of matching ExtensionRecords
        """
        query = "SELECT * FROM extensions WHERE status = ?"
        params = [status]

        if domain:
            query += " AND domain = ?"
            params.append(domain)
        if extension_type:
            query += " AND extension_type = ?"
            params.append(extension_type)

        results = []

        with self._lock, managed_connection(
            sqlite3.connect(self.db_path, timeout=30)
        ) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute(query, params)
            rows = cursor.fetchall()

            for row in rows:
                ext_caps = json.loads(row["capabilities"])

                # Check capability match if specified
                if capabilities:
                    if not all(cap in ext_caps for cap in capabilities):
                        continue

                results.append(
                    ExtensionRecord(
                        extension_id=row["extension_id"],
                        domain=row["domain"],
                        extension_type=row["extension_type"],
                        capabilities=ext_caps,
                        endpoint=row["endpoint"],
                        metadata=json.loads(row["metadata"]),
                        registered_at=row["registered_at"],
                        last_heartbeat=row["last_heartbeat"],
                        status=row["status"],
                    )
                )

        return results

    def search_by_capability(self, query: str, limit: int = 10) -> list[ExtensionRecord]:
        """
        Full-text search for capabilities.

        Args:
            query: Search query string
            limit: Maximum results to return

        Returns:
            List of matching ExtensionRecords
        """
        with self._lock, managed_connection(
            sqlite3.connect(self.db_path, timeout=30)
        ) as conn:
            conn.row_factory = sqlite3.Row

            # Use FTS5 for full-text search
            cursor = conn.execute(
                """
                SELECT e.* FROM extensions e
                JOIN ext_fts fts ON e.extension_id = fts.extension_id
                WHERE ext_fts MATCH ? AND e.status = 'active'
                ORDER BY rank
                LIMIT ?
                """,
                (query, limit),
            )

            rows = cursor.fetchall()

            return [
                ExtensionRecord(
                    extension_id=row["extension_id"],
                    domain=row["domain"],
                    extension_type=row["extension_type"],
                    capabilities=json.loads(row["capabilities"]),
                    endpoint=row["endpoint"],
                    metadata=json.loads(row["metadata"]),
                    registered_at=row["registered_at"],
                    last_heartbeat=row["last_heartbeat"],
                    status=row["status"],
                )
                for row in rows
            ]

    def get_extension(self, extension_id: str) -> ExtensionRecord | None:
        """Get a specific extension by ID."""
        with self._lock, managed_connection(
            sqlite3.connect(self.db_path, timeout=30)
        ) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute(
                "SELECT * FROM extensions WHERE extension_id = ?",
                (extension_id,),
            )
            row = cursor.fetchone()

            if row:
                return ExtensionRecord(
                    extension_id=row["extension_id"],
                    domain=row["domain"],
                    extension_type=row["extension_type"],
                    capabilities=json.loads(row["capabilities"]),
                    endpoint=row["endpoint"],
                    metadata=json.loads(row["metadata"]),
                    registered_at=row["registered_at"],
                    last_heartbeat=row["last_heartbeat"],
                    status=row["status"],
                )
            return None

    def get_domains(self) -> list[str]:
        """Get list of all registered domains."""
        with self._lock, managed_connection(
            sqlite3.connect(self.db_path, timeout=30)
        ) as conn:
            cursor = conn.execute(
                "SELECT DISTINCT domain FROM extensions WHERE status = 'active'"
            )
            return [row[0] for row in cursor.fetchall()]

    def get_statistics(self) -> dict[str, Any]:
        """Get catalog statistics."""
        with self._lock, managed_connection(
            sqlite3.connect(self.db_path, timeout=30)
        ) as conn:
            stats = {
                "total_extensions": conn.execute(
                    "SELECT COUNT(*) FROM extensions"
                ).fetchone()[0],
                "active_extensions": conn.execute(
                    "SELECT COUNT(*) FROM extensions WHERE status = 'active'"
                ).fetchone()[0],
                "domains": conn.execute(
                    "SELECT COUNT(DISTINCT domain) FROM extensions"
                ).fetchone()[0],
                "by_type": {},
            }

            cursor = conn.execute(
                """
                SELECT extension_type, COUNT(*)
                FROM extensions
                WHERE status = 'active'
                GROUP BY extension_type
                """
            )
            stats["by_type"] = {row[0]: row[1] for row in cursor.fetchall()}

            return stats


# Singleton instance
_catalog_instance: DomainCapabilityCatalog | None = None


def get_capability_catalog() -> DomainCapabilityCatalog:
    """Get the singleton DomainCapabilityCatalog instance."""
    global _catalog_instance
    if _catalog_instance is None:
        _catalog_instance = DomainCapabilityCatalog()
    return _catalog_instance
