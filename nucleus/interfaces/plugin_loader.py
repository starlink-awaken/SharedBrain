from __future__ import annotations

"""
---
Type: Interface
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Layer: nucleus/interfaces
Summary: Dynamic plugin loader — discovers and loads SynapsePlugin implementations from plugin directories.
Tags:
  - plugin
  - loader
  - extensibility
  - m5
Authority: nucleus/Z-Core/L2-Law/plugin-spec.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# PluginLoader ≡ Module
# 内涵 ≝ {PluginLoader, PLUGIN_DIRS}
# 外延 ≝ {e | e ∈ Nucleus ∧ uses(e, PluginLoader)}
# 功能 ⊢ {Discover_Plugins, Load_Plugin, Unload_Plugin, List_Plugins}
# =============================================================================
import importlib.util
import logging
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Literal

import yaml

if TYPE_CHECKING:
    pass

from nucleus.interfaces.plugin_interface import PluginMetadata, SynapsePlugin

logger = logging.getLogger(__name__)

#: Default search paths for plugin packages.
#: Both paths are used; missing directories are silently skipped.
PLUGIN_DIRS: list[Path] = [
    Path.home() / ".sharedbrain" / "plugins",
    Path("config/plugins"),  # project-local plugins
]


@dataclass(frozen=True, slots=True)
class PluginLoadStatus:
    """Outcome of a plugin load attempt."""

    status: Literal["loaded", "error"]
    plugin: SynapsePlugin | None = None
    error: str | None = None


class PluginLoader:
    """Discovers and loads :class:`SynapsePlugin` implementations from plugin directories.

    Plugin directories are searched in order.  Each sub-directory that contains
    both ``plugin.yaml`` and ``__init__.py`` (exposing a ``plugin_class``
    attribute) is considered a valid plugin package.

    Args:
        plugin_dirs: Override the default search paths.
    """

    def __init__(self, plugin_dirs: list[Path] | None = None) -> None:
        self._dirs: list[Path] = plugin_dirs if plugin_dirs is not None else PLUGIN_DIRS
        self._loaded: dict[str, SynapsePlugin] = {}
        self._load_statuses: dict[str, PluginLoadStatus] = {}

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def discover(self) -> list[str]:
        """Return list of plugin names found across all plugin directories.

        Non-existent directories are silently skipped.  A directory is
        considered a plugin if it contains both ``plugin.yaml`` and
        ``__init__.py``.
        """
        found: list[str] = []
        for base in self._dirs:
            if not base.is_dir():
                continue
            for candidate in sorted(base.iterdir()):
                if not candidate.is_dir():
                    continue
                if (candidate / "plugin.yaml").is_file() and (candidate / "__init__.py").is_file():
                    found.append(candidate.name)
        return found

    def load(self, plugin_name: str) -> SynapsePlugin:
        """Load and return a plugin instance by name.

        The plugin is located by scanning plugin directories.  On success the
        instance is cached in ``self._loaded`` so subsequent calls return the
        same object.

        Args:
            plugin_name: The kebab-case plugin identifier.

        Raises:
            FileNotFoundError: If no matching plugin directory is found.
            AttributeError: If ``__init__.py`` does not expose ``plugin_class``.
            TypeError: If ``plugin_class`` is not a :class:`SynapsePlugin` subclass.
        """
        if plugin_name in self._loaded:
            return self._loaded[plugin_name]

        plugin_dir = self._find_plugin_dir(plugin_name)
        instance = self._load_from_path(plugin_dir)
        self._loaded[plugin_name] = instance
        self._load_statuses[plugin_name] = PluginLoadStatus(status="loaded", plugin=instance, error=None)
        return instance

    def load_all(self) -> dict[str, PluginLoadStatus]:
        """Load all discovered plugins and report per-plugin status.

        Returns:
            Mapping of plugin name → load status entry.
        """
        results: dict[str, PluginLoadStatus] = {}
        for name in self.discover():
            try:
                plugin = self.load(name)
                results[name] = PluginLoadStatus(status="loaded", plugin=plugin, error=None)
            except Exception as exc:  # noqa: BLE001 — plugin sandbox isolation; plugin code may raise any exception
                logger.warning("Failed to load plugin %r: %s", name, exc)
                results[name] = PluginLoadStatus(status="error", plugin=None, error=str(exc))
                self._load_statuses[name] = results[name]
        return results

    def get(self, name: str) -> SynapsePlugin | None:
        """Return loaded plugin by name, or ``None`` if not loaded."""
        return self._loaded.get(name)

    def get_load_status(self, name: str) -> PluginLoadStatus | None:
        """Return latest load status for a plugin, or ``None`` if never attempted."""
        return self._load_statuses.get(name)

    def unload(self, name: str) -> bool:
        """Unload plugin by name, invoking ``cleanup()`` synchronously via asyncio.

        Args:
            name: Plugin name to unload.

        Returns:
            ``True`` if the plugin was loaded and has now been unloaded,
            ``False`` if it was not loaded.
        """
        instance = self._loaded.pop(name, None)
        if instance is None:
            return False
        import asyncio

        try:
            loop = asyncio.get_event_loop()
            if loop.is_running():
                loop.create_task(instance.cleanup())
            else:
                loop.run_until_complete(instance.cleanup())
        except Exception as exc:  # noqa: BLE001 — asyncio loop state and plugin cleanup() may raise unpredictably; best-effort
            logger.warning("cleanup() failed for plugin %r: %s", name, exc)
        return True

    def list_loaded(self) -> list[str]:
        """Return names of all currently loaded plugins."""
        return list(self._loaded.keys())

    def get_version(self, name: str) -> str | None:
        """Return the version string of a loaded plugin, or ``None`` if not loaded.

        Args:
            name: Plugin name (kebab-case).
        """
        plugin = self._loaded.get(name)
        return plugin.metadata.version if plugin else None

    def check_update_available(self, name: str, registry: list[dict]) -> tuple[bool, str]:
        """Check whether a newer version is available for a loaded plugin.

        Compares the loaded plugin's version against the registry entry using
        simple string inequality (semver-aware comparison is intentionally left
        for a future enhancement).

        Args:
            name: Plugin name (kebab-case).
            registry: List of registry entry dicts (each with ``name`` and
                ``version`` keys), typically loaded from
                ``config/plugin_registry.yaml``.

        Returns:
            A ``(update_available, latest_version)`` tuple.  When the plugin is
            not loaded or not found in the registry, returns ``(False, "")``.
        """
        current = self.get_version(name)
        if not current:
            return False, ""
        for entry in registry:
            if entry.get("name") == name:
                latest = entry.get("version", "0.0.0")
                return latest != current, str(latest)
        return False, ""

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _find_plugin_dir(self, plugin_name: str) -> Path:
        """Locate the directory for *plugin_name* across all plugin dirs."""
        for base in self._dirs:
            candidate = base / plugin_name
            if candidate.is_dir() and (candidate / "plugin.yaml").is_file():
                return candidate
        raise FileNotFoundError(f"Plugin {plugin_name!r} not found in any of: {self._dirs}")

    def _load_from_path(self, plugin_dir: Path) -> SynapsePlugin:
        """Load a plugin instance from *plugin_dir*.

        Steps:
        1. Parse ``plugin.yaml`` to build :class:`PluginMetadata`.
        2. Import ``__init__.py`` via ``importlib``.
        3. Retrieve ``plugin_class`` attribute.
        4. Instantiate and return the plugin.

        Args:
            plugin_dir: Path to the plugin package directory.

        Raises:
            FileNotFoundError: If ``plugin.yaml`` or ``__init__.py`` is missing.
            AttributeError: If the module does not expose ``plugin_class``.
            TypeError: If ``plugin_class`` is not a ``SynapsePlugin`` subclass.
        """
        yaml_path = plugin_dir / "plugin.yaml"
        init_path = plugin_dir / "__init__.py"

        if not yaml_path.is_file():
            raise FileNotFoundError(f"Missing plugin.yaml in {plugin_dir}")
        if not init_path.is_file():
            raise FileNotFoundError(f"Missing __init__.py in {plugin_dir}")

        # --- Parse metadata ---
        with yaml_path.open() as fh:
            raw: dict = yaml.safe_load(fh) or {}

        metadata = PluginMetadata(
            name=raw["name"],
            version=raw["version"],
            description=raw["description"],
            author=raw.get("author", ""),
            capabilities=raw.get("capabilities", []),
            eu_cost_per_call=float(raw.get("eu_cost_per_call", 0.1)),
            requires_network=bool(raw.get("requires_network", False)),
        )

        # --- Import module ---
        module_name = f"_bos_plugin_{metadata.name.replace('-', '_')}"
        spec = importlib.util.spec_from_file_location(module_name, init_path)
        if spec is None or spec.loader is None:
            raise ImportError(f"Cannot create module spec for {init_path}")

        module = importlib.util.module_from_spec(spec)
        sys.modules[module_name] = module
        spec.loader.exec_module(module)  # type: ignore[union-attr]

        # --- Retrieve plugin_class ---
        if not hasattr(module, "plugin_class"):
            raise AttributeError(f"Plugin module {init_path} does not expose 'plugin_class'")

        plugin_cls = module.plugin_class
        if not (isinstance(plugin_cls, type) and issubclass(plugin_cls, SynapsePlugin)):
            raise TypeError(
                f"plugin_class in {init_path} must be a SynapsePlugin subclass, got {plugin_cls!r}"
            )

        instance: SynapsePlugin = plugin_cls()

        # Attach parsed metadata if the subclass delegates via a stored attribute
        # (convenience: plugins that store _metadata = PluginMetadata(...) from yaml)
        if not hasattr(instance, "_metadata_override"):
            try:
                # Validate that metadata property works
                _ = instance.metadata
            except Exception:  # noqa: BLE001 — probe: plugin metadata property may not be implemented; best-effort fallback
                object.__setattr__(instance, "_yaml_metadata", metadata)

        return instance
