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
# Recursive Instantiator ≡ Module
# 内涵 ≝ {Recursive, Instantiator}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, RecursiveInstantiator)}
# 功能 ⊢ {Recursive_Instantiator, Init_Recursive, Validate_Instantiator}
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


class InstanceStatus(Enum):
    INITIALIZING = "initializing"
    RUNNING = "running"
    SUSPENDED = "suspended"
    TERMINATED = "terminated"


@dataclass
class DomainInstance:
    instance_id: str
    parent_id: str | None
    domain: str
    depth: int = 0
    status: InstanceStatus = InstanceStatus.INITIALIZING
    config: dict = field(default_factory=dict)
    children: list[str] = field(default_factory=list)
    created_at: float = field(default_factory=time.time)
    metadata: dict = field(default_factory=dict)


class RecursiveInstantiator:
    """Spawns child domain instances recursively, enabling fractal self-replication."""

    MAX_DEPTH = 5

    def __init__(self, root_id: str | None = None):
        self._root_id = root_id or f"root-{uuid.uuid4().hex[:8]}"
        self._instances: dict[str, DomainInstance] = {}
        self._lock = threading.Lock()
        # Register root
        root = DomainInstance(
            instance_id=self._root_id,
            parent_id=None,
            domain="root",
            depth=0,
            status=InstanceStatus.RUNNING,
        )
        self._instances[self._root_id] = root

    @property
    def root_id(self) -> str:
        return self._root_id

    def spawn(
        self, parent_id: str, domain: str, config: dict | None = None
    ) -> DomainInstance | None:
        """Spawn a child instance under parent. Returns None if max depth exceeded or parent invalid."""
        with self._lock:
            parent = self._instances.get(parent_id)
            if parent is None:
                return None
            if parent.status != InstanceStatus.RUNNING:
                return None
            if parent.depth >= self.MAX_DEPTH:
                return None
            child_id = f"{domain}-{uuid.uuid4().hex[:8]}"
            child = DomainInstance(
                instance_id=child_id,
                parent_id=parent_id,
                domain=domain,
                depth=parent.depth + 1,
                status=InstanceStatus.RUNNING,
                config=config or {},
            )
            self._instances[child_id] = child
            parent.children.append(child_id)
            return child

    def terminate(self, instance_id: str, recursive: bool = True) -> int:
        """Terminate an instance (and optionally its children). Returns count terminated."""
        with self._lock:
            return self._terminate_locked(instance_id, recursive)

    def _terminate_locked(self, instance_id: str, recursive: bool) -> int:
        inst = self._instances.get(instance_id)
        if inst is None or inst.status == InstanceStatus.TERMINATED:
            return 0
        count = 0
        if recursive:
            for child_id in list(inst.children):
                count += self._terminate_locked(child_id, recursive=True)
        inst.status = InstanceStatus.TERMINATED
        return count + 1

    def suspend(self, instance_id: str) -> bool:
        with self._lock:
            inst = self._instances.get(instance_id)
            if inst is None or inst.status != InstanceStatus.RUNNING:
                return False
            inst.status = InstanceStatus.SUSPENDED
            return True

    def resume(self, instance_id: str) -> bool:
        with self._lock:
            inst = self._instances.get(instance_id)
            if inst is None or inst.status != InstanceStatus.SUSPENDED:
                return False
            inst.status = InstanceStatus.RUNNING
            return True

    def get_instance(self, instance_id: str) -> DomainInstance | None:
        with self._lock:
            return self._instances.get(instance_id)

    def get_tree(self, root_id: str | None = None) -> dict:
        """Get the instance tree as a nested dict."""
        with self._lock:
            rid = root_id or self._root_id
            return self._build_tree(rid)

    def _build_tree(self, instance_id: str) -> dict:
        inst = self._instances.get(instance_id)
        if inst is None:
            return {}
        return {
            "id": inst.instance_id,
            "domain": inst.domain,
            "depth": inst.depth,
            "status": inst.status.value,
            "children": [self._build_tree(cid) for cid in inst.children],
        }

    def get_depth_stats(self) -> dict[int, int]:
        """Count instances at each depth level."""
        with self._lock:
            stats: dict[int, int] = {}
            for inst in self._instances.values():
                if inst.status != InstanceStatus.TERMINATED:
                    stats[inst.depth] = stats.get(inst.depth, 0) + 1
            return stats

    def count_active(self) -> int:
        with self._lock:
            return sum(1 for i in self._instances.values() if i.status == InstanceStatus.RUNNING)
