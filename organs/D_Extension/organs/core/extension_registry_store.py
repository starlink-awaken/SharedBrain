from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Extension Registry Store ≡ Module
# 内涵 ≝ {Extension, Registry, Store}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, ExtensionRegistryStore)}
# 功能 ⊢ {Extension_Registry, Registry_Store, Store_Init}
# =============================================================================

# ---
# domain: D-Extension
# layer: organ
# status: active
# ---

import json
import logging
import time
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from organs.D_Extension.organs.core.extension_manager import InstalledExtension

_log = logging.getLogger(__name__)


class ExtensionRegistryStore:
    """Persist and restore extension manager registry state."""

    def __init__(self, registry_file: Path) -> None:
        self.registry_file = registry_file
        self._allowed_run_modes = frozenset({"collective", "sovereign", "possession"})
        self._allowed_risk_tiers = frozenset({"low", "standard", "high", "critical"})

    @staticmethod
    def _string_value(value: object, *, default: str = "") -> str:
        return value if isinstance(value, str) else default

    @staticmethod
    def _string_list(value: object) -> list[str]:
        if not isinstance(value, list):
            return []
        return [item for item in value if isinstance(item, str) and item]

    @staticmethod
    def _float_value(value: object, *, default: float = 0.0) -> float:
        try:
            return float(value)
        except (TypeError, ValueError):
            return default

    @staticmethod
    def _int_value(value: object, *, default: int = 0) -> int:
        try:
            return int(value)
        except (TypeError, ValueError):
            return default

    def _normalize_run_mode(self, value: object) -> str:
        run_mode = self._string_value(value, default="collective").strip().lower()
        return run_mode if run_mode in self._allowed_run_modes else "collective"

    def _normalize_risk_tier(self, value: object) -> str:
        risk_tier = self._string_value(value, default="standard").strip().lower()
        return risk_tier if risk_tier in self._allowed_risk_tiers else "standard"

    def load(self) -> dict[str, InstalledExtension]:
        if not self.registry_file.exists():
            return {}

        try:
            with self.registry_file.open(encoding="utf-8") as handle:
                data = json.load(handle)

            from organs.D_Extension.organs.core.extension_manager import (
                ExtensionSource,
                ExtensionState,
                InstalledExtension,
            )

            loaded: dict[str, InstalledExtension] = {}
            for ext_data in data.get("extensions", []):
                if not isinstance(ext_data, dict):
                    continue
                try:
                    ext = InstalledExtension(
                        id=ext_data["id"],
                        name=ext_data["name"],
                        version=ext_data["version"],
                        source=ExtensionSource(ext_data["source"]),
                        source_ref=ext_data["source_ref"],
                        state=ExtensionState(ext_data["state"]),
                        install_path=Path(ext_data["install_path"]),
                        author=ext_data.get("author", ""),
                        description=ext_data.get("description", ""),
                        capabilities=self._string_list(ext_data.get("capabilities")),
                        tags=self._string_list(ext_data.get("tags")),
                        eu_cost=self._float_value(ext_data.get("eu_cost")),
                        installed_at=self._float_value(ext_data.get("installed_at", time.time()), default=time.time()),
                        updated_at=self._float_value(ext_data.get("updated_at"), default=0.0) or None,
                        last_error=self._string_value(ext_data.get("last_error"), default="") or None,
                        instance_id=self._string_value(ext_data.get("instance_id"), default="") or None,
                        current_eu_spent=self._float_value(ext_data.get("current_eu_spent")),
                        total_invocations=self._int_value(ext_data.get("total_invocations")),
                        owner_id=self._string_value(ext_data.get("owner_id")),
                        parent_node_id=self._string_value(ext_data.get("parent_node_id")),
                        run_mode=self._normalize_run_mode(ext_data.get("run_mode")),
                        risk_tier=self._normalize_risk_tier(ext_data.get("risk_tier")),
                        governance_scope=self._string_value(ext_data.get("governance_scope")),
                        tool_permissions=self._string_list(ext_data.get("tool_permissions")),
                        memory_mounts=self._string_list(ext_data.get("memory_mounts")),
                    )
                except (KeyError, TypeError, ValueError):
                    continue
                loaded[ext.id] = ext
            return loaded
        except (OSError, KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
            _log.error("Failed to load registry: %s", exc)
            return {}

    def save(self, extensions: dict[str, InstalledExtension]) -> None:
        data = {
            "extensions": [
                {
                    "id": ext.id,
                    "name": ext.name,
                    "version": ext.version,
                    "source": ext.source.value,
                    "source_ref": ext.source_ref,
                    "state": ext.state.value,
                    "install_path": str(ext.install_path),
                    "author": ext.author,
                    "description": ext.description,
                    "capabilities": ext.capabilities,
                    "tags": ext.tags,
                    "eu_cost": ext.eu_cost,
                    "installed_at": ext.installed_at,
                    "updated_at": ext.updated_at,
                    "last_error": ext.last_error,
                    "instance_id": ext.instance_id,
                    "current_eu_spent": ext.current_eu_spent,
                    "total_invocations": ext.total_invocations,
                    "owner_id": ext.owner_id,
                    "parent_node_id": ext.parent_node_id,
                    "run_mode": ext.run_mode,
                    "risk_tier": ext.risk_tier,
                    "governance_scope": ext.governance_scope,
                    "tool_permissions": ext.tool_permissions,
                    "memory_mounts": ext.memory_mounts,
                }
                for ext in extensions.values()
            ]
        }

        self.registry_file.parent.mkdir(parents=True, exist_ok=True)
        with self.registry_file.open("w", encoding="utf-8") as handle:
            json.dump(data, handle, indent=2)
