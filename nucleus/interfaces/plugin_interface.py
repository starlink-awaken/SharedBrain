"""
---
Type: Interface
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Layer: nucleus/interfaces
Summary: SynapsePlugin ABC — the interface contract all plugins must implement.
Tags:
  - plugin
  - abc
  - extensibility
  - m5
Authority: nucleus/Z-Core/L2-Law/plugin-spec.md
---
"""

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# PluginInterface ≡ Module
# 内涵 ≝ {PluginMetadata, SynapsePlugin}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, SynapsePlugin)}
# 功能 ⊢ {Define_Contract, Enforce_ABC, Carry_Metadata}
# =============================================================================


from abc import ABC, abstractmethod
from dataclasses import dataclass, field


@dataclass
class PluginMetadata:
    """Declarative metadata for a SynapsePlugin.

    Attributes:
        name: Unique kebab-case identifier (e.g. ``web-search``).
        version: Semver string (e.g. ``1.0.0``).
        description: Human-readable one-liner.
        author: Plugin author name or contact.
        capabilities: Capability identifiers this plugin exposes.
        eu_cost_per_call: EU units charged per ``execute()`` invocation.
        requires_network: Declares whether the plugin needs network access.
    """

    name: str
    version: str
    description: str
    author: str = ""
    capabilities: list[str] = field(default_factory=list)
    eu_cost_per_call: float = 0.1
    requires_network: bool = False


class SynapsePlugin(ABC):
    """Base class for all B-OS plugins.

    Subclasses must implement:
    - :attr:`metadata` — return a :class:`PluginMetadata` instance
    - :meth:`init` — one-time initialisation with config dict
    - :meth:`execute` — main per-task entry point

    Optionally override:
    - :meth:`cleanup` — graceful teardown on unload
    """

    # ------------------------------------------------------------------
    # Abstract interface
    # ------------------------------------------------------------------

    @property
    @abstractmethod
    def metadata(self) -> PluginMetadata:
        """Return plugin metadata.  Must be a :class:`PluginMetadata` instance."""
        ...

    @abstractmethod
    async def init(self, config: dict) -> None:
        """Initialize plugin with *config*.  Called once on load.

        Args:
            config: Arbitrary configuration dict supplied by the loader.
        """
        ...

    @abstractmethod
    async def execute(self, task: dict) -> dict:
        """Execute plugin task.  Returns a result dict.

        Args:
            task: ``{task_id, action, payload, worker_context}``

        Returns:
            ``{success: bool, output: Any, error: str | None, eu_consumed: float}``
        """
        ...

    # ------------------------------------------------------------------
    # Optional hooks
    # ------------------------------------------------------------------

    async def cleanup(self) -> None:  # noqa: B027
        """Optional cleanup called on unload.  Default is a no-op."""

    # ------------------------------------------------------------------
    # Dunder helpers
    # ------------------------------------------------------------------

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__} {self.metadata.name}@{self.metadata.version}>"
