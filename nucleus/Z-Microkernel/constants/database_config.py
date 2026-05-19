from __future__ import annotations

"""
---
Type: Module
Layer: L1
Domain: Z-Microkernel
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Summary: 'Database configuration and path management for B-OS.'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Database Config ≡ Module
# 内涵 ≝ {Database, Config}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, DatabaseConfig)}
# 功能 ⊢ {Database_Config, Init_Database, Validate_Config}
# =============================================================================



import os
from pathlib import Path
from typing import Protocol


class SQLiteConnection(Protocol):
    """Protocol for SQLite-like connections used by optimization helpers."""

    def execute(self, statement: str) -> object: ...


class DatabaseConfig:
    """Centralized database configuration.

    Provides unified database path management and connection settings
    across all B-OS components.
    """

    # Environment variable names
    ENV_BOS_ROOT = "BOS_ROOT"
    ENV_BOS_TEST_MODE = "BOS_TEST_MODE"
    ENV_STATE_MGMT_DB = "BOS_STATEMGMT_DB"

    # Default database names
    DB_STATE_MGMT = "state_mgmt.db"
    DB_REGISTRY = "registry.db"
    DB_MEMORY = "memory.db"
    DB_ECONOMY = "metabolic.db"
    DB_IMMUNITY = "audit_log.db"
    DB_EXECUTION = "task_state.db"

    # Default paths (relative to BOS_ROOT)
    PATH_CORE = "data/db/core"
    PATH_ORGANS = "data/db/organs"
    PATH_STATE = "data/db/state"

    @classmethod
    def get_bos_root(cls) -> Path:
        """Get BOS root directory.

        Returns:
            Path to BOS root, defaults to ~/.bos
        """
        return Path(os.environ.get(cls.ENV_BOS_ROOT, Path.home() / ".bos"))

    @classmethod
    def get_db_path(cls, db_name: str, subdir: str | None = None) -> str:
        """Get full database path.

        Args:
            db_name: Database filename (e.g., 'state_mgmt.db')
            subdir: Optional subdirectory under db path

        Returns:
            Full path to database file
        """
        bos_root = cls.get_bos_root()

        # Test mode uses in-memory or temp
        if os.environ.get(cls.ENV_BOS_TEST_MODE) == "1":
            return ":memory:"

        if subdir:
            db_dir = bos_root / cls.PATH_STATE / subdir
        else:
            db_dir = bos_root / cls.PATH_STATE

        db_dir.mkdir(parents=True, exist_ok=True)
        return str(db_dir / db_name)

    @classmethod
    def get_state_mgmt_db(cls) -> str:
        """Get StateMgmt database path.

        Priority:
        1. BOS_STATEMGMT_DB environment variable
        2. Default path: ~/.bos/data/db/state/state_mgmt.db

        Returns:
            Path to StateMgmt database
        """
        # Check environment variable first
        env_path = os.environ.get(cls.ENV_STATE_MGMT_DB)
        if env_path:
            return env_path

        # Use unified path
        return cls.get_db_path(cls.DB_STATE_MGMT)

    @classmethod
    def get_component_db(cls, component: str, db_name: str | None = None) -> str:
        """Get component-specific database path.

        Args:
            component: Component name (e.g., 'memory', 'economy', 'immunity')
            db_name: Optional custom database name

        Returns:
            Path to component database
        """
        # Map components to default databases
        component_db_map = {
            "state": cls.DB_STATE_MGMT,
            "registry": cls.DB_REGISTRY,
            "memory": cls.DB_MEMORY,
            "economy": cls.DB_ECONOMY,
            "immunity": cls.DB_IMMUNITY,
            "execution": cls.DB_EXECUTION,
        }

        db = db_name or component_db_map.get(component, f"{component}.db")
        return cls.get_db_path(db, component)


class SQLiteConfig:
    """SQLite-specific configuration."""

    # Connection settings
    DEFAULT_TIMEOUT = 30.0
    DEFAULT_CHECK_SAME_THREAD = False

    # PRAGMA settings
    PRAGMA_WAL_MODE = "WAL"
    PRAGMA_SYNCHRONOUS = "NORMAL"
    PRAGMA_BUSY_TIMEOUT = 5000  # milliseconds
    PRAGMA_CACHE_SIZE = -64000  # 64MB negative = KB
    PRAGMA_JOURNAL_SIZE_LIMIT = 67108864  # 64MB

    @classmethod
    def apply_optimizations(cls, connection: SQLiteConnection) -> None:
        """Apply SQLite performance optimizations.

        Args:
            connection: SQLite connection object
        """
        connection.execute(f"PRAGMA journal_mode={cls.PRAGMA_WAL_MODE}")
        connection.execute(f"PRAGMA synchronous={cls.PRAGMA_SYNCHRONOUS}")
        connection.execute(f"PRAGMA busy_timeout={cls.PRAGMA_BUSY_TIMEOUT}")
        connection.execute(f"PRAGMA cache_size={cls.PRAGMA_CACHE_SIZE}")
        connection.execute(f"PRAGMA journal_size_limit={cls.PRAGMA_JOURNAL_SIZE_LIMIT}")


class ConnectionPoolConfig:
    """Connection pool configuration."""

    # Pool settings
    MAX_CONNECTIONS = 20
    MAX_KEEPALIVE = 10
    CONNECTION_TIMEOUT = 30.0

    # Retry settings
    MAX_RETRIES = 3
    RETRY_DELAY = 0.1  # seconds

    # Health check
    HEALTH_CHECK_INTERVAL = 30.0  # seconds


# Re-export for convenience
__all__ = [
    "DatabaseConfig",
    "SQLiteConfig",
    "ConnectionPoolConfig",
]
