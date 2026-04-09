"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L3
Domain: D-Extension
Summary: 'Unified Extension Interface - Bridges BosPlugin and ISynapseWorker'
Tags: [extension, interface, bridge, plugin, worker]
Authority: organs/D-Extension/AGENTS.md
---
"""

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# D_Execution_Component ≡ Unified_Extension
# 内涵 ≝ {BosPlugin, ISynapseWorker, Extension_Lifecycle}
# 外延 ≝ {e | e ∈ D-Extension ∧ extends(e, UnifiedExtension)}
# 功能 ⊢ {Unified_Lifecycle, Cross_Domain_Communication, Capability_Registration}
# =============================================================================
import logging
from abc import abstractmethod
from dataclasses import dataclass, field
from typing import Any

# Import ISynapseWorker from nucleus (L2 interface)
from nucleus.Z_Spore.interfaces.node_registration_view import NodeRegistrationView
from nucleus.Z_Spore.interfaces.synapse import (
    AgentCard,
    ISynapseWorker,
    MessageEnvelope,
    Receipt,
)

# Import BosPlugin base from the local D-Extension plugin layer
from organs.D_Extension.organs.plugin.plugin_base import BosPlugin

_log = logging.getLogger(__name__)


@dataclass
class ExtensionManifest:
    """Manifest describing an extension's capabilities and requirements."""

    extension_id: str
    version: str
    name: str
    description: str
    author: str

    # Capabilities
    capabilities: list[str]
    cost_class: str = "medium"  # 'low', 'medium', 'high'
    mode: str = "active"  # 'active', 'passive'

    # Resource requirements
    max_eu_budget: float = 100.0
    requires_network: bool = False

    # BOS-URI endpoint for external access
    endpoint: str = ""
    owner_id: str = ""
    parent_node_id: str = ""
    hive_id: str = ""
    run_mode: str = "collective"
    risk_tier: str = "standard"
    governance_scope: str = ""
    sovereignty_level: str = ""
    tool_permissions: list[str] = field(default_factory=list)
    memory_mounts: list[str] = field(default_factory=list)
    control_plane: str = ""
    controller_session_id: str = ""
    controller_node_id: str = ""
    template_id: str = ""
    template_version: str = ""
    source_type: str = "extension_manifest"
    status: str = "active"

    @property
    def registration_metadata(self) -> dict[str, Any]:
        """Return the normalized governance registration view for catalog use."""
        return {
            "owner_id": self.owner_id,
            "parent_node_id": self.parent_node_id,
            "hive_id": self.hive_id,
            "run_mode": self.run_mode,
            "risk_tier": self.risk_tier,
            "governance_scope": self.governance_scope,
            "sovereignty_level": self.sovereignty_level,
            "tool_permissions": list(self.tool_permissions),
            "memory_mounts": list(self.memory_mounts),
            "control_plane": self.control_plane,
            "controller_session_id": self.controller_session_id,
            "controller_node_id": self.controller_node_id,
            "template_id": self.template_id,
            "template_version": self.template_version,
            "source_type": self.source_type,
            "status": self.status,
        }

    def to_node_registration_view(self) -> NodeRegistrationView:
        """Project the manifest into the normalized node-registration surface."""
        return NodeRegistrationView(
            node_id=self.extension_id,
            role_id=self.extension_id,
            owner_id=self.owner_id,
            parent_node_id=self.parent_node_id,
            hive_id=self.hive_id,
            run_mode=self.run_mode,
            risk_tier=self.risk_tier,
            governance_scope=self.governance_scope,
            sovereignty_level=self.sovereignty_level,
            tool_permissions=list(self.tool_permissions),
            memory_mounts=list(self.memory_mounts),
            control_plane=self.control_plane,
            controller_session_id=self.controller_session_id,
            controller_node_id=self.controller_node_id,
            template_id=self.template_id,
            template_version=self.template_version or self.version,
            source_type=self.source_type,
            status=self.status,
        )


class UnifiedExtension(BosPlugin, ISynapseWorker):
    """
    Unified Extension Interface - Bridges Plugin and Worker paradigms.

    Architecture Compliance:
    - Located in D-Extension (L3) ✅
    - Inherits BosPlugin (L3 lifecycle) ✅
    - Implements ISynapseWorker (L2 interface) ✅
    - Communicates via BOS-URI (no direct D-* imports) ✅

    This class unifies the previously separate Plugin and Worker concepts:
    - Plugin: Lifecycle management (activate/deactivate/configure)
    - Worker: Communication contract (describe/accept/heartbeat)
    - Extension: Unified registration and discovery

    Usage:
        class MyExtension(UnifiedExtension):
            extension_id = "my-extension"
            extension_version = "1.0.0"
            extension_tags = ["text_processing", "analysis"]

            def handle_task(self, envelope: MessageEnvelope) -> dict:
                # Implement task handling
                return {"status": "SUCCESS", "result": "..."}
    """

    # Class-level metadata (override in subclasses)
    extension_id: str = ""
    extension_version: str = "0.0.1"
    extension_tags: list[str] = []
    extension_author: str = ""
    extension_description: str = ""
    collective_owner_id: str = ""
    collective_parent_node_id: str = ""
    collective_hive_id: str = ""
    collective_risk_tier: str = "standard"
    collective_governance_scope: str = ""
    collective_sovereignty_level: str = ""
    collective_tool_permissions: list[str] = []
    collective_memory_mounts: list[str] = []

    def __init__(self):
        # Initialize BosPlugin base
        BosPlugin.__init__(self)

        # Extension-specific initialization
        self._current_load: float = 0.0
        self._max_concurrency: int = 1
        self._active_tasks: int = 0
        self._config: dict[str, Any] = {}

        # BOS-URI communication helpers (lazy loaded)
        self._uri_router: Any | None = None
        self._catalog: Any | None = None

    # =========================================================================
    # BosPlugin Lifecycle (from plugin_base.py)
    # =========================================================================

    def _on_activate(self) -> None:
        """
        Called when extension is activated.
        Subclasses should override on_activate() instead.
        """
        # Register with DomainCapabilityCatalog
        self._register_with_catalog()

        # Call subclass hook
        self.on_activate()

    def _on_deactivate(self) -> None:
        """
        Called when extension is deactivated.
        Subclasses should override on_deactivate() instead.
        """
        # Unregister from catalog
        self._unregister_from_catalog()

        # Call subclass hook
        self.on_deactivate()

    def on_activate(self) -> None:
        """
        Lifecycle hook - called when extension is activated.
        Override in subclasses for custom activation logic.
        """
        pass

    def on_deactivate(self) -> None:
        """
        Lifecycle hook - called when extension is deactivated.
        Override in subclasses for custom deactivation logic.
        """
        pass

    def on_install(self, context: InstallContext) -> None:
        """
        Lifecycle hook - called when extension is installed.
        Override in subclasses for installation logic.
        """
        pass

    def on_uninstall(self) -> None:
        """
        Lifecycle hook - called when extension is uninstalled.
        Override in subclasses for cleanup logic.
        """
        pass

    # =========================================================================
    # ISynapseWorker Contract (from nucleus/interfaces/synapse.py)
    # =========================================================================

    def describe(self) -> AgentCard:
        """
        Return AgentCard describing this extension's capabilities.

        Part of ISynapseWorker contract.
        """
        return AgentCard(
            capabilities=self.extension_tags,
            cost_class=self._get_cost_class(),
            mode=self._get_mode(),
            max_eu_budget=self._config.get("max_eu_budget", 100.0),
        )

    def accept(self, envelope: MessageEnvelope) -> Receipt:
        """
        Accept a task envelope and return a Receipt.

        Part of ISynapseWorker contract.
        Validates EU budget and task suitability.
        """
        # Check if we can accept more tasks
        if self._active_tasks >= self._max_concurrency:
            return Receipt(
                envelope_id=envelope.id,
                status="REJECTED",
                reason="Max concurrency reached",
            )

        # Validate EU budget
        eu_budget = envelope.eu_budget
        max_budget = self._config.get("max_eu_budget", 100.0)

        if eu_budget > max_budget:
            return Receipt(
                envelope_id=envelope.id,
                status="REJECTED",
                reason=f"EU budget {eu_budget} exceeds max {max_budget}",
            )

        # Accept the task
        return Receipt(
            envelope_id=envelope.id,
            status="ACCEPTED",
            estimated_eu=self._estimate_eu_cost(envelope),
        )

    def heartbeat(self) -> dict[str, Any]:
        """
        Return health status and load metrics.

        Part of ISynapseWorker contract.
        """
        return {
            "status": "healthy" if self.is_active else "offline",
            "current_load": float(self._current_load),
            "active_tasks": self._active_tasks,
            "extension_id": self.extension_id,
            "version": self.extension_version,
        }

    async def execute(self, envelope: MessageEnvelope) -> MessageEnvelope:
        """
        Execute a task asynchronously.

        Optional async counterpart to accept().
        """
        from nucleus.Z_Spore.interfaces.synapse import MessageEnvelope as ME

        self._active_tasks += 1
        self._current_load = self._active_tasks / self._max_concurrency

        try:
            result = await self._handle_task_async(envelope)

            return ME(
                id=envelope.id,
                source=self.extension_id,
                target=envelope.source,
                type="RESULT",
                payload=result,
                eu_budget=envelope.eu_budget,
            )
        except (AttributeError, OSError, RuntimeError, TypeError, ValueError) as e:
            _log.exception("Task execution failed: %s", e)
            return ME(
                id=envelope.id,
                source=self.extension_id,
                target=envelope.source,
                type="ERROR",
                payload={"error": str(e), "error_type": type(e).__name__},
                eu_budget=envelope.eu_budget,
            )
        finally:
            self._active_tasks -= 1
            self._current_load = self._active_tasks / self._max_concurrency

    # =========================================================================
    # Extension Interface (new unified methods)
    # =========================================================================

    @abstractmethod
    def handle_task(self, envelope: MessageEnvelope) -> dict[str, Any]:
        """
        Main task handling method - subclasses MUST implement.

        Args:
            envelope: MessageEnvelope containing the task

        Returns:
            Result dictionary with at least {"status": "SUCCESS" | "FAILED", ...}
        """
        raise NotImplementedError(
            f"{self.__class__.__name__}.handle_task() must be implemented"
        )

    async def _handle_task_async(self, envelope: MessageEnvelope) -> dict[str, Any]:
        """
        Async wrapper for handle_task().
        Subclasses can override for native async implementation.
        """
        import asyncio

        # Run synchronous handle_task in thread pool
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self.handle_task, envelope)

    def get_manifest(self) -> ExtensionManifest:
        """Return the extension's manifest."""
        return ExtensionManifest(
            extension_id=self.extension_id,
            version=self.extension_version,
            name=self.extension_id,
            description=self.extension_description,
            author=self.extension_author,
            capabilities=self.extension_tags,
            cost_class=self._get_cost_class(),
            mode=self._get_mode(),
            max_eu_budget=self._config.get("max_eu_budget", 100.0),
            requires_network=self._config.get("requires_network", False),
            endpoint=f"bos://execution/extension/{self.extension_id}",
            owner_id=self._config.get("owner_id", self.collective_owner_id),
            parent_node_id=self._config.get(
                "parent_node_id",
                self.collective_parent_node_id,
            ),
            hive_id=self._config.get("hive_id", self.collective_hive_id),
            run_mode=self._config.get("run_mode", "collective"),
            risk_tier=self._config.get("risk_tier", self.collective_risk_tier),
            governance_scope=self._config.get(
                "governance_scope",
                self.collective_governance_scope,
            ),
            sovereignty_level=self._config.get(
                "sovereignty_level",
                self.collective_sovereignty_level,
            ),
            tool_permissions=self._config.get(
                "tool_permissions",
                list(self.collective_tool_permissions),
            ),
            memory_mounts=self._config.get(
                "memory_mounts",
                list(self.collective_memory_mounts),
            ),
            control_plane=self._config.get("control_plane", ""),
            controller_session_id=self._config.get("controller_session_id", ""),
            controller_node_id=self._config.get("controller_node_id", ""),
            template_id=self._config.get("template_id", self.extension_id),
            template_version=self._config.get("template_version", self.extension_version),
            source_type=self._config.get("source_type", "unified_extension"),
            status=self._config.get("status", "active"),
        )

    def call_domain(self, domain: str, action: str, payload: dict) -> dict:
        """
        Call another domain via BOS-URI.

        This is the ONLY allowed way for extensions to communicate with other domains.
        Direct imports are prohibited.

        Args:
            domain: Target domain (e.g., "memory", "economy")
            action: Action to perform
            payload: Action payload

        Returns:
            Response from target domain
        """
        uri = f"bos://{domain}/{action}"
        return self._call_uri(uri, payload)

    # =========================================================================
    # Private Helper Methods
    # =========================================================================

    def _get_cost_class(self) -> str:
        """Determine cost class from configuration."""
        return self._config.get("cost_class", "medium")

    def _get_mode(self) -> str:
        """Determine operation mode from configuration."""
        return self._config.get("mode", "active")

    def _estimate_eu_cost(self, envelope: MessageEnvelope) -> float:
        """Estimate EU cost for a task."""
        base_cost = self._config.get("eu_cost_per_call", 0.1)

        # Adjust based on payload complexity
        payload_size = len(str(envelope.payload))
        if payload_size > 10000:
            base_cost *= 2.0
        elif payload_size > 1000:
            base_cost *= 1.5

        return base_cost

    def _register_with_catalog(self) -> None:
        """Register this extension with DomainCapabilityCatalog."""
        try:
            from nucleus.Z_Microkernel.organs.domain_capability_catalog import (
                get_capability_catalog,
            )

            catalog = get_capability_catalog()
            manifest = self.get_manifest()
            catalog.register_manifest(
                manifest,
                domain="D-Execution",
                extension_type="unified_extension",
                metadata={
                    "version": manifest.version,
                    "author": manifest.author,
                    "description": manifest.description,
                    "cost_class": manifest.cost_class,
                    "mode": manifest.mode,
                },
            )

            _log.debug(
                "Registered extension %s with catalog", manifest.extension_id
            )
        except (ImportError, AttributeError, OSError, RuntimeError, TypeError, ValueError) as e:
            _log.error("Failed to register with catalog: %s", e)

    def _unregister_from_catalog(self) -> None:
        """Unregister this extension from DomainCapabilityCatalog."""
        try:
            from nucleus.Z_Microkernel.organs.domain_capability_catalog import (
                get_capability_catalog,
            )

            catalog = get_capability_catalog()
            catalog.unregister_extension(self.extension_id)

            _log.debug(
                "Unregistered extension %s from catalog", self.extension_id
            )
        except (ImportError, AttributeError, OSError, RuntimeError, TypeError, ValueError) as e:
            _log.error("Failed to unregister from catalog: %s", e)

    def _call_uri(self, uri: str, payload: dict) -> dict:
        """Execute a BOS-URI call."""
        try:
            from nucleus.Z_Microkernel.organs.uri_router import URIRouter

            router = URIRouter()
            return router.call(uri, payload)
        except (ImportError, AttributeError, OSError, RuntimeError, TypeError, ValueError) as e:
            _log.error("BOS-URI call failed: %s", e)
            return {"status": "error", "error": str(e)}


@dataclass
class InstallContext:
    """Context provided during extension installation."""

    install_path: str
    config_path: str
    system_version: str
    user_preferences: dict[str, Any]
