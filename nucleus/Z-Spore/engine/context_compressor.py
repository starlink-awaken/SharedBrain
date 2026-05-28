"""

---

Type: Engine

Status: ALPHA

Version: 2.0.0

Owner: '@Architect'

Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md

Layer: L3

Constraint: "[!!] CONTEXT_COMPRESSION_STRICT"

Summary: '上下文压缩器 (ContextCompressor)：负责将大型全息图谱压缩为极简的语义上下文，

  并实现基于Token预算的语义压缩。'

---

"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Z_Spore_Component ≡ System_Core
# 内涵 ≝ {Bootstrap, Genesis, DNA_Management}
# 外延 ≝ {c | c ∈ Z-Spore ∧ essential(c, System)}
# 功能 ⊢ {InitializeSystem, ManageDNA, BootstrapArchitecture}
# =============================================================================
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Z_Spore_Component ≡ System_Core
# 内涵 ≝ {Bootstrap, Genesis, DNA_Management}
# 外延 ≝ {c | c ∈ Z-Spore ∧ essential(c, System)}
# 功能 ⊢ {InitializeSystem, ManageDNA, BootstrapArchitecture}
# =============================================================================
import json
import logging
from typing import Any

_log = logging.getLogger(__name__)


class ContextCompressor:
    """上下文压缩引擎 - 将全息图谱转化为高密度的智力插管

    Dual-mode compressor:
    1. **Graph-walker mode** (legacy): Given a list of node IDs + optional depth,
       performs BFS/DFS expansion over the holographic graph and returns a
       compact HIFI_CONTEXT text block.
    2. **Token-budget mode** (new): Given any ``dict | list | str`` payload and
       an optional ``budget`` (tokens), applies tiered reduction so the result
       fits within the budget.  Approximate token count: 1 token ≈ 4 chars.

    Token-budget compression strategy (tiered):
    a. If payload already fits → return as-is.
    b. List payload: keep most-recent items; prepend a ``_compressed`` sentinel
       for dropped prefix entries.
    c. Dict payload: truncate oversized values per-key using a per-key budget.
    d. String payload: keep head + tail with an ellipsis summary in the middle.
    """

    DEFAULT_BUDGET = 8192  # tokens

    def __init__(
        self,
        graph: dict[str, Any] | None = None,
        graph_path: str = "support/docs/full_system.hifi.json",
        token_budget: int = DEFAULT_BUDGET,
    ) -> None:
        self.token_budget: int = token_budget

        if graph:
            self.graph = graph
        else:
            try:
                with open(graph_path, encoding="utf-8") as f:
                    self.graph = json.load(f)
            except (json.JSONDecodeError, ValueError, OSError):
                _log.info("⚠️ [Compressor] Failed to load graph: {e}")
                self.graph = {"nodes": {}, "edges": []}

    # ─── Token-budget public API ──────────────────────────────────────────────

    def _count_tokens(self, text: str) -> int:
        """Approximate token count (1 token ≈ 4 chars)."""
        return max(1, len(text) // 4)

    def compress(
        self,
        context_or_seeds: dict | list | str,
        depth: int = 0,
        *,
        budget: int | None = None,
    ) -> dict | list | str:
        """Compress *context_or_seeds* to fit within a token budget **or** perform
        graph-walker expansion (legacy).

        Dispatch rules
        --------------
        * ``dict`` or ``str`` input → token-budget compression always.
        * ``list`` of strings **with** ``self.graph`` populated → graph-walker
          (legacy behaviour, returns ``str``).  Pass ``budget=`` to override.
        * ``list`` of non-strings, or list with explicit ``budget=`` → token-budget.

        Args:
            context_or_seeds: The payload to compress, **or** a list of graph
                node IDs when used in graph-walker mode.
            depth:            In graph-walker mode: expansion depth (hops).
                              Ignored in token-budget mode.
            budget:           Explicit token budget override (keyword-only).
                              ``None`` → use ``self.token_budget``.

        Returns:
            Same type as *context_or_seeds* when in token-budget mode.
            ``str`` (HIFI_CONTEXT block) when in graph-walker mode.
        """
        # ── Route to graph-walker when appropriate ────────────────────────────
        if (
            isinstance(context_or_seeds, list)
            and budget is None
            and self.graph.get("nodes")
            and all(isinstance(x, str) for x in context_or_seeds)
        ):
            return self._graph_compress(context_or_seeds, depth)

        # ── Token-budget path ─────────────────────────────────────────────────
        effective_budget = budget if budget is not None else self.token_budget
        return self._token_compress(context_or_seeds, effective_budget)

    # ─── Token-budget internals ───────────────────────────────────────────────

    def _token_compress(self, context: dict | list | str, budget: int) -> dict | list | str:
        """Apply tiered token-budget compression to *context*."""
        text = json.dumps(context) if not isinstance(context, str) else context

        if self._count_tokens(text) <= budget:
            return context  # already fits — return unchanged

        if isinstance(context, list):
            return self._compress_list(context, budget)
        if isinstance(context, dict):
            return self._compress_dict(context, budget)
        return self._compress_str(context, budget)

    def _compress_list(self, items: list, budget: int) -> list:
        """Keep most-recent items within budget; prepend a sentinel for dropped prefix."""
        result: list = []
        used = 0
        for item in reversed(items):
            item_tokens = self._count_tokens(json.dumps(item))
            if used + item_tokens > budget:
                result.append(
                    {
                        "_compressed": True,
                        "skipped": len(items) - len(result),
                        "note": "older entries omitted",
                    }
                )
                break
            result.append(item)
            used += item_tokens
        return list(reversed(result))

    def _compress_dict(self, data: dict, budget: int) -> dict:
        """Truncate oversized values per-key using a proportional per-key budget."""
        result: dict = {}
        per_key_budget = max(64, budget // max(1, len(data)))
        for k, v in data.items():
            v_str = json.dumps(v)
            if self._count_tokens(v_str) > per_key_budget:
                v = v_str[: per_key_budget * 4] + "...[compressed]"
            result[k] = v
        return result

    def _compress_str(self, text: str, budget: int) -> str:
        """Keep head + tail with an ellipsis summary when text exceeds budget."""
        max_chars = budget * 4
        if len(text) > max_chars:
            half = max_chars // 2
            tail_half = half // 2
            omitted = len(text) - max_chars
            return text[:half] + f"\n...[{omitted} chars compressed]...\n" + text[-tail_half:]
        return text

    # ─── Graph-walker mode (legacy) ───────────────────────────────────────────

    def _graph_compress(self, seed_node_ids: list[str], depth: int = 0) -> str:
        """BFS/DFS expansion over the holographic graph → compact HIFI_CONTEXT text.

        Args:
            seed_node_ids: Starting node ID list.
            depth: Expansion depth (0 = seeds only).

        Returns:
            Compressed text context block.
        """
        selected_nodes = self._expand_selection(seed_node_ids, depth)

        lines = ["HIFI_CONTEXT_START"]
        for nid in selected_nodes:
            node = self.graph["nodes"].get(nid)
            if not node:
                continue
            # 极简压缩格式: (ID)[Type]: Name | Summary
            line = (
                f"({nid})[{node.get('type', 'Unknown')}]: "
                f"{node.get('name')} | {node.get('summary', '')}"
            )
            lines.append(line)

        lines.append("HIFI_CONTEXT_END")
        return "\n".join(lines)

    def _expand_selection(self, seeds: list[str], depth: int) -> set[str]:
        """BFS expansion of *seeds* up to *depth* hops through the graph edges.

        Args:
            seeds: Starting node ID list.
            depth: Traversal depth.

        Returns:
            Expanded set of node IDs.
        """
        selection = set(seeds)
        if depth <= 0:
            return selection

        current_frontier = set(seeds)
        for _ in range(depth):
            next_frontier: set[str] = set()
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
