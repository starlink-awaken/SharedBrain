# ---
# domain: D-Extension
# layer: organ
# status: active
# ---
from __future__ import annotations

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
                    capabilities=ext_data.get("capabilities", []),
                    tags=ext_data.get("tags", []),
                    eu_cost=ext_data.get("eu_cost", 0.0),
                    installed_at=ext_data.get("installed_at", time.time()),
                    updated_at=ext_data.get("updated_at"),
                    last_error=ext_data.get("last_error"),
                    instance_id=ext_data.get("instance_id"),
                    current_eu_spent=ext_data.get("current_eu_spent", 0.0),
                    total_invocations=ext_data.get("total_invocations", 0),
                    owner_id=ext_data.get("owner_id", ""),
                    parent_node_id=ext_data.get("parent_node_id", ""),
                    run_mode=ext_data.get("run_mode", "collective"),
                    risk_tier=ext_data.get("risk_tier", "standard"),
                    governance_scope=ext_data.get("governance_scope", ""),
                    tool_permissions=ext_data.get("tool_permissions", []),
                    memory_mounts=ext_data.get("memory_mounts", []),
                )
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
