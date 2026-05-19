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
# Test Memory Quality Loop ≡ Test
# 内涵 ≝ {Test, Memory, Quality, Loop}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestMemoryQualityLoop)}
# 功能 ⊢ {Test_Memory, Memory_Quality, Quality_Init}
# =============================================================================

# ---
# domain: nucleus
# layer: test
# status: active
# ---

import asyncio
from typing import Any
from unittest.mock import patch

from organs.D_Governance.organs.harvest_scheduler import HarvestScheduler
from organs.D_Governance.organs.retrospective import RetrospectiveEngine
from organs.D_Memory.organs.memory_quality_loop import MemoryQualityLoop
from organs.D_Memory.organs.unified_memory_api import UnifiedMemoryAPI


class FakeHoloMemory:
    def __init__(self) -> None:
        self._items: dict[str, dict[str, Any]] = {}

    def read(self, key: str) -> str | None:
        item = self._items.get(key)
        return None if item is None else str(item["value"])

    def write(
        self,
        *,
        key: str,
        value: str,
        importance: float = 0.5,
        ttl: float = 3600.0,
        sacred: bool = False,
        tags: list[str] | None = None,
    ) -> None:
        self._items[key] = {
            "value": value,
            "importance": importance,
            "ttl": ttl,
            "sacred": sacred,
            "tags": tags or [],
        }

    def keyword_search(self, q: str, limit: int) -> list[dict[str, Any]]:
        query = q.lower()
        results: list[dict[str, Any]] = []
        for key, item in self._items.items():
            haystack = " ".join([str(item["value"]), *[str(tag) for tag in item["tags"]]]).lower()
            if query in haystack:
                results.append(
                    {
                        "content": str(item["value"]),
                        "score": float(item["importance"]),
                        "metadata": {"key": key, "tags": list(item["tags"])},
                    }
                )
        return results[:limit]


def test_memory_quality_loop_ingests_harvested_retrospectives(monkeypatch, tmp_path) -> None:
    monkeypatch.setenv("BOS_ROOT", str(tmp_path))

    retrospective_engine = RetrospectiveEngine()
    retro = retrospective_engine.record(
        iteration_id="memory-loop-001",
        what_worked=["reward distribution closed the loop"],
        what_failed=[],
        lessons=["reward loops improve delivery confidence"],
        recommendations=["store harvested retrospectives in unified memory"],
    )

    with patch("organs.D_Memory.organs.services.memory_sifter.MemorySifter"):
        memory_api = UnifiedMemoryAPI(holo_memory=FakeHoloMemory())
    loop = MemoryQualityLoop(
        memory_api=memory_api,
        harvest_scheduler=HarvestScheduler(),
    )

    result = asyncio.run(
        loop.ingest_retrospectives(
            query="retrospective",
            limit=10,
            min_freshness=0.5,
        )
    )

    assert retro.id in result.harvested_source_ids
    assert f"harvest:retrospective:{retro.id}" in result.stored_keys
    assert result.query_result.total >= 1
    assert any(retro.id in item.content for item in result.query_result.items)
