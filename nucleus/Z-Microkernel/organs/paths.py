"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Paths ≡ Module
# 内涵 ≝ {Paths}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Paths)}
# 功能 ⊢ {Init_Paths, Execute_Paths, Validate_Paths}
# =============================================================================

"""
Unified Path Configuration Module

This module provides a single source of truth for all file paths in SharedBrain B-OS.
All code should use this module instead of hardcoding paths.

Usage:
    from nucleus.Z_Microkernel.organs.paths import ProjectPaths
    
    db_path = ProjectPaths.get_db_path("economy", "metabolic.db")
    log_path = ProjectPaths.get_log_path("app", "app.log")
"""
from pathlib import Path
from typing import Optional


class ProjectPaths:
    """
    Centralized path configuration for SharedBrain B-OS.
    
    All paths are relative to the project root directory.
    """
    
    # Project root
    ROOT = Path(__file__).parent.parent.parent.parent
    
    # ============================================
    # Data Paths
    # ============================================
    DATA_ROOT = ROOT / "data"
    DB_ROOT = DATA_ROOT / "db"
    DB_CORE = DB_ROOT / "core"
    DB_ORGANS = DB_ROOT / "organs"
    DB_BACKUP = DB_ROOT / "backup"
    USER_DATA = DATA_ROOT / "user"
    DATA_CACHE = DATA_ROOT / "cache"
    
    # ============================================
    # Configuration Paths
    # ============================================
    CONFIG_ROOT = ROOT / "config"
    CONFIG_TEMPLATES = CONFIG_ROOT / "templates"
    CONFIG_ENV = CONFIG_ROOT / "env"
    CONFIG_SCHEMAS = CONFIG_ROOT / "schemas"
    
    # ============================================
    # Log Paths
    # ============================================
    LOGS_ROOT = ROOT / "logs"
    APP_LOGS = LOGS_ROOT / "app"
    ACCESS_LOGS = LOGS_ROOT / "access"
    ERROR_LOGS = LOGS_ROOT / "error"
    AUDIT_LOGS = LOGS_ROOT / "audit"
    PERFORMANCE_LOGS = LOGS_ROOT / "performance"
    ARCHIVE_LOGS = LOGS_ROOT / "archive"
    
    # ============================================
    # Runtime Paths
    # ============================================
    RUNTIME_ROOT = ROOT / ".runtime"
    PIDS = RUNTIME_ROOT / "pids"
    LOCKS = RUNTIME_ROOT / "locks"
    TMP = RUNTIME_ROOT / "tmp"
    RUNTIME_CACHE = RUNTIME_ROOT / "cache"
    WORKSPACES = RUNTIME_ROOT / "workspaces"
    
    # ============================================
    # Source Code Paths
    # ============================================
    NUCLEUS = ROOT / "nucleus"
    ORGANS = ROOT / "organs"
    TESTS = ROOT / "tests"
    DOCS = ROOT / "docs"
    BIN = ROOT / "bin"
    
    @classmethod
    def get_db_path(cls, organ_name: str, db_name: str) -> Path:
        """
        Get the path for an organ-specific database.
        
        Args:
            organ_name: Name of the organ (e.g., "economy", "immunity")
            db_name: Name of the database file (e.g., "metabolic.db")
            
        Returns:
            Path to the database file
            
        Example:
            >>> ProjectPaths.get_db_path("economy", "metabolic.db")
            PosixPath('/path/to/SharedBrain/data/db/organs/economy/metabolic.db')
        """
        organ_dir = cls.DB_ORGANS / organ_name
        organ_dir.mkdir(parents=True, exist_ok=True)
        return organ_dir / db_name
    
    @classmethod
    def get_core_db_path(cls, db_name: str) -> Path:
        """
        Get the path for a core system database.
        
        Args:
            db_name: Name of the database file (e.g., "sessions.db")
            
        Returns:
            Path to the database file
        """
        cls.DB_CORE.mkdir(parents=True, exist_ok=True)
        return cls.DB_CORE / db_name
    
    @classmethod
    def get_log_path(cls, log_type: str, log_name: str) -> Path:
        """
        Get the path for a log file.
        
        Args:
            log_type: Type of log ("app", "access", "error", "audit", "performance")
            log_name: Name of the log file (e.g., "app.log")
            
        Returns:
            Path to the log file
            
        Example:
            >>> ProjectPaths.get_log_path("app", "app.log")
            PosixPath('/path/to/SharedBrain/logs/app/app.log')
        """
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
    def get_config_path(cls, config_name: str, env: Optional[str] = None) -> Path:
        """
        Get the path for a configuration file.
        
        Args:
            config_name: Name of the config file (e.g., "app.yaml")
            env: Environment name (e.g., "development", "production")
                 If None, returns template path
            
        Returns:
            Path to the configuration file
        """
        if env:
            return cls.CONFIG_ENV / f"{env}.yaml"
        else:
            return cls.CONFIG_TEMPLATES / f"{config_name}.template"
    
    @classmethod
    def get_pid_path(cls, process_name: str) -> Path:
        """
        Get the path for a process ID file.
        
        Args:
            process_name: Name of the process (e.g., "bos_daemon")
            
        Returns:
            Path to the PID file
        """
        cls.PIDS.mkdir(parents=True, exist_ok=True)
        return cls.PIDS / f"{process_name}.pid"
    
    @classmethod
    def get_lock_path(cls, lock_name: str) -> Path:
        """
        Get the path for a lock file.
        
        Args:
            lock_name: Name of the lock (e.g., "database")
            
        Returns:
            Path to the lock file
        """
        cls.LOCKS.mkdir(parents=True, exist_ok=True)
        return cls.LOCKS / f"{lock_name}.lock"
    
    @classmethod
    def get_tmp_path(cls, tmp_name: str) -> Path:
        """
        Get the path for a temporary file.
        
        Args:
            tmp_name: Name of the temporary file
            
        Returns:
            Path to the temporary file
        """
        cls.TMP.mkdir(parents=True, exist_ok=True)
        return cls.TMP / tmp_name
    
    @classmethod
    def ensure_directories(cls):
        """
        Ensure all required directories exist.
        
        This should be called during system initialization.
        """
        directories = [
            cls.DATA_ROOT,
            cls.DB_ROOT,
            cls.DB_CORE,
            cls.DB_ORGANS,
            cls.DB_BACKUP,
            cls.USER_DATA,
            cls.DATA_CACHE,
            cls.CONFIG_ROOT,
            cls.CONFIG_TEMPLATES,
            cls.CONFIG_ENV,
            cls.CONFIG_SCHEMAS,
            cls.LOGS_ROOT,
            cls.APP_LOGS,
            cls.ACCESS_LOGS,
            cls.ERROR_LOGS,
            cls.AUDIT_LOGS,
            cls.PERFORMANCE_LOGS,
            cls.ARCHIVE_LOGS,
            cls.RUNTIME_ROOT,
            cls.PIDS,
            cls.LOCKS,
            cls.TMP,
            cls.RUNTIME_CACHE,
            cls.WORKSPACES,
        ]
        
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)


# Initialize directories on module import
ProjectPaths.ensure_directories()
