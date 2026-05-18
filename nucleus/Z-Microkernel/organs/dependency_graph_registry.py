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
# Dependency Graph Registry ≡ Module
# 内涵 ≝ {Dependency, Graph, Registry}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, DependencyGraphRegistry)}
# 功能 ⊢ {Dependency_Graph, Graph_Registry, Registry_Init}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: microkernel
# status: active
# ---

import logging
from collections import deque
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)

WHITE, GRAY, BLACK = 0, 1, 2


@dataclass
class DependencyNode:
    module_name: str
    layer: str
    domain: str
    dependencies: list[str] = field(default_factory=list)


class DependencyGraphRegistry:
    def __init__(self) -> None:
        self._nodes: dict[str, DependencyNode] = {}

    def register_module(self, node: DependencyNode) -> None:
        self._nodes[node.module_name] = node
        logger.info("Registered module: %s (layer=%s, domain=%s)", node.module_name, node.layer, node.domain)

    def get_dependencies(self, module_name: str) -> list[str]:
        node = self._nodes.get(module_name)
        if node is None:
            return []
        return list(node.dependencies)

    def get_transitive_dependencies(self, module_name: str) -> set[str]:
        if module_name not in self._nodes:
            return set()
        result: set[str] = set()
        queue = deque(self._nodes[module_name].dependencies)
        while queue:
            dep = queue.popleft()
            if dep in result:
                continue
            result.add(dep)
            dep_node = self._nodes.get(dep)
            if dep_node is not None:
                for sub in dep_node.dependencies:
                    if sub not in result:
                        queue.append(sub)
        return result

    def detect_cycles(self) -> list[list[str]]:
        color: dict[str, int] = dict.fromkeys(self._nodes, WHITE)
        parent: dict[str, str | None] = dict.fromkeys(self._nodes)
        cycles: list[list[str]] = []

        def _dfs(u: str) -> None:
            color[u] = GRAY
            node = self._nodes.get(u)
            if node is None:
                color[u] = BLACK
                return
            for v in node.dependencies:
                if v not in color:
                    continue
                if color[v] == WHITE:
                    parent[v] = u
                    _dfs(v)
                elif color[v] == GRAY:
                    cycle: list[str] = [v]
                    cur = u
                    while cur != v:
                        cycle.append(cur)
                        cur = parent[cur]  # type: ignore[assignment]
                    cycle.append(v)
                    cycle.reverse()
                    cycles.append(cycle)
            color[u] = BLACK

        for name in self._nodes:
            if color[name] == WHITE:
                _dfs(name)
        return cycles

    def get_dependency_depth(self, module_name: str) -> int:
        if module_name not in self._nodes:
            return -1
        memo: dict[str, int] = {}

        def _depth(name: str, visiting: set[str]) -> int:
            if name in memo:
                return memo[name]
            node = self._nodes.get(name)
            if node is None or not node.dependencies:
                memo[name] = 0
                return 0
            max_d = 0
            for dep in node.dependencies:
                if dep in visiting:
                    continue
                visiting.add(dep)
                max_d = max(max_d, 1 + _depth(dep, visiting))
                visiting.discard(dep)
            memo[name] = max_d
            return max_d

        return _depth(module_name, {module_name})

    def get_dependents(self, module_name: str) -> list[str]:
        dependents = [
            name
            for name, node in self._nodes.items()
            if module_name in node.dependencies
        ]
        return sorted(dependents)

    def validate_layer_rules(self, layer_order: list[str]) -> list[str]:
        layer_index = {layer: i for i, layer in enumerate(layer_order)}
        violations: list[str] = []
        for name, node in self._nodes.items():
            src_idx = layer_index.get(node.layer)
            if src_idx is None:
                continue
            for dep_name in node.dependencies:
                dep_node = self._nodes.get(dep_name)
                if dep_node is None:
                    continue
                dep_idx = layer_index.get(dep_node.layer)
                if dep_idx is None:
                    continue
                if dep_idx < src_idx:
                    violations.append(
                        f"{name} ({node.layer}) depends on {dep_name} ({dep_node.layer}) - violates layer order"
                    )
        return violations

    def get_bottlenecks(self, threshold: int = 5) -> list[str]:
        dependent_count: dict[str, int] = {}
        for node in self._nodes.values():
            for dep in node.dependencies:
                dependent_count[dep] = dependent_count.get(dep, 0) + 1
        return sorted(name for name, count in dependent_count.items() if count >= threshold)
