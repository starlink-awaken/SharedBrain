from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Synapse Hot Reload ≡ Module
# 内涵 ≝ {Synapse, Hot, Reload}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, SynapseHotReload)}
# 功能 ⊢ {Synapse_Hot, Hot_Reload, Reload_Init}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: microkernel
# status: active
# ---

import logging
import time
from dataclasses import dataclass, field

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError as exc:
    raise RuntimeError(
        "SynapseHotReload requires BaseMembrane; refusing to degrade silently "
        "to an in-module stub."
    ) from exc


logger = logging.getLogger(__name__)


@dataclass
class ReloadableModule:
    module_id: str
    version: str
    path: str
    loaded_at: float = field(default_factory=time.time)
    config: dict = field(default_factory=dict)


@dataclass
class ReloadResult:
    module_id: str
    success: bool
    old_version: str
    new_version: str
    error: str | None = None


class SynapseHotReload(BaseMembrane):
    """Manages hot-reloading of synapse modules with version history and rollback."""

    def __init__(self, metadata_path: str = "synapse_hot_reload") -> None:
        super().__init__(metadata_path=metadata_path)
        self._modules: dict[str, ReloadableModule] = {}
        self._history: dict[str, list[dict]] = {}

    def register_module(self, mod: ReloadableModule) -> None:
        self._modules[mod.module_id] = mod
        self._history.setdefault(mod.module_id, []).append(
            {
                "version": mod.version,
                "config": dict(mod.config),
                "timestamp": mod.loaded_at,
                "action": "register",
            }
        )
        logger.info("Registered module %s v%s", mod.module_id, mod.version)

    def reload(
        self,
        module_id: str,
        new_version: str,
        new_config: dict | None = None,
    ) -> ReloadResult:
        if module_id not in self._modules:
            return ReloadResult(
                module_id=module_id,
                success=False,
                old_version="",
                new_version=new_version,
                error=f"Module {module_id!r} not registered",
            )

        mod = self._modules[module_id]
        old_version = mod.version

        mod.version = new_version
        mod.loaded_at = time.time()
        if new_config is not None:
            mod.config = dict(new_config)

        self._history[module_id].append(
            {
                "version": new_version,
                "config": dict(mod.config),
                "timestamp": mod.loaded_at,
                "action": "reload",
            }
        )
        logger.info("Reloaded module %s: %s → %s", module_id, old_version, new_version)
        return ReloadResult(
            module_id=module_id,
            success=True,
            old_version=old_version,
            new_version=new_version,
        )

    def rollback(self, module_id: str) -> ReloadResult:
        if module_id not in self._modules:
            return ReloadResult(
                module_id=module_id,
                success=False,
                old_version="",
                new_version="",
                error=f"Module {module_id!r} not registered",
            )

        history = self._history.get(module_id, [])
        if len(history) < 2:
            return ReloadResult(
                module_id=module_id,
                success=False,
                old_version=self._modules[module_id].version,
                new_version="",
                error="No previous version to rollback to",
            )

        mod = self._modules[module_id]
        old_version = mod.version
        previous = history[-2]

        mod.version = previous["version"]
        mod.config = dict(previous["config"])
        mod.loaded_at = time.time()

        self._history[module_id].append(
            {
                "version": mod.version,
                "config": dict(mod.config),
                "timestamp": mod.loaded_at,
                "action": "rollback",
            }
        )
        logger.info("Rolled back module %s: %s → %s", module_id, old_version, mod.version)
        return ReloadResult(
            module_id=module_id,
            success=True,
            old_version=old_version,
            new_version=mod.version,
        )

    def get_version(self, module_id: str) -> str:
        if module_id not in self._modules:
            raise KeyError(f"Module {module_id!r} not registered")
        return self._modules[module_id].version

    def get_history(self, module_id: str) -> list[dict]:
        if module_id not in self._modules:
            raise KeyError(f"Module {module_id!r} not registered")
        return list(self._history.get(module_id, []))

    def is_healthy(self, module_id: str) -> bool:
        return module_id in self._modules

    def list_modules(self) -> list[ReloadableModule]:
        return list(self._modules.values())
