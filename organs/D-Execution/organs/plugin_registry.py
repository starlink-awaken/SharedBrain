"""
---
Type: Organ
Status: ACTIVE
Version: 0.0.1
Owner: '@Forge'
Layer: L3
Domain: D-Execution
Summary: 'Plugin registry — centralized discovery, validation, and lifecycle management'
Tags: [plugin, registry, ecosystem, lifecycle]
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# PluginRegistry ≡ Module
# 内涵 ≝ {PluginRegistry, RegistryEntry}
# 外延 ≝ {e | e ∈ D-Execution ∧ uses(e, PluginRegistry)}
# 功能 ⊢ {Register, Unregister, Discover, Lifecycle, Stats}
# =============================================================================


import importlib.util
import logging
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from organs.D_Execution.organs.plugin_base import BosPlugin, PluginState
try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError:  # pragma: no cover
    try:
        from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
    except ImportError:
        from base_membrane import BaseMembrane


logger = logging.getLogger(__name__)


@dataclass
class RegistryEntry:
    """Slot for a single registered plugin."""

    plugin_id: str
    plugin_class: type[BosPlugin]
    metadata: dict[str, Any]
    instance: BosPlugin | None = None
    registered_at: float = field(default_factory=time.time)


class PluginRegistry(BaseMembrane):
    """Central plugin registry with discovery, validation, and lifecycle.

    Usage::

        registry = PluginRegistry()
        registry.register("greeting", GreetingPlugin, {"tags": ["utility"]})
        registry.activate("greeting")
        plugin = registry.get("greeting")
        registry.deactivate("greeting")
        registry.unregister("greeting")
    """

    def __init__(self) -> None:
        super().__init__(metadata_path="organs/D-Execution/organs/plugin_registry.py")
        self._entries: dict[str, RegistryEntry] = {}
        self._stats: dict[str, int] = {
            "total_registered": 0,
            "total_activated": 0,
            "total_deactivated": 0,
            "total_errors": 0,
            "load_from_directory_calls": 0,
        }

    # ------------------------------------------------------------------
    # CRUD
    # ------------------------------------------------------------------

    def register(
        self,
        plugin_id: str,
        plugin_class: type[BosPlugin],
        metadata: dict[str, Any] | None = None,
    ) -> bool:
        """Register a plugin class.

        Args:
            plugin_id:    Unique identifier (kebab-case recommended).
            plugin_class: Class that extends :class:`BosPlugin`.
            metadata:     Optional override metadata dict.

        Returns:
            ``True`` if registered successfully, ``False`` if duplicate.
        """
        if plugin_id in self._entries:
            logger.warning("Plugin %r already registered — skipping", plugin_id)
            return False

        if not (isinstance(plugin_class, type) and issubclass(plugin_class, BosPlugin)):
            raise TypeError(
                f"plugin_class must be a subclass of BosPlugin, got {plugin_class!r}"
            )

        merged_meta: dict[str, Any] = {
            "plugin_id": plugin_id,
            "version": getattr(plugin_class, "plugin_version", "0.0.1"),
            "tags": list(getattr(plugin_class, "plugin_tags", [])),
            "author": getattr(plugin_class, "plugin_author", ""),
            "description": getattr(plugin_class, "plugin_description", ""),
        }
        if metadata:
            merged_meta.update(metadata)

        entry = RegistryEntry(
            plugin_id=plugin_id,
            plugin_class=plugin_class,
            metadata=merged_meta,
        )
        self._entries[plugin_id] = entry
        self._stats["total_registered"] += 1
        logger.debug("Registered plugin %r", plugin_id)
        return True

    def unregister(self, plugin_id: str) -> bool:
        """Unregister (and deactivate if needed) a plugin.

        Returns:
            ``True`` if removed, ``False`` if not found.
        """
        if plugin_id not in self._entries:
            return False

        entry = self._entries[plugin_id]
        if entry.instance and entry.instance.is_active:
            entry.instance.deactivate()

        del self._entries[plugin_id]
        logger.debug("Unregistered plugin %r", plugin_id)
        return True

    def get(self, plugin_id: str) -> BosPlugin | None:
        """Return the plugin instance for *plugin_id*, or ``None``."""
        entry = self._entries.get(plugin_id)
        if entry is None:
            return None
        if entry.instance is None:
            entry.instance = entry.plugin_class()
        return entry.instance

    # ------------------------------------------------------------------
    # Lifecycle
    # ------------------------------------------------------------------

    def activate(self, plugin_id: str, config: dict[str, Any] | None = None) -> bool:
        """Instantiate (if needed) and activate the plugin.

        Returns:
            ``True`` on success.
        """
        plugin = self.get(plugin_id)
        if plugin is None:
            logger.error("Activate failed — plugin %r not registered", plugin_id)
            return False

        if config:
            plugin.configure(config)

        result = plugin.activate()
        if result:
            self._stats["total_activated"] += 1
        else:
            self._stats["total_errors"] += 1
        return result

    def deactivate(self, plugin_id: str) -> bool:
        """Deactivate an active plugin.

        Returns:
            ``True`` on success.
        """
        plugin = self.get(plugin_id)
        if plugin is None:
            return False

        result = plugin.deactivate()
        if result:
            self._stats["total_deactivated"] += 1
        else:
            self._stats["total_errors"] += 1
        return result

    # ------------------------------------------------------------------
    # Discovery
    # ------------------------------------------------------------------

    def list_plugins(self, tag: str | None = None) -> list[dict[str, Any]]:
        """Return metadata dicts for all registered plugins.

        Args:
            tag: If given, only plugins whose ``tags`` list contains this value.
        """
        results = []
        for entry in self._entries.values():
            meta = dict(entry.metadata)
            if entry.instance is not None:
                meta["state"] = entry.instance.state.value
            else:
                meta["state"] = PluginState.REGISTERED.value
            if tag is not None and tag not in meta.get("tags", []):
                continue
            results.append(meta)
        return results

    def load_from_directory(self, path: str) -> int:
        """Scan *path* for Python files containing BosPlugin subclasses.

        Each ``.py`` file is imported; any class that is a non-abstract subclass
        of ``BosPlugin`` with a non-empty ``plugin_id`` is registered.

        Args:
            path: Filesystem path to scan.

        Returns:
            Number of plugins successfully registered from this scan.
        """
        self._stats["load_from_directory_calls"] += 1
        base = Path(path)
        if not base.is_dir():
            logger.warning("load_from_directory: %r is not a directory", path)
            return 0

        count = 0
        for py_file in sorted(base.glob("*.py")):
            if py_file.name.startswith("_"):
                continue
            try:
                loaded = self._load_file(py_file)
                count += loaded
            except Exception:  # noqa: BLE001
                logger.exception("Failed to load plugins from %s", py_file)

        logger.debug("load_from_directory(%r): registered %d plugins", path, count)
        return count

    # ------------------------------------------------------------------
    # Stats
    # ------------------------------------------------------------------

    def get_stats(self) -> dict[str, Any]:
        """Return registry statistics."""
        return {
            **self._stats,
            "current_count": len(self._entries),
            "active_count": sum(
                1
                for e in self._entries.values()
                if e.instance and e.instance.is_active
            ),
        }

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _load_file(self, py_file: Path) -> int:
        """Import *py_file* and register any BosPlugin subclasses found."""
        module_name = f"_bos_plugin_dyn_{py_file.stem}_{id(self)}"
        spec = importlib.util.spec_from_file_location(module_name, py_file)
        if spec is None or spec.loader is None:
            return 0

        module = importlib.util.module_from_spec(spec)
        sys.modules[module_name] = module
        spec.loader.exec_module(module)  # type: ignore[union-attr]

        count = 0
        for attr_name in dir(module):
            obj = getattr(module, attr_name)
            if (
                isinstance(obj, type)
                and issubclass(obj, BosPlugin)
                and obj is not BosPlugin
                and getattr(obj, "plugin_id", "")
            ):
                pid = obj.plugin_id
                if self.register(pid, obj):
                    count += 1
        return count

    # ------------------------------------------------------------------
    # Dunder helpers
    # ------------------------------------------------------------------

    def __len__(self) -> int:
        return len(self._entries)

    def __contains__(self, plugin_id: str) -> bool:
        return plugin_id in self._entries

    def __repr__(self) -> str:
        return f"<PluginRegistry plugins={len(self._entries)}>"
