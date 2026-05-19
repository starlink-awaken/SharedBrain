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
# Fitness Function Versioning ≡ Module
# 内涵 ≝ {Fitness, Function, Versioning}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, FitnessFunctionVersioning)}
# 功能 ⊢ {Fitness_Function, Function_Versioning, Versioning_Init}
# =============================================================================

# ---
# domain: D-Genesis
# layer: organ
# status: active
# ---

import logging
from dataclasses import dataclass

logger = logging.getLogger(__name__)

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError:
    class BaseMembrane:
        metadata_path = ""
        def __init__(self) -> None: pass
        def get_status(self) -> dict[str, str]: return {"status": "active"}
        def health_check(self) -> bool: return True


@dataclass
class FitnessFunction:
    func_id: str
    name: str
    version: str
    weights: dict
    description: str = ""
    deprecated: bool = False


class FitnessFunctionVersioning(BaseMembrane):
    """Version-controlled fitness function registry."""

    def __init__(self) -> None:
        super().__init__()
        self._functions: dict[str, FitnessFunction] = {}

    def register(self, func: FitnessFunction) -> None:
        self._functions[func.func_id] = func
        logger.info("Registered fitness function %s v%s", func.name, func.version)

    def get_current(self, name: str) -> FitnessFunction | None:
        candidates = [
            f for f in self._functions.values()
            if f.name == name and not f.deprecated
        ]
        if not candidates:
            return None
        candidates.sort(key=lambda f: f.version, reverse=True)
        return candidates[0]

    def get_version(self, name: str, version: str) -> FitnessFunction | None:
        for f in self._functions.values():
            if f.name == name and f.version == version:
                return f
        return None

    def deprecate(self, func_id: str) -> None:
        func = self._functions.get(func_id)
        if func is None:
            raise KeyError(f"Function {func_id} not found")
        func.deprecated = True
        logger.info("Deprecated fitness function %s", func_id)

    def list_versions(self, name: str) -> list[FitnessFunction]:
        return sorted(
            [f for f in self._functions.values() if f.name == name],
            key=lambda f: f.version,
        )

    def compare_versions(self, name: str, v1: str, v2: str) -> dict:
        f1 = self.get_version(name, v1)
        f2 = self.get_version(name, v2)
        if f1 is None or f2 is None:
            raise KeyError(f"Version not found for {name}")
        all_keys = set(f1.weights) | set(f2.weights)
        diffs: dict[str, dict] = {}
        for key in all_keys:
            w1 = f1.weights.get(key)
            w2 = f2.weights.get(key)
            if w1 != w2:
                diffs[key] = {"v1": w1, "v2": w2}
        return {"name": name, "v1": v1, "v2": v2, "differences": diffs}

    def evaluate(self, func_id: str, metrics: dict) -> float:
        func = self._functions.get(func_id)
        if func is None:
            raise KeyError(f"Function {func_id} not found")
        score = 0.0
        for key, weight in func.weights.items():
            if key in metrics:
                score += weight * metrics[key]
        return score

    def get_active_functions(self) -> list[FitnessFunction]:
        return [f for f in self._functions.values() if not f.deprecated]
