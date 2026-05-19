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
# Fractal Engine ≡ Engine
# 内涵 ≝ {Fractal, Engine}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, FractalEngine)}
# 功能 ⊢ {Fractal_Engine, Init_Fractal, Validate_Engine}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: nucleus
# status: active
# ---

import threading
import time
import uuid
from dataclasses import dataclass, field
from enum import Enum


class FractalScale(Enum):
    MICRO = "micro"  # Single agent / function
    MESO = "meso"  # Domain / organ level
    MACRO = "macro"  # System / organism level
    META = "meta"  # Federation / multi-organism


@dataclass
class FractalPattern:
    pattern_id: str
    name: str
    template: dict
    scale: FractalScale = FractalScale.MESO
    depth: int = 0
    parent_pattern: str | None = None
    children: list[str] = field(default_factory=list)
    created_at: float = field(default_factory=time.time)


@dataclass
class ReplicationResult:
    success: bool
    new_pattern_id: str = ""
    target_scale: str = ""
    adaptations: dict = field(default_factory=dict)
    errors: list[str] = field(default_factory=list)


class FractalEngine:
    """Enables self-similar pattern replication across different scales."""

    MAX_REPLICATION_DEPTH = 4

    def __init__(self):
        self._patterns: dict[str, FractalPattern] = {}
        self._lock = threading.Lock()

    def register_pattern(
        self, name: str, template: dict, scale: FractalScale = FractalScale.MESO
    ) -> FractalPattern:
        with self._lock:
            pid = f"fp-{uuid.uuid4().hex[:8]}"
            pattern = FractalPattern(
                pattern_id=pid,
                name=name,
                template=template,
                scale=scale,
            )
            self._patterns[pid] = pattern
            return pattern

    def get_pattern(self, pattern_id: str) -> FractalPattern | None:
        with self._lock:
            return self._patterns.get(pattern_id)

    def replicate(
        self,
        source_id: str,
        target_scale: FractalScale,
        adaptations: dict | None = None,
    ) -> ReplicationResult:
        """Replicate a pattern at a different scale with adaptations."""
        with self._lock:
            source = self._patterns.get(source_id)
            if source is None:
                return ReplicationResult(success=False, errors=["Source pattern not found"])
            if source.depth >= self.MAX_REPLICATION_DEPTH:
                return ReplicationResult(success=False, errors=["Max replication depth exceeded"])

            new_id = f"fp-{uuid.uuid4().hex[:8]}"
            new_template = dict(source.template)
            if adaptations:
                new_template.update(adaptations)

            child = FractalPattern(
                pattern_id=new_id,
                name=f"{source.name}@{target_scale.value}",
                template=new_template,
                scale=target_scale,
                depth=source.depth + 1,
                parent_pattern=source_id,
            )
            self._patterns[new_id] = child
            source.children.append(new_id)

            return ReplicationResult(
                success=True,
                new_pattern_id=new_id,
                target_scale=target_scale.value,
                adaptations=adaptations or {},
            )

    def scale_transform(self, pattern_id: str, direction: str = "up") -> ReplicationResult:
        """Transform a pattern one scale level up or down."""
        with self._lock:
            source = self._patterns.get(pattern_id)
            if source is None:
                return ReplicationResult(success=False, errors=["Pattern not found"])

        scales = list(FractalScale)
        current_idx = scales.index(source.scale)
        if direction == "up" and current_idx < len(scales) - 1:
            target = scales[current_idx + 1]
        elif direction == "down" and current_idx > 0:
            target = scales[current_idx - 1]
        else:
            return ReplicationResult(
                success=False, errors=[f"Cannot scale {direction} from {source.scale.value}"]
            )

        return self.replicate(source.pattern_id, target)

    def get_lineage(self, pattern_id: str) -> list[str]:
        """Get ancestor chain from root to this pattern."""
        lineage = []
        current = pattern_id
        visited = set()
        with self._lock:
            while current and current not in visited:
                visited.add(current)
                lineage.append(current)
                pat = self._patterns.get(current)
                if pat is None:
                    break
                current = pat.parent_pattern
        lineage.reverse()
        return lineage

    def get_descendants(self, pattern_id: str) -> list[str]:
        """Get all descendant pattern IDs."""
        with self._lock:
            result = []
            self._collect_descendants(pattern_id, result)
            return result

    def _collect_descendants(self, pid: str, result: list[str]) -> None:
        pat = self._patterns.get(pid)
        if pat is None:
            return
        for child_id in pat.children:
            result.append(child_id)
            self._collect_descendants(child_id, result)

    def count_by_scale(self) -> dict[str, int]:
        with self._lock:
            counts: dict[str, int] = {}
            for p in self._patterns.values():
                s = p.scale.value
                counts[s] = counts.get(s, 0) + 1
            return counts

    def list_patterns(self) -> list[FractalPattern]:
        with self._lock:
            return list(self._patterns.values())
