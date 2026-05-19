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
# Extension State Reader ≡ Module
# 内涵 ≝ {Extension, State, Reader}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, ExtensionStateReader)}
# 功能 ⊢ {Extension_State, State_Reader, Reader_Init}
# =============================================================================

# ---
# domain: D-Extension
# layer: organ
# status: active
# ---

from collections.abc import Callable
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from organs.D_Extension.organs.core.extension_manager import InstalledExtension


class ExtensionStateReader:
    """Read/query/accounting facade over the installed extensions map."""

    def __init__(
        self,
        extensions: dict[str, InstalledExtension],
        save_registry: Callable[[], None],
    ) -> None:
        self._extensions = extensions
        self._save_registry = save_registry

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
