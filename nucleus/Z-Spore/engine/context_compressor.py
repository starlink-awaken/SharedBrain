# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Z_Spore_Component ≡ System_Core
# 内涵 ≝ {Bootstrap, Genesis, DNA_Management}
# 外延 ≝ {c | c ∈ Z-Spore ∧ essential(c, System)}
# 功能 ⊢ {InitializeSystem, ManageDNA, BootstrapArchitecture}
# =============================================================================

"""
---
Type: Engine
Status: ALPHA
Version: 1.0.0
Owner: '@Architect'
Authority: Z-Spore/dna/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
Constraint: "[!!] CONTEXT_COMPRESSION_STRICT"
Summary: '上下文压缩器 (ContextCompressor)：负责将大型全息图谱压缩为极简的语义上下文。'
---
"""
import json
from typing import Any
import logging

_log = logging.getLogger(__name__)

class ContextCompressor:
    """上下文压缩引擎 - 将全息图谱转化为高密度的智力插管"""



class ContextCompressor:
    """上下文压缩引擎 - 将全息图谱转化为高密度的智力插管"""

    def __init__(
        self, graph: dict[str, Any] = None, graph_path: str = "support/docs/full_system.hifi.json"
    ):
        if graph:
            self.graph = graph
        else:
            try:
                with open(graph_path, encoding="utf-8") as f:
                    self.graph = json.load(f)
            except Exception as e:
                _log.info("⚠️ [Compressor] Failed to load graph: {e}")
                self.graph = {"nodes": {}, "edges": []}

    def compress(self, seed_node_ids: list[str], depth: int = 0) -> str:
        """
        根据初始节点进行扩展并压缩输出。

        Args:
            seed_node_ids: 起始节点 ID 列表
            depth: 关联扩展深度

        Returns:
            压缩后的文本上下文
        """
        selected_nodes = self._expand_selection(seed_node_ids, depth)

        lines = ["HIFI_CONTEXT_START"]
        for nid in selected_nodes:
            node = self.graph["nodes"].get(nid)
            if not node:
                continue

            # 极简压缩格式: (ID)[Type]: Name | Summary
            line = f"({nid})[{node.get('type', 'Unknown')}]: {node.get('name')} | {node.get('summary', '')}"
            lines.append(line)

        lines.append("HIFI_CONTEXT_END")
        return "\n".join(lines)

    def _expand_selection(self, seeds: list[str], depth: int) -> set[str]:
        """执行图谱遍历以扩展节点选择。

        Args:
            seeds: 起始节点 ID 列表。
            depth: 遍历深度。

        Returns:
            扩展后的节点 ID 集合。
        """
        selection = set(seeds)
        if depth <= 0:
            return selection

        current_frontier = set(seeds)
        for _ in range(depth):
            next_frontier = set()
            for edge in self.graph.get("edges", []):
                source = edge.get("source")
                target = edge.get("target")

                if source in current_frontier and target not in selection:
                    selection.add(target)
                    next_frontier.add(target)
                elif target in current_frontier and source not in selection:
                    selection.add(source)
                    next_frontier.add(source)

            if not next_frontier:
                break
            current_frontier = next_frontier

        return selection

    def validate_internal_state(self) -> bool:
        """验证压缩器内部状态。

        Returns:
            如果图谱包含节点和边则返回 True。
        """
        return bool(self.graph.get("nodes")) and "edges" in self.graph
