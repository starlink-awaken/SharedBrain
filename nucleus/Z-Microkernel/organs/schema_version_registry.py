from __future__ import annotations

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
# Schema Version Registry ≡ Module
# 内涵 ≝ {Schema, Version, Registry}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, SchemaVersionRegistry)}
# 功能 ⊢ {Schema_Version, Version_Registry, Registry_Init}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: microkernel
# status: active
# ---

import logging
from collections import deque
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime

logger = logging.getLogger(__name__)


@dataclass
class SchemaVersion:
    schema_name: str
    version: str
    status: str = "active"
    deprecated_at: str | None = None
    successor: str | None = None


@dataclass
class MigrationPath:
    from_version: str
    to_version: str
    migration_fn: Callable
    reversible: bool = False


class SchemaVersionRegistry:

    def __init__(self) -> None:
        self._versions: dict[tuple[str, str], SchemaVersion] = {}
        self._migrations: dict[tuple[str, str, str], MigrationPath] = {}

    def register_version(self, schema_name: str, version: str) -> None:
        key = (schema_name, version)
        if key in self._versions:
            logger.warning("Version %s already registered for schema %s", version, schema_name)
            return
        self._versions[key] = SchemaVersion(schema_name=schema_name, version=version)

    def deprecate_version(self, schema_name: str, version: str, successor: str) -> None:
        key = (schema_name, version)
        if key not in self._versions:
            raise ValueError(f"Version {version} not found for schema {schema_name}")
        sv = self._versions[key]
        sv.status = "deprecated"
        sv.deprecated_at = datetime.now(UTC).isoformat()
        sv.successor = successor

    def get_active_version(self, schema_name: str) -> str | None:
        active = [
            sv.version
            for (name, _), sv in self._versions.items()
            if name == schema_name and sv.status == "active"
        ]
        if not active:
            return None
        return sorted(active)[-1]

    def register_migration(self, path: MigrationPath, schema_name: str) -> None:
        key = (schema_name, path.from_version, path.to_version)
        self._migrations[key] = path

    def get_migration_path(
        self, schema_name: str, from_ver: str, to_ver: str
    ) -> list[MigrationPath]:
        if from_ver == to_ver:
            return []

        adjacency: dict[str, list[str]] = {}
        for (sn, fv, tv) in self._migrations:
            if sn != schema_name:
                continue
            adjacency.setdefault(fv, []).append(tv)

        queue: deque[list[str]] = deque([[from_ver]])
        visited: set[str] = {from_ver}

        while queue:
            current_path = queue.popleft()
            current_node = current_path[-1]
            for neighbor in adjacency.get(current_node, []):
                if neighbor == to_ver:
                    result: list[MigrationPath] = []
                    full = current_path + [neighbor]
                    for i in range(len(full) - 1):
                        key = (schema_name, full[i], full[i + 1])
                        result.append(self._migrations[key])
                    return result
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append(current_path + [neighbor])

        return []

    def is_compatible(self, schema_name: str, version: str) -> bool:
        key = (schema_name, version)
        if key not in self._versions:
            return False
        return self._versions[key].status in ("active", "deprecated")

    def retire_version(self, schema_name: str, version: str) -> None:
        key = (schema_name, version)
        if key not in self._versions:
            raise ValueError(f"Version {version} not found for schema {schema_name}")
        self._versions[key].status = "retired"
