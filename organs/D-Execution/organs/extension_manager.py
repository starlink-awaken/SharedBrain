"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L3
Domain: D-Execution
Summary: 'Extension Manager - Unified management for all extension sources'
Tags: [extension, manager, lifecycle, orchestration, cli]
Authority: organs/D-Execution/AGENTS.md
---
"""

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Execution_Organ ≡ Extension_Manager
# 内涵 ≝ {Install, Update, Remove, Configure, Monitor}
# 外延 ≝ {m | m ∈ D-Execution ∧ manages(m, Extension_Lifecycle)}
# 功能 ⊢ {Unified_Lifecycle, Source_Abstraction, Health_Monitoring, EU_Tracking}
# =============================================================================
import asyncio
import json
import logging
import shutil
import time
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

# from nucleus.Z_Microkernel.organs.uri_registrar import URIRoutingTable

_log = logging.getLogger(__name__)


class ExtensionSource(Enum):
    """Extension source types."""

    LOCAL = "local"
    MARKET = "market"
    GIT = "git"
    FEDERATION = "federation"


class ExtensionState(Enum):
    """Extension lifecycle states."""

    INSTALLED = "installed"
    ACTIVE = "active"
    PAUSED = "paused"
    ERROR = "error"
    UPDATING = "updating"
    REMOVING = "removing"


@dataclass
class InstalledExtension:
    """Installed extension record."""

    id: str
    name: str
    version: str
    source: ExtensionSource
    source_ref: str  # URL, market ID, git ref, etc.
    state: ExtensionState
    install_path: Path

    # Metadata
    author: str = ""
    description: str = ""
    capabilities: list[str] = field(default_factory=list)
    tags: list[str] = field(default_factory=list)
    eu_cost: float = 0.0

    # Lifecycle
    installed_at: float = field(default_factory=time.time)
    updated_at: float | None = None
    last_error: str | None = None

    # Runtime
    instance_id: str | None = None
    current_eu_spent: float = 0.0
    total_invocations: int = 0
    owner_id: str = ""
    parent_node_id: str = ""
    run_mode: str = "collective"
    risk_tier: str = "standard"
    governance_scope: str = ""
    tool_permissions: list[str] = field(default_factory=list)
    memory_mounts: list[str] = field(default_factory=list)


@dataclass
class InstallResult:
    """Result of install operation."""

    success: bool
    extension: InstalledExtension | None = None
    security_report: dict | None = None
    error: str | None = None


@dataclass
class UpdateResult:
    """Result of update operation."""

    success: bool
    old_version: str | None = None
    new_version: str | None = None
    changes: list[str] | None = None
    error: str | None = None


class ExtensionManager(BaseMembrane):
    """
    Extension Manager - Unified management for all extension sources.

    Architecture Compliance:
    - Located in D-Execution (L3) ✅
    - Integrates ExtensionLoader, MarketClient, GitIntegration, Discovery ✅
    - Uses BOS-URI for cross-domain calls ✅
    - Tracks EU consumption ✅

    Features:
    - Unified install from any source (local/market/git/federation)
    - Lifecycle management (install/update/remove/configure)
    - Health monitoring and EU tracking
    - Automatic updates
    - Dependency resolution
    """

    EXTENSIONS_DIR = Path("config/extensions")
    REGISTRY_FILE = Path("config/extension_registry.json")

    def __init__(
        self,
        extensions_dir: Path | None = None,
        registry_file: Path | None = None,
        auto_security: bool = True,
    ):
        super().__init__(metadata_path="organs/D_Execution/organs/extension_manager.py")

        self.extensions_dir = extensions_dir or self.EXTENSIONS_DIR
        self.extensions_dir.mkdir(parents=True, exist_ok=True)

        self.registry_file = registry_file or self.REGISTRY_FILE
        self.auto_security = auto_security

        # Extension registry
        self._extensions: dict[str, InstalledExtension] = {}
        self._load_registry()

        # Component references (lazy loaded)
        self._extension_loader: Any | None = None
        self._market_client: Any | None = None
        self._git_integration: Any | None = None
        self._discovery: Any | None = None

        # Running flag
        self._running = False
        self._monitor_task: asyncio.Task | None = None

        _log.info("ExtensionManager initialized: %d extensions", len(self._extensions))

    def _load_registry(self) -> None:
        """Load extension registry from disk."""
        if not self.registry_file.exists():
            return

        try:
            with open(self.registry_file, encoding="utf-8") as f:
                data = json.load(f)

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
                self._extensions[ext.id] = ext

        except (OSError, KeyError, TypeError, ValueError, json.JSONDecodeError) as e:
            _log.error("Failed to load registry: %s", e)

    def _save_registry(self) -> None:
        """Save extension registry to disk."""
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
                for ext in self._extensions.values()
            ]
        }

        self.registry_file.parent.mkdir(parents=True, exist_ok=True)
        with open(self.registry_file, "w") as f:
            json.dump(data, f, indent=2)

    # =====================================================================
    # Component Accessors
    # =====================================================================

    def _get_extension_loader(self) -> Any:
        """Lazy load extension loader."""
        if self._extension_loader is None:
            try:
                from organs.D_Execution.organs.extension_loader import ExtensionLoader
                self._extension_loader = ExtensionLoader()
            except ImportError:
                _log.error("Extension loader not available")
        return self._extension_loader

    async def _call_market(self, action: str, params: dict) -> Any:
        """Call market service via BOS-URI."""
        return await self.call_uri(f"bos://D-Gateway/market/{action}", params)

    def _get_market_client(self) -> Any:
        """Lazy load market client via BOS-URI gateway."""
        # Use lazy import to avoid circular dependencies
        # This is accessed via Gateway's extension_market_client
        if self._market_client is None:
            try:
                # Import through Gateway's public interface
                from organs.D_Gateway.organs.extension_market_client import (
                    get_extension_market_client,
                )
                self._market_client = get_extension_market_client()
            except ImportError:
                _log.error("Market client not available")
        return self._market_client

    def _get_git_integration(self) -> Any:
        """Lazy load git integration via Gateway."""
        if self._git_integration is None:
            try:
                # Git integration is provided by D-Gateway
                from organs.D_Gateway.organs.extension_git_integration import (
                    get_extension_git_integration,
                )
                self._git_integration = get_extension_git_integration()
            except ImportError:
                _log.error("Git integration not available")
        return self._git_integration

    def _get_discovery(self) -> Any:
        """Lazy load cross-node discovery via Gateway."""
        if self._discovery is None:
            try:
                # Discovery service is provided by D-Gateway
                from organs.D_Gateway.organs.cross_node_extension_discovery import (
                    get_cross_node_extension_discovery,
                )
                self._discovery = get_cross_node_extension_discovery()
            except ImportError:
                _log.error("Cross-node discovery not available")
        return self._discovery

    # =====================================================================
    # Lifecycle: Install
    # =====================================================================

    async def install_from_market(
        self,
        extension_id: str,
        version: str | None = None,
        auto_activate: bool = True,
    ) -> InstallResult:
        """
        Install extension from market.

        Args:
            extension_id: Extension ID in market
            version: Specific version (or latest)
            auto_activate: Whether to activate after install

        Returns:
            InstallResult
        """
        market = self._get_market_client()
        if not market:
            return InstallResult(success=False, error="Market client not available")

        # Get extension info
        ext_info = market.get_extension(extension_id)
        if not ext_info:
            return InstallResult(success=False, error=f"Extension not found: {extension_id}")

        # Check if already installed
        if extension_id in self._extensions:
            return InstallResult(
                success=False,
                error=f"Extension already installed: {extension_id}",
            )

        # Download and install
        install_path = self.extensions_dir / extension_id
        results = market.install_with_dependencies(extension_id, install_path)

        if not results or not results[-1].success:
            return InstallResult(
                success=False,
                error=results[-1].error if results else "Installation failed",
            )

        # Register
        ext = InstalledExtension(
            id=extension_id,
            name=ext_info.name,
            version=version or ext_info.version,
            source=ExtensionSource.MARKET,
            source_ref=f"market:{extension_id}",
            state=ExtensionState.INSTALLED,
            install_path=install_path,
            author=ext_info.author,
            description=ext_info.description,
            capabilities=ext_info.capabilities,
            tags=ext_info.tags,
            eu_cost=ext_info.eu_cost,
        )

        self._extensions[extension_id] = ext
        self._save_registry()

        # Activate if requested
        if auto_activate:
            await self.activate(extension_id)

        return InstallResult(
            success=True,
            extension=ext,
        )

    async def install_from_git(
        self,
        url: str,
        ref: str = "main",
        subdir: str | None = None,
        auth_token: str | None = None,
        auto_activate: bool = True,
    ) -> InstallResult:
        """
        Install extension from Git repository.

        Args:
            url: Git repository URL
            ref: Branch/tag/commit to checkout
            subdir: Subdirectory within repo
            auth_token: Authentication token
            auto_activate: Whether to activate after install

        Returns:
            InstallResult
        """
        git = self._get_git_integration()
        if not git:
            return InstallResult(success=False, error="Git integration not available")

        from organs.D_Gateway.organs.extension_git_integration import GitSource

        source = GitSource(url=url, ref=ref, subdir=subdir, auth_token=auth_token)
        result = git.clone(source)

        if not result.success:
            return InstallResult(success=False, error=result.error)

        extension_id = result.manifest.get("id") if result.manifest else None
        if not extension_id:
            return InstallResult(success=False, error="No extension ID in manifest")

        # Check if already installed
        if extension_id in self._extensions:
            return InstallResult(
                success=False,
                error=f"Extension already installed: {extension_id}",
            )

        # Register
        ext = InstalledExtension(
            id=extension_id,
            name=result.manifest.get("name", extension_id),
            version=result.version_tag or result.commit_hash[:8] or "unknown",
            source=ExtensionSource.GIT,
            source_ref=f"git:{url}@{ref}",
            state=ExtensionState.INSTALLED,
            install_path=result.local_path,
            author=result.manifest.get("author", ""),
            description=result.manifest.get("description", ""),
            capabilities=result.manifest.get("capabilities", []),
            tags=result.manifest.get("tags", []),
            eu_cost=result.manifest.get("eu_cost", 0.0),
        )

        self._extensions[extension_id] = ext
        self._save_registry()

        # Activate if requested
        if auto_activate:
            await self.activate(extension_id)

        return InstallResult(
            success=True,
            extension=ext,
        )

    async def install_from_federation(
        self,
        node_id: str,
        extension_id: str,
        auto_activate: bool = True,
    ) -> InstallResult:
        """
        Install extension from federated peer node.

        Args:
            node_id: Source node ID
            extension_id: Extension ID
            auto_activate: Whether to activate after install

        Returns:
            InstallResult
        """
        discovery = self._get_discovery()
        if not discovery:
            return InstallResult(success=False, error="Discovery service not available")

        # Find extension info
        key = f"{node_id}:{extension_id}"
        if key not in discovery._discovered:
            return InstallResult(
                success=False,
                error=f"Extension not discovered: {key}",
            )

        ext_info = discovery._discovered[key]

        # Transfer extension
        install_path = self.extensions_dir / extension_id
        result = await discovery.transfer_extension(ext_info, install_path)

        if not result.success:
            return InstallResult(success=False, error=result.error)

        # Register
        ext = InstalledExtension(
            id=extension_id,
            name=ext_info.name,
            version=ext_info.version,
            source=ExtensionSource.FEDERATION,
            source_ref=f"federation:{node_id}/{extension_id}",
            state=ExtensionState.INSTALLED,
            install_path=install_path,
            author=ext_info.author,
            description=ext_info.description,
            capabilities=ext_info.capabilities,
            tags=ext_info.tags,
            eu_cost=ext_info.eu_cost,
        )

        self._extensions[extension_id] = ext
        self._save_registry()

        # Activate if requested
        if auto_activate:
            await self.activate(extension_id)

        return InstallResult(
            success=True,
            extension=ext,
        )

    async def install_from_local(
        self,
        path: Path,
        auto_activate: bool = True,
    ) -> InstallResult:
        """
        Install extension from local path.

        Args:
            path: Local extension directory
            auto_activate: Whether to activate after install

        Returns:
            InstallResult
        """
        # Read manifest
        manifest_file = path / "manifest.json"
        if not manifest_file.exists():
            return InstallResult(success=False, error="No manifest.json found")

        with open(manifest_file) as f:
            manifest = json.load(f)

        extension_id = manifest.get("id")
        if not extension_id:
            return InstallResult(success=False, error="No extension ID in manifest")

        # Check if already installed
        if extension_id in self._extensions:
            return InstallResult(
                success=False,
                error=f"Extension already installed: {extension_id}",
            )

        # Copy to extensions directory
        install_path = self.extensions_dir / extension_id
        shutil.copytree(path, install_path)

        # Register
        ext = InstalledExtension(
            id=extension_id,
            name=manifest.get("name", extension_id),
            version=manifest.get("version", "0.0.1"),
            source=ExtensionSource.LOCAL,
            source_ref=f"local:{path}",
            state=ExtensionState.INSTALLED,
            install_path=install_path,
            author=manifest.get("author", ""),
            description=manifest.get("description", ""),
            capabilities=manifest.get("capabilities", []),
            tags=manifest.get("tags", []),
            eu_cost=manifest.get("eu_cost", 0.0),
        )

        self._extensions[extension_id] = ext
        self._save_registry()

        # Activate if requested
        if auto_activate:
            await self.activate(extension_id)

        return InstallResult(
            success=True,
            extension=ext,
        )

    # =====================================================================
    # Lifecycle: Update
    # =====================================================================

    async def update(self, extension_id: str) -> UpdateResult:
        """
        Update an installed extension.

        Args:
            extension_id: Extension to update

        Returns:
            UpdateResult
        """
        if extension_id not in self._extensions:
            return UpdateResult(success=False, error="Extension not installed")

        ext = self._extensions[extension_id]
        old_version = ext.version

        ext.state = ExtensionState.UPDATING

        try:
            if ext.source == ExtensionSource.MARKET:
                return await self._update_from_market(ext, old_version)
            elif ext.source == ExtensionSource.GIT:
                return await self._update_from_git(ext, old_version)
            elif ext.source == ExtensionSource.FEDERATION:
                return await self._update_from_federation(ext, old_version)
            else:
                return UpdateResult(success=False, error="Cannot update local extensions")

        except (AttributeError, OSError, RuntimeError, TypeError, ValueError) as e:
            ext.state = ExtensionState.ERROR
            ext.last_error = str(e)
            self._save_registry()
            return UpdateResult(success=False, error=str(e))

    async def _update_from_market(
        self, ext: InstalledExtension, old_version: str
    ) -> UpdateResult:
        """Update from market."""
        market = self._get_market_client()
        if not market:
            return UpdateResult(success=False, error="Market client not available")

        # Get latest version
        ext_info = market.get_extension(ext.id)
        if not ext_info:
            return UpdateResult(success=False, error="Extension not found in market")

        if ext_info.version == old_version:
            return UpdateResult(success=False, error="Already at latest version")

        # Download new version
        result = market.install(ext.id, ext.install_path)

        if not result.success:
            return UpdateResult(success=False, error=result.error)

        # Update record
        ext.version = ext_info.version
        ext.updated_at = time.time()
        ext.state = ExtensionState.INSTALLED
        self._save_registry()

        return UpdateResult(
            success=True,
            old_version=old_version,
            new_version=ext_info.version,
        )

    async def _update_from_git(
        self, ext: InstalledExtension, old_version: str
    ) -> UpdateResult:
        """Update from git."""
        git = self._get_git_integration()
        if not git:
            return UpdateResult(success=False, error="Git integration not available")

        result = git.sync(ext.id, auto_update=True)

        if not result.success:
            return UpdateResult(success=False, error=result.error)

        if not result.updated:
            return UpdateResult(success=False, error="Already up to date")

        # Update record
        ext.version = result.new_commit[:8] if result.new_commit else old_version
        ext.updated_at = time.time()
        ext.state = ExtensionState.INSTALLED
        self._save_registry()

        return UpdateResult(
            success=True,
            old_version=old_version,
            new_version=ext.version,
            changes=result.changes,
        )

    async def _update_from_federation(
        self, ext: InstalledExtension, old_version: str
    ) -> UpdateResult:
        """Update from federation."""
        # Parse source_ref to get node_id
        # Format: "federation:{node_id}/{extension_id}"
        parts = ext.source_ref.replace("federation:", "").split("/")
        if len(parts) != 2:
            return UpdateResult(success=False, error="Invalid source reference")

        node_id = parts[0]

        # Re-discover
        return await self.install_from_federation(node_id, ext.id)

    async def update_all(self) -> dict[str, UpdateResult]:
        """Update all extensions."""
        results = {}
        for ext_id in list(self._extensions.keys()):
            results[ext_id] = await self.update(ext_id)
        return results

    # =====================================================================
    # Lifecycle: Remove
    # =====================================================================

    async def remove(self, extension_id: str, keep_data: bool = False) -> bool:
        """
        Remove an installed extension.

        Args:
            extension_id: Extension to remove
            keep_data: Whether to keep extension data

        Returns:
            True if removed successfully
        """
        if extension_id not in self._extensions:
            return False

        ext = self._extensions[extension_id]
        ext.state = ExtensionState.REMOVING

        try:
            # Deactivate first
            if ext.state == ExtensionState.ACTIVE:
                await self.deactivate(extension_id)

            # Remove files
            if ext.install_path.exists() and not keep_data:
                shutil.rmtree(ext.install_path)

            # Remove from registry
            del self._extensions[extension_id]
            self._save_registry()

            return True

        except (AttributeError, KeyError, OSError, RuntimeError, TypeError, ValueError) as e:
            _log.exception("Remove failed: %s", e)
            ext.state = ExtensionState.ERROR
            ext.last_error = str(e)
            self._save_registry()
            return False

    # =====================================================================
    # Lifecycle: Activate/Deactivate
    # =====================================================================

    async def activate(self, extension_id: str) -> bool:
        """
        Activate an installed extension.

        Args:
            extension_id: Extension to activate

        Returns:
            True if activated successfully
        """
        if extension_id not in self._extensions:
            return False

        ext = self._extensions[extension_id]

        # Load with ExtensionLoader
        loader = self._get_extension_loader()
        if not loader:
            return False

        try:
            from organs.D_Execution.organs.extension_loader import ExtensionSource

            source = ExtensionSource(
                source_type="local",
                location=str(ext.install_path),
            )

            result = loader.load(source, use_sandbox=True)

            if result.success:
                ext.state = ExtensionState.ACTIVE
                ext.instance_id = (
                    result.extension.extension_id if result.extension is not None else None
                )
                self._save_registry()
                return True
            else:
                ext.state = ExtensionState.ERROR
                ext.last_error = result.error
                self._save_registry()
                return False

        except (AttributeError, ImportError, OSError, RuntimeError, TypeError, ValueError) as e:
            ext.state = ExtensionState.ERROR
            ext.last_error = str(e)
            self._save_registry()
            return False

    async def deactivate(self, extension_id: str) -> bool:
        """Deactivate an active extension."""
        if extension_id not in self._extensions:
            return False

        ext = self._extensions[extension_id]

        # TODO: Properly unload extension

        ext.state = ExtensionState.INSTALLED
        ext.instance_id = None
        self._save_registry()

        return True

    # =====================================================================
    # Query
    # =====================================================================

    def list_installed(self) -> list[InstalledExtension]:
        """List all installed extensions."""
        return list(self._extensions.values())

    def get(self, extension_id: str) -> InstalledExtension | None:
        """Get installed extension by ID."""
        return self._extensions.get(extension_id)

    def find_by_capability(self, capability: str) -> list[InstalledExtension]:
        """Find extensions by capability."""
        return [
            ext for ext in self._extensions.values()
            if capability in ext.capabilities
        ]

    def find_by_tag(self, tag: str) -> list[InstalledExtension]:
        """Find extensions by tag."""
        return [
            ext for ext in self._extensions.values()
            if tag in ext.tags
        ]

    # =====================================================================
    # EU Tracking
    # =====================================================================

    def record_eu_consumption(self, extension_id: str, eu_spent: float) -> None:
        """Record EU consumption for an extension."""
        if extension_id in self._extensions:
            self._extensions[extension_id].current_eu_spent += eu_spent
            self._extensions[extension_id].total_invocations += 1
            self._save_registry()

    def get_eu_stats(self, extension_id: str) -> dict[str, float] | None:
        """Get EU consumption stats for an extension."""
        ext = self._extensions.get(extension_id)
        if not ext:
            return None

        return {
            "current_eu_spent": ext.current_eu_spent,
            "total_invocations": ext.total_invocations,
            "avg_eu_per_invocation": (
                ext.current_eu_spent / ext.total_invocations
                if ext.total_invocations > 0 else 0
            ),
        }

    # =====================================================================
    # Monitoring
    # =====================================================================

    async def start_monitoring(self) -> None:
        """Start health monitoring."""
        if self._running:
            return

        self._running = True
        self._monitor_task = asyncio.create_task(self._monitor_loop())

    async def stop_monitoring(self) -> None:
        """Stop health monitoring."""
        self._running = False

        if self._monitor_task:
            self._monitor_task.cancel()
            try:
                await self._monitor_task
            except asyncio.CancelledError:
                pass

    async def _monitor_loop(self) -> None:
        """Health monitoring loop."""
        while self._running:
            try:
                # Check health of active extensions
                for ext in self._extensions.values():
                    if ext.state == ExtensionState.ACTIVE:
                        # TODO: Implement health check
                        pass

                await asyncio.sleep(60)

            except asyncio.CancelledError:
                break
            except (AttributeError, OSError, RuntimeError, TypeError, ValueError) as e:
                _log.error("Monitor loop error: %s", e)
                await asyncio.sleep(60)

    # =====================================================================
    # CLI Helpers
    # =====================================================================

    def to_cli_table(self) -> list[dict[str, Any]]:
        """Format extensions for CLI table display."""
        return [
            {
                "ID": ext.id,
                "Name": ext.name,
                "Version": ext.version,
                "Source": ext.source.value,
                "State": ext.state.value,
                "EU Cost": ext.eu_cost,
                "Invocations": ext.total_invocations,
            }
            for ext in self._extensions.values()
        ]


# Singleton
_extension_manager: ExtensionManager | None = None


def get_extension_manager() -> ExtensionManager:
    """Get singleton instance."""
    global _extension_manager
    if _extension_manager is None:
        _extension_manager = ExtensionManager()
    return _extension_manager
