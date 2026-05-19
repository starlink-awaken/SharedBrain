from __future__ import annotations

"""
---
Type: Organ
Status: ACTIVE
Version: 0.0.1
Owner: '@Forge'
Layer: L3
Domain: D-Extension
Summary: 'BosPlugin base class — lifecycle contract for all B-OS plugins'
Tags: [plugin, base, lifecycle, ecosystem]
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# BosPlugin ≡ Module
# 内涵 ≝ {BosPlugin, PluginState}
# 外延 ≝ {e | e ∈ D-Extension ∧ extends(e, BosPlugin)}
# 功能 ⊢ {Define_Contract, Lifecycle_Management, Health_Reporting}
# =============================================================================
import logging
from enum import StrEnum
from typing import Any

logger = logging.getLogger(__name__)


try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ModuleNotFoundError, ImportError):

    class BaseMembrane:  # type: ignore[no-redef]
        """Minimal stub used when the nucleus is not present."""

        def __init__(self, metadata_path: str = "unknown") -> None:
            self.metadata_path = metadata_path
            self.organ_name = metadata_path.split("/")[-1].replace(".py", "")
            self.organ_id = "stub-id"
            self._status = "active"

        def initialize(self) -> None:
            self._status = "active"

        def shutdown(self) -> None:
            self._status = "inactive"

        def call(self, *a: object, **kw: object) -> dict[str, object]:
            return {}

        @property
        def status(self) -> str:
            return getattr(self, "_status", "inactive")

        @status.setter
        def status(self, v: str) -> None:
            self._status = v


class PluginState(StrEnum):
    """Lifecycle states for a BosPlugin."""

    REGISTERED = "registered"
    ACTIVE = "active"
    INACTIVE = "inactive"
    ERROR = "error"


class BosPlugin(BaseMembrane):
    """Base class for all B-OS plugins.

    Subclasses must set class-level attributes and may override the lifecycle
    methods.  Default implementations are no-ops so minimal plugins can be
    created quickly.

    Class Attributes:
        plugin_id:      Unique kebab-case identifier (e.g. ``greeting``).
        plugin_version: SemVer string (default ``"0.0.1"``).
        plugin_tags:    List of capability tags used for discovery.
        plugin_author:  Author name or contact (optional).
        plugin_description: Human-readable one-liner.
    """

    plugin_id: str = ""
    plugin_version: str = "0.0.1"
    plugin_tags: list[str] = []
    plugin_author: str = ""
    plugin_description: str = ""

    def __init__(self) -> None:
        super().__init__(metadata_path="organs/D-Extension/organs/plugin/plugin_base.py")
        self._state: PluginState = PluginState.INACTIVE
        self._config: dict[str, Any] = {}
        self._error: str | None = None

    # ------------------------------------------------------------------
    # Lifecycle
    # ------------------------------------------------------------------

    def configure(self, config: dict[str, Any]) -> None:
        """Inject runtime configuration before activation."""
        self._config = dict(config)

    def activate(self) -> bool:
        """Activate the plugin.

        Returns:
            ``True`` on success, ``False`` on failure.
        """
        try:
            self._on_activate()
            self._state = PluginState.ACTIVE
            self._error = None
            logger.debug("Plugin %s activated", self.plugin_id)
            return True
        except Exception as exc:  # noqa: BLE001
            self._state = PluginState.ERROR
            self._error = str(exc)
            logger.exception("Plugin %s failed to activate", self.plugin_id)
            return False

    def deactivate(self) -> bool:
        """Deactivate the plugin.

        Returns:
            ``True`` on success, ``False`` on failure.
        """
        try:
            self._on_deactivate()
            self._state = PluginState.INACTIVE
            self._error = None
            logger.debug("Plugin %s deactivated", self.plugin_id)
            return True
        except Exception as exc:  # noqa: BLE001
            self._state = PluginState.ERROR
            self._error = str(exc)
            logger.exception("Plugin %s failed to deactivate", self.plugin_id)
            return False

    # ------------------------------------------------------------------
    # Overridable hooks
    # ------------------------------------------------------------------

    def _on_activate(self) -> None:  # noqa: B027
        """Override in subclasses to perform activation work."""

    def _on_deactivate(self) -> None:  # noqa: B027
        """Override in subclasses to perform deactivation teardown."""

    # ------------------------------------------------------------------
    # Introspection
    # ------------------------------------------------------------------

    def health_check(self) -> dict[str, Any]:
        """Return a health report for this plugin.

        Returns a dict with at minimum:
        ``{"status": "ok"|"error", "plugin_id": str, "state": str}``
        """
        return {
            "status": "ok" if self._state != PluginState.ERROR else "error",
            "plugin_id": self.plugin_id,
            "state": self._state.value,
            "error": self._error,
        }

    def describe(self) -> dict[str, Any]:
        """Return full metadata about this plugin."""
        return {
            "plugin_id": self.plugin_id,
            "version": self.plugin_version,
            "tags": list(self.plugin_tags),
            "author": self.plugin_author,
            "description": self.plugin_description,
            "state": self._state.value,
        }

    # ------------------------------------------------------------------
    # Dunder helpers
    # ------------------------------------------------------------------

    @property
    def state(self) -> PluginState:
        """Current lifecycle state."""
        return self._state

    @property
    def is_active(self) -> bool:
        """``True`` when the plugin is in the ACTIVE state."""
        return self._state == PluginState.ACTIVE

    def __repr__(self) -> str:
        return f"<BosPlugin id={self.plugin_id!r} version={self.plugin_version!r} state={self._state.value}>"
