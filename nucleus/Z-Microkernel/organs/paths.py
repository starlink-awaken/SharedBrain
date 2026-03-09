"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L3
---
"""

from __future__ import annotations


# =============================================================================
# B-OS 项目路径中心 - 统一管理内核与域的所有物理路径映射。
# =============================================================================


import os
from pathlib import Path


class _classproperty(property):
    def __get__(self, obj, owner):
        return self.fget(owner)


class ProjectPaths:
    """B-OS project path registry with BOS_ROOT-aware class properties."""

    @classmethod
    def root(cls) -> Path:
        """Return the repository root, overridable via BOS_ROOT."""
        return Path(
            os.environ.get(
                "BOS_ROOT",
                os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../..")),
            )
        )

    @_classproperty
    def ROOT(cls) -> Path:
        return cls.root()

    @_classproperty
    def DATA(cls) -> Path:
        return cls.root() / "data"

    @_classproperty
    def LOGS(cls) -> Path:
        return cls.root() / "logs"

    @_classproperty
    def DB(cls) -> Path:
        return cls.DATA / "db"

    @_classproperty
    def DATA_ROOT(cls) -> Path:
        return cls.DATA

    @_classproperty
    def DB_ROOT(cls) -> Path:
        return cls.DB

    @_classproperty
    def DB_ORGANS(cls) -> Path:
        return cls.DB / "organs"

    @_classproperty
    def DB_CORE(cls) -> Path:
        return cls.DB / "core"

    @_classproperty
    def DB_BACKUP(cls) -> Path:
        return cls.DB / "backup"

    @_classproperty
    def USER_DATA(cls) -> Path:
        return cls.DATA / "user"

    @_classproperty
    def DATA_CACHE(cls) -> Path:
        return cls.DATA / "cache"

    @_classproperty
    def CONFIG_ROOT(cls) -> Path:
        return cls.root() / "config"

    @_classproperty
    def CONFIG_TEMPLATES(cls) -> Path:
        return cls.CONFIG_ROOT / "templates"

    @_classproperty
    def CONFIG_ENV(cls) -> Path:
        return cls.CONFIG_ROOT / "env"

    @_classproperty
    def CONFIG_SCHEMAS(cls) -> Path:
        return cls.CONFIG_ROOT / "schemas"

    @_classproperty
    def LOGS_ROOT(cls) -> Path:
        return cls.LOGS

    @_classproperty
    def APP_LOGS(cls) -> Path:
        return cls.LOGS / "app"

    @_classproperty
    def ACCESS_LOGS(cls) -> Path:
        return cls.LOGS / "access"

    @_classproperty
    def ERROR_LOGS(cls) -> Path:
        return cls.LOGS / "error"

    @_classproperty
    def AUDIT_LOGS(cls) -> Path:
        return cls.LOGS / "audit"

    @_classproperty
    def PERFORMANCE_LOGS(cls) -> Path:
        return cls.LOGS / "performance"

    @_classproperty
    def ARCHIVE_LOGS(cls) -> Path:
        return cls.LOGS / "archive"

    @_classproperty
    def SCHEMA(cls) -> Path:
        return cls.DATA / "schema"

    @_classproperty
    def MIGRATIONS(cls) -> Path:
        return cls.DATA / "migrations"

    @_classproperty
    def RUNTIME(cls) -> Path:
        return cls.root() / ".runtime"

    @_classproperty
    def RUNTIME_ROOT(cls) -> Path:
        return cls.RUNTIME

    @_classproperty
    def PIDS(cls) -> Path:
        return cls.RUNTIME / "pids"

    @_classproperty
    def LOCKS(cls) -> Path:
        return cls.RUNTIME / "locks"

    @_classproperty
    def TMP(cls) -> Path:
        return cls.RUNTIME / "tmp"

    @_classproperty
    def RUNTIME_CACHE(cls) -> Path:
        return cls.RUNTIME / "cache"

    @_classproperty
    def WORKSPACES(cls) -> Path:
        return cls.RUNTIME / "workspaces"

    @_classproperty
    def NUCLEUS(cls) -> Path:
        return cls.root() / "nucleus"

    @_classproperty
    def ORGANS(cls) -> Path:
        return cls.root() / "organs"

    @_classproperty
    def TESTS(cls) -> Path:
        return cls.root() / "tests"

    @_classproperty
    def DOCS(cls) -> Path:
        return cls.root() / "docs"

    @_classproperty
    def BIN(cls) -> Path:
        return cls.root() / "bin"

    @classmethod
    def get_db_path(cls, organ_name: str, db_name: str) -> Path:
        """Return the database path for an organ-scoped SQLite file."""
        organ_dir = cls.DB_ORGANS / organ_name
        try:
            organ_dir.mkdir(parents=True, exist_ok=True)
        except OSError:
            pass  # May fail in test environments with read-only BOS_ROOT
        return organ_dir / db_name

    @classmethod
    def get_core_db_path(cls, db_name: str) -> Path:
        """Return the database path for a core SQLite file."""
        try:
            cls.DB_CORE.mkdir(parents=True, exist_ok=True)
        except OSError:
            pass  # May fail in test environments with read-only BOS_ROOT
        return cls.DB_CORE / db_name

    @classmethod
    def get_log_path(cls, log_type: str, log_name: str) -> Path:
        """Return the path for a log file under the selected log namespace."""
        log_type_map = {
            "app": cls.APP_LOGS,
            "access": cls.ACCESS_LOGS,
            "error": cls.ERROR_LOGS,
            "audit": cls.AUDIT_LOGS,
            "performance": cls.PERFORMANCE_LOGS,
        }
        log_dir = log_type_map.get(log_type, cls.APP_LOGS)
        log_dir.mkdir(parents=True, exist_ok=True)
        return log_dir / log_name

    @classmethod
    def get_config_path(cls, config_name: str, env: str | None = None) -> Path:
        """Return a config path from env-specific or template configuration."""
        if env:
            return cls.CONFIG_ENV / f"{env}.yaml"
        return cls.CONFIG_TEMPLATES / f"{config_name}.template"

    @classmethod
    def get_pid_path(cls, process_name: str) -> Path:
        """Return the path for a PID file."""
        cls.PIDS.mkdir(parents=True, exist_ok=True)
        return cls.PIDS / f"{process_name}.pid"

    @classmethod
    def get_lock_path(cls, lock_name: str) -> Path:
        """Return the path for a lock file."""
        cls.LOCKS.mkdir(parents=True, exist_ok=True)
        return cls.LOCKS / f"{lock_name}.lock"

    @classmethod
    def get_tmp_path(cls, tmp_name: str) -> Path:
        """Return the path for a runtime temporary file."""
        cls.TMP.mkdir(parents=True, exist_ok=True)
        return cls.TMP / tmp_name

    @classmethod
    def reset(cls) -> None:
        """Recreate core directories for test isolation."""
        cls.ensure_directories()

    @classmethod
    def ensure_directories(cls) -> None:
        """Ensure all standard project directories exist."""
        for directory in (
            cls.DATA,
            cls.LOGS,
            cls.DB,
            cls.DB_ORGANS,
            cls.DB_CORE,
            cls.DB_BACKUP,
            cls.USER_DATA,
            cls.DATA_CACHE,
            cls.CONFIG_ROOT,
            cls.CONFIG_TEMPLATES,
            cls.CONFIG_ENV,
            cls.CONFIG_SCHEMAS,
            cls.SCHEMA,
            cls.MIGRATIONS,
            cls.RUNTIME,
            cls.PIDS,
            cls.LOCKS,
            cls.TMP,
            cls.RUNTIME_CACHE,
            cls.WORKSPACES,
            cls.APP_LOGS,
            cls.ACCESS_LOGS,
            cls.ERROR_LOGS,
            cls.AUDIT_LOGS,
            cls.PERFORMANCE_LOGS,
            cls.ARCHIVE_LOGS,
        ):
            directory.mkdir(parents=True, exist_ok=True)


ProjectPaths.ensure_directories()
