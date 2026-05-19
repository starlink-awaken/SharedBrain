from __future__ import annotations

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L3
Domain: D-Extension
Summary: 'Plugin-Worker Bridge - Backward compatibility layer for existing plugins'
Tags: [extension, bridge, compatibility, migration]
Authority: organs/D-Extension/AGENTS.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# D_Execution_Component ≡ Plugin_Worker_Bridge
# 内涵 ≝ {Adapt, Wrap, Migrate}
# 外延 ≝ {e | e ∈ D-Extension ∧ wraps(e, BosPlugin)}
# 功能 ⊢ {Backward_Compatibility, Gradual_Migration, Unified_Interface}
# =============================================================================
import logging
from typing import Any

from nucleus.Z_Spore.interfaces.synapse import MessageEnvelope
from organs.D_Extension.organs.core.extension_interface import (
    ExtensionManifest,
    UnifiedExtension,
)
from organs.D_Extension.organs.plugin.plugin_base import BosPlugin

_log = logging.getLogger(__name__)


class PluginWorkerAdapter(UnifiedExtension):
    """
    Adapter that wraps existing BosPlugin to UnifiedExtension.

    This adapter enables gradual migration:
    - Existing plugins continue to work unchanged
    - New code can use UnifiedExtension features
    - Plugins can be migrated incrementally

    Usage:
        # Existing plugin
        class MyPlugin(BosPlugin):
            plugin_id = "my-plugin"
            ...

        # Wrap for unified interface
        adapter = PluginWorkerAdapter(MyPlugin())

        # Now it works as UnifiedExtension
        adapter.activate()
        adapter.handle_task(envelope)
    """

    def __init__(self, plugin: BosPlugin) -> None:
        # Don't call BosPlugin.__init__ - we wrap the existing instance
        self._plugin = plugin
        self._extension_id = getattr(plugin, 'plugin_id', 'unknown-plugin')
        self._version = getattr(plugin, 'plugin_version', '0.0.1')
        self._tags = getattr(plugin, 'plugin_tags', [])
        self._author = getattr(plugin, 'plugin_author', '')
        self._description = getattr(plugin, 'plugin_description', '')

        # UnifiedExtension state
        self._config: dict[str, Any] = {}
        self._current_load = 0.0
        self._active_tasks = 0

    @property
    def extension_id(self) -> str:
        """Return the plugin ID as extension ID."""
        return self._extension_id

    @property
    def extension_version(self) -> str:
        """Return plugin version."""
        return self._version

    @property
    def extension_tags(self) -> list[str]:
        """Return plugin tags as capabilities."""
        return self._tags

    @property
    def extension_author(self) -> str:
        """Return plugin author."""
        return self._author

    @property
    def extension_description(self) -> str:
        """Return plugin description."""
        return self._description

    # =====================================================================
    # BosPlugin Lifecycle Delegation
    # =====================================================================

    def configure(self, config: dict[str, Any]) -> None:
        """Delegate to wrapped plugin."""
        self._config = config
        self._plugin.configure(config)

    def activate(self) -> bool:
        """Activate the wrapped plugin."""
        result = self._plugin.activate()
        if result:
            # Call UnifiedExtension registration
            self._register_with_catalog()
        return result

    def deactivate(self) -> bool:
        """Deactivate the wrapped plugin."""
        self._unregister_from_catalog()
        return self._plugin.deactivate()

    @property
    def is_active(self) -> bool:
        """Check if plugin is active."""
        return self._plugin.is_active

    @property
    def state(self) -> object:
        """Return plugin state."""
        return self._plugin.state

    def health_check(self) -> dict[str, Any]:
        """Delegate to wrapped plugin health check."""
        base = self._plugin.health_check()
        base["adapter"] = "PluginWorkerAdapter"
        base["unified_extension"] = True
        return base

    def describe(self) -> object:
        """Return AgentCard for the plugin."""
        from nucleus.Z_Spore.interfaces.synapse import AgentCard

        return AgentCard(
            capabilities=self._tags,
            cost_class="medium",
            mode="active",
            max_eu_budget=self._config.get("max_eu_budget", 100.0),
        )

    # =====================================================================
    # ISynapseWorker Methods
    # =====================================================================

    def accept(self, envelope: MessageEnvelope) -> object:
        """
        Accept a task envelope.

        Plugins don't have native accept() - we simulate it.
        """
        from nucleus.Z_Spore.interfaces.synapse import Receipt

        if not self.is_active:
            return Receipt(
                envelope_id=envelope.id,
                status="REJECTED",
                reason="Plugin not active",
            )

        # Plugins accept all tasks they receive
        estimated_eu = self._config.get("eu_cost_per_call", 0.1)
        return Receipt(
            envelope_id=envelope.id,
            status="ACCEPTED",
            estimated_eu=estimated_eu,
        )

    def heartbeat(self) -> dict[str, Any]:
        """Return heartbeat metrics."""
        health = self.health_check()
        return {
            "status": health.get("status", "unknown"),
            "load": self._current_load,
            "active_tasks": self._active_tasks,
            "plugin_id": self._extension_id,
            "adapter": "PluginWorkerAdapter",
        }

    # =====================================================================
    # UnifiedExtension Methods
    # =====================================================================

    def handle_task(self, envelope: MessageEnvelope) -> dict[str, Any]:
        """
        Handle a task by delegating to the plugin.

        Since BosPlugin doesn't have a standard execute() method,
        we call a method named 'execute' if it exists, or return
        an error indicating manual handling is needed.
        """
        self._active_tasks += 1
        self._current_load = self._active_tasks / 10.0  # Assume max 10 concurrent

        try:
            # Try to find an execute method on the plugin
            if hasattr(self._plugin, 'execute'):
                result = self._plugin.execute(envelope.payload)
                return {"status": "SUCCESS", "result": result}
            elif hasattr(self._plugin, 'process'):
                result = self._plugin.process(envelope.payload)
                return {"status": "SUCCESS", "result": result}
            else:
                # Plugin doesn't have a callable interface
                return {
                    "status": "FAILED",
                    "error": "Plugin does not implement execute() or process()",
                    "hint": "Migrate plugin to UnifiedExtension for full integration",
                }
        except (AttributeError, KeyError, OSError, RuntimeError, TypeError, ValueError) as e:
            _log.exception("Plugin execution failed: %s", e)
            return {
                "status": "FAILED",
                "error": str(e),
            }
        finally:
            self._active_tasks -= 1
            self._current_load = self._active_tasks / 10.0

    def get_manifest(self) -> ExtensionManifest:
        """Return extension manifest for the plugin."""
        return ExtensionManifest(
            extension_id=self._extension_id,
            version=self._version,
            name=self._extension_id,
            description=self._description,
            author=self._author,
            capabilities=self._tags,
            endpoint=f"bos://execution/plugin/{self._extension_id}",
        )


class MigrationHelper:
    """
    Helper for migrating plugins to UnifiedExtension.

    Provides code analysis and migration suggestions.
    """

    @staticmethod
    def analyze_plugin(plugin_class: type[BosPlugin]) -> dict[str, Any]:
        """
        Analyze a plugin and provide migration recommendations.

        Returns:
            Analysis report with migration steps
        """
        report = {
            "plugin_id": getattr(plugin_class, 'plugin_id', 'unknown'),
            "current_base": plugin_class.__bases__[0].__name__,
            "recommendations": [],
            "auto_migratable": True,
            "complexity": "low",
        }

        # Check for methods that need migration
        methods_to_check = [
            ('execute', 'handle_task'),
            ('process', 'handle_task'),
            ('run', 'handle_task'),
        ]

        for old_method, new_method in methods_to_check:
            if hasattr(plugin_class, old_method):
                report["recommendations"].append(
                    f"Rename {old_method}() to {new_method}()"
                )

        # Check for attributes that need renaming
        attrs_to_check = [
            ('plugin_id', 'extension_id'),
            ('plugin_version', 'extension_version'),
            ('plugin_tags', 'extension_tags'),
            ('plugin_author', 'extension_author'),
            ('plugin_description', 'extension_description'),
        ]

        for old_attr, new_attr in attrs_to_check:
            if hasattr(plugin_class, old_attr):
                report["recommendations"].append(
                    f"Optionally rename {old_attr} to {new_attr}"
                )

        # Determine complexity
        if len(report["recommendations"]) > 5:
            report["complexity"] = "medium"
        if hasattr(plugin_class, '__init__') and plugin_class.__init__ != BosPlugin.__init__:
            report["complexity"] = "high"
            report["auto_migratable"] = False
            report["recommendations"].append(
                "Custom __init__ detected - manual migration required"
            )

        return report

    @staticmethod
    def generate_migrated_code(plugin_class: type[BosPlugin]) -> str:
        """
        Generate migrated code for a plugin.

        Returns:
            Python code as string
        """
        plugin_id = getattr(plugin_class, 'plugin_id', 'my_extension')
        version = getattr(plugin_class, 'plugin_version', '0.0.1')
        tags = getattr(plugin_class, 'plugin_tags', [])
        author = getattr(plugin_class, 'plugin_author', '')
        description = getattr(plugin_class, 'plugin_description', '')

        code = f'''"""
Migrated Extension: {plugin_id}
Auto-generated by MigrationHelper
"""

from nucleus.Z_Spore.interfaces.synapse import MessageEnvelope
from organs.D_Extension.organs.core.extension_interface import UnifiedExtension


class {plugin_class.__name__}(UnifiedExtension):
    """
    Migrated extension from BosPlugin.
    """

    # Extension metadata
    extension_id = "{plugin_id}"
    extension_version = "{version}"
    extension_tags = {tags!r}
    extension_author = "{author}"
    extension_description = "{description}"

    def handle_task(self, envelope: MessageEnvelope) -> dict:
        """
        Handle incoming tasks.

        Step: migrate your logic from the old execute()/process() method into this handler.
        """
        payload = envelope.payload

        # Your implementation here
        result = {{}}

        return {{
            "status": "SUCCESS",
            "result": result
        }}
'''
        return code


class PluginRegistryBridge:
    """
    Bridge that makes existing PluginRegistry work with DomainCapabilityCatalog.

    This ensures backward compatibility while enabling unified discovery.
    """

    def __init__(self, plugin_registry: object) -> None:
        self._plugin_registry = plugin_registry
        self._adapters: dict[str, PluginWorkerAdapter] = {}

    def sync_to_catalog(self) -> int:
        """
        Sync all plugins from PluginRegistry to DomainCapabilityCatalog.

        Returns:
            Number of plugins synced
        """
        from nucleus.Z_Microkernel.organs.domain_capability_catalog import (
            get_capability_catalog,
        )

        catalog = get_capability_catalog()
        plugins = self._plugin_registry.list_plugins()

        count = 0
        for plugin_info in plugins:
            plugin_id = plugin_info.get("plugin_id")
            if not plugin_id:
                continue

            # Get or create adapter
            if plugin_id not in self._adapters:
                plugin = self._plugin_registry.get(plugin_id)
                if plugin:
                    self._adapters[plugin_id] = PluginWorkerAdapter(plugin)

            adapter = self._adapters.get(plugin_id)
            if adapter:
                manifest = adapter.get_manifest()
                catalog.register_extension(
                    extension_id=manifest.extension_id,
                    domain="D-Execution",
                    extension_type="plugin_legacy",
                    capabilities=manifest.capabilities,
                    endpoint=manifest.endpoint,
                    metadata={
                        "version": manifest.version,
                        "author": manifest.author,
                        "description": manifest.description,
                        "adapter": "PluginWorkerAdapter",
                    },
                )
                count += 1

        _log.info("Synced %d plugins to DomainCapabilityCatalog", count)
        return count

    def get_adapter(self, plugin_id: str) -> PluginWorkerAdapter | None:
        """Get the adapter for a plugin."""
        return self._adapters.get(plugin_id)
