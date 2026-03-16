"""
---
Type: Genomic Component
Status: ACTIVE
Version: 1.1.0
Owner: "@Prime"
Layer: L0
Summary: PathResolver - Centralized authority for B-OS filesystem topology.
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
from __future__ import annotations

import os
from pathlib import Path

class PathResolver:
    """
    Standardizes how B-OS resolves all physical paths.
    Acts as the single source of truth for filesystem layout.
    """

    @staticmethod
    def get_root() -> Path:
        """Returns the absolute path to the B-OS repository root."""
        # Use BOS_ROOT env var or search upwards for .git or nucleus/
        root = os.environ.get("BOS_ROOT")
        if root:
            return Path(root).absolute()
        
        # Heuristic: search up from this file
        current = Path(__file__).resolve()
        for parent in current.parents:
            if (parent / "nucleus").exists() or (parent / ".git").exists():
                return parent
        
        return Path(os.getcwd()).absolute()

    @classmethod
    def get_data_dir(cls) -> Path:
        """Returns the base data directory (default: root/data)."""
        path = os.environ.get("BOS_DATA_DIR")
        p = Path(path).absolute() if path else cls.get_root() / "data"
        p.mkdir(parents=True, exist_ok=True)
        return p

    @classmethod
    def get_config_dir(cls) -> Path:
        """Returns the base config directory (default: root/config)."""
        path = os.environ.get("BOS_CONFIG_DIR")
        p = Path(path).absolute() if path else cls.get_root() / "config"
        p.mkdir(parents=True, exist_ok=True)
        return p

    @classmethod
    def get_db_dir(cls) -> Path:
        """Returns the central database directory (data/db)."""
        p = cls.get_data_dir() / "db"
        p.mkdir(parents=True, exist_ok=True)
        return p

    @classmethod
    def resolve_db(cls, domain: str, db_name: str) -> str:
        """
        Resolves an organ-scoped database path.
        Example: resolve_db('memory', 'fact_graph.db') -> 'data/db/organs/memory/fact_graph.db'
        """
        organ_dir = cls.get_db_dir() / "organs" / domain.lower()
        organ_dir.mkdir(parents=True, exist_ok=True)
        return str(organ_dir / db_name)

    @classmethod
    def resolve_data(cls, domain: str, name: str) -> str:
        """
        Resolves an organ-scoped data file path (JSON, CSV, etc).
        Example: resolve_data('memory', 'state.json') -> 'data/organs/memory/state.json'
        """
        organ_dir = cls.get_data_dir() / "organs" / domain.lower()
        organ_dir.mkdir(parents=True, exist_ok=True)
        return str(organ_dir / name)

    @classmethod
    def resolve_core_db(cls, db_name: str) -> str:
        """Resolves a kernel-scoped database path."""
        core_dir = cls.get_db_dir() / "core"
        core_dir.mkdir(parents=True, exist_ok=True)
        return str(core_dir / db_name)

    @classmethod
    def resolve_core_data(cls, name: str) -> str:
        """Resolves a kernel-scoped data file path."""
        core_dir = cls.get_data_dir() / "core"
        core_dir.mkdir(parents=True, exist_ok=True)
        return str(core_dir / name)

    @classmethod
    def resolve_config(cls, domain: str, config_name: str) -> str:
        """Resolves a standard config path for a domain."""
        domain_dir = cls.get_config_dir() / domain.lower()
        domain_dir.mkdir(parents=True, exist_ok=True)
        return str(domain_dir / config_name)

    @classmethod
    def resolve_protocol(cls, name: str) -> str:
        """Resolves a kernel-level protocol document path."""
        protocol_dir = cls.get_root() / "nucleus" / "Z-Core" / "L2-Law" / "protocols"
        protocol_dir.mkdir(parents=True, exist_ok=True)
        return str(protocol_dir / name)

    @classmethod
    def resolve_standard(cls, name: str) -> str:
        """Resolves a system-level standard document path."""
        standard_dir = cls.get_root() / "nucleus" / "Z-Core" / "L2-Law" / "standards"
        standard_dir.mkdir(parents=True, exist_ok=True)
        return str(standard_dir / name)

    @classmethod
    def get_runtime_dir(cls) -> Path:
        """Returns the .runtime directory for locks, pids, and caches."""
        p = cls.get_root() / ".runtime"
        p.mkdir(parents=True, exist_ok=True)
        return p

    @classmethod
    def get_log_dir(cls) -> Path:
        """Returns the centralized log directory."""
        p = cls.get_root() / "logs"
        p.mkdir(parents=True, exist_ok=True)
        return p
