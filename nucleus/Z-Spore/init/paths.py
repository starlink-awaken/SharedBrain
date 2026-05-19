from __future__ import annotations

"""
---
Type: Genomic Component
Status: ACTIVE
Version: 1.1.0
Owner: "@Prime"
Layer: L0
Summary: ProjectPaths - L0 authority for filesystem topology.
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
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



from pathlib import Path

from nucleus.Z_Core.L0_Genome.path_resolver import PathResolver


class _classproperty(property):
    def __get__(self, obj, owner):
        return self.fget(owner)

class ProjectPaths:
    """B-OS project path registry (Delegating to PathResolver)."""

    @classmethod
    def root(cls) -> Path:
        return PathResolver.get_root()

    @_classproperty
    def ROOT(cls) -> Path:
        return cls.root()

    @_classproperty
    def DATA(cls) -> Path:
        return PathResolver.get_data_dir()

    @_classproperty
    def LOGS(cls) -> Path:
        return PathResolver.get_logs_dir()

    @_classproperty
    def DB(cls) -> Path:
        return PathResolver.get_db_dir()

    @_classproperty
    def DB_ORGANS(cls) -> Path:
        return cls.DB / "organs"

    @_classproperty
    def DB_CORE(cls) -> Path:
        return cls.DB / "core"

    @classmethod
    def get_db_path(cls, organ_name: str, db_name: str) -> Path:
        return Path(PathResolver.resolve_db(organ_name, db_name))

    @classmethod
    def get_core_db_path(cls, db_name: str) -> Path:
        return Path(PathResolver.resolve_core_db(db_name))

    @classmethod
    def ensure_directories(cls) -> None:
        """Handled by PathResolver automatically."""
        pass

    @classmethod
    def reset(cls) -> None:
        """Reset path state (stateless in current implementation)."""
        pass
