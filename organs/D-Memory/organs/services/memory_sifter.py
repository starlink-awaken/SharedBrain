"""
---
Type: Service
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Layer: L3
Summary: "MemorySifter ranks candidate memory nodes with a lightweight proxy model."
Authority: AGENTS.md
---
"""

from __future__ import annotations

import importlib
import logging
import re
import time

import httpx

from organs.D_Memory.organs.config import BosConfig
from organs.D_Memory.organs.holo_memory import MNode
from organs.D_Memory.organs.services.prompts import (
    MEMORY_SIFTER_SYSTEM_PROMPT,
    build_sifter_user_prompt,
)
from organs.D_Memory.organs.storage_dal import SQLiteError

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):

    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, *args, **kwargs):
            pass


_log = logging.getLogger(__name__)


class MemorySifter(BaseMembrane):
    """
    Memory Sifter: Implements 'Think-and-Rank' logic using a local proxy model (Ollama).
    """

    def __init__(self, proxy_model: str = "qwen3.5:4b", ollama_url: str | None = None):
        super().__init__()
        self.proxy_model = proxy_model
        self.ollama_url = ollama_url or BosConfig.OLLAMA_URL
        self.api_endpoint = f"{self.ollama_url}/api/chat"

    async def sift(self, query: str, candidates: list[MNode]) -> list[MNode]:
        if not candidates:
            return []

        # 1. Build the prompts
        user_prompt = build_sifter_user_prompt(
            query, [{"key": n.key, "value": n.value} for n in candidates]
        )

        # 2. Call Ollama API
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    self.api_endpoint,
                    json={
                        "model": self.proxy_model,
                        "messages": [
                            {"role": "system", "content": MEMORY_SIFTER_SYSTEM_PROMPT},
                            {"role": "user", "content": user_prompt},
                        ],
                        "stream": False,
                    },
                )

                if response.status_code != 200:
                    _log.error(f"Ollama API error: {response.status_code} - {response.text}")
                    return candidates  # Fallback to original

                result = response.json()
                content = result.get("message", {}).get("content", "")

                # 3. Parse ranking
                ranked_keys = self._parse_ranking(content)

                if not ranked_keys:
                    _log.warning("Proxy model failed to provide a valid ranking. Falling back.")
                    return candidates

                # 4. Map keys back to nodes and inject utility scores
                node_map = {node.key: node for node in candidates}
                ranked_nodes = []
                num_ranked = len(ranked_keys)

                for i, key in enumerate(ranked_keys):
                    if key in node_map:
                        node = node_map[key]
                        # Inject utility score based on position (higher is better)
                        # Score ranges from 1.0 down to 0.1
                        utility_score = (
                            max(0.1, round(1.0 - (i / num_ranked), 2)) if num_ranked > 0 else 0.5
                        )
                        # We use metadata or a temporary attribute for the score
                        node.importance = (
                            node.importance + utility_score
                        ) / 2  # Blend with original importance
                        ranked_nodes.append(node)

                return ranked_nodes

        except (SQLiteError, OSError, ValueError) as e:
            _log.error(f"Error during memory sifting: {e}")
            return candidates

    def report_outcome(self, nodes: list[MNode], success: bool, reward: float = 1.0) -> None:
        """
        Updates the importance of memory fragments based on the outcome of the task they supported.
        """
        factor = 1.1 if success else 0.9
        for node in nodes:
            # Boost importance on success, penalize on failure
            new_importance = min(1.0, max(0.0, node.importance * factor * reward))
            node.importance = round(new_importance, 3)
            _log.debug(f"Updated node {node.key} importance to {node.importance} based on outcome.")

        # Trigger evolution for high-importance successful outcomes
        if success:
            high_importance = [n for n in nodes if n.importance >= 0.85]
            if len(high_importance) >= 3:
                self._trigger_evolution(high_importance)

    def _trigger_evolution(self, nodes: list[MNode]) -> bool:
        """Trigger Genesis evolution for high-importance memory nodes.

        使用统一的 EventBus 解耦，通过事件通知 D-Genesis。
        """
        try:
            from nucleus.Z_Microkernel.organs.event_bus import (
                get_event_bus,
                BosEvent,
                EventType,
            )
        except (ImportError, ModuleNotFoundError, AttributeError, OSError) as exc:
            _log.debug("Memory→Genesis bridge: EventBus unavailable: %s", exc)
            # Fallback to direct import
            return self._trigger_evolution_fallback(nodes)

        try:
            event = BosEvent(
                event_type=EventType.EVOLUTION_PROPOSED,
                source="memory_sifter",
                target="genesis",
                payload={
                    "vision_id": f"memory-sifter-{int(time.time())}",
                    "metrics": {
                        "holographic_score": max(n.importance for n in nodes),
                    },
                    "node_count": len(nodes),
                    "node_summaries": [{"key": n.key, "importance": n.importance} for n in nodes[:10]],
                },
            )
            get_event_bus().publish_sync(event)
            _log.info(
                "Memory→Genesis bridge: published EVOLUTION_PROPOSED for %d high-importance nodes",
                len(nodes),
            )
            return True
        except (AttributeError, RuntimeError, TypeError, ValueError) as exc:
            _log.debug("Memory→Genesis bridge: failed to publish event: %s", exc)
            return self._trigger_evolution_fallback(nodes)

    def _trigger_evolution_fallback(self, nodes: list[MNode]) -> bool:
        """Fallback: direct import for backward compatibility."""
        try:
            mod = importlib.import_module("organs.D_Genesis.organs.autonomous_evolver")
        except (ImportError, ModuleNotFoundError, AttributeError, OSError) as exc:
            _log.debug("Memory→Genesis bridge: AutonomousEvolver unavailable: %s", exc)
            return False

        try:
            evolver = mod.AutonomousEvolver()
            review_report = {
                "vision_id": f"memory-sifter-{int(time.time())}",
                "metrics": {
                    "holographic_score": max(n.importance for n in nodes),
                },
                "source": "memory_sifter",
                "node_count": len(nodes),
                "node_summaries": [{"key": n.key, "importance": n.importance} for n in nodes[:10]],
            }
            evolver.solidify_knowledge_to_archetype(review_report)
            _log.info(
                "Memory→Genesis bridge: triggered evolution for %d high-importance nodes",
                len(nodes),
            )
            return True
        except (AttributeError, RuntimeError, TypeError, ValueError) as exc:
            _log.debug("Memory→Genesis bridge: evolution trigger unavailable: %s", exc)
            return False

    def _parse_ranking(self, content: str) -> list[str]:
        match = re.search(r"<ranking>(.*?)</ranking>", content, re.DOTALL)
        if match:
            ranking_str = match.group(1).strip()
            # Split by comma or newline and clean
            keys = [k.strip() for k in re.split(r"[, \n]+", ranking_str) if k.strip()]
            return keys
        return []
