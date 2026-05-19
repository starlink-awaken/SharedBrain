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
# Memory Quality Loop ≡ Module
# 内涵 ≝ {Memory, Quality, Loop}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, MemoryQualityLoop)}
# 功能 ⊢ {Memory_Quality, Quality_Loop, Loop_Init}
# =============================================================================

# ---
# domain: D-Memory
# layer: organ
# status: active
# ---

"""Bridge harvested retrospectives into UnifiedMemoryAPI with freshness filtering."""

from dataclasses import dataclass

from organs.D_Memory.organs.unified_memory_api import QueryResult, UnifiedMemoryAPI


@dataclass
class MemoryQualityLoopRecord:
    harvested_source_ids: list[str]
    stored_keys: list[str]
    query_result: QueryResult


class MemoryQualityLoop:
    """Convert harvested learning artifacts into searchable unified memory."""

    def __init__(self, memory_api: UnifiedMemoryAPI, harvest_scheduler: object) -> None:
        self._memory_api = memory_api
        self._harvest_scheduler = harvest_scheduler

    async def ingest_retrospectives(
        self,
        *,
        query: str,
        limit: int = 10,
        min_freshness: float = 0.5,
    ) -> MemoryQualityLoopRecord:
        harvested = self._harvest_scheduler.harvest_retrospectives(limit=limit)
        eligible = [entry for entry in harvested if entry.freshness_score >= min_freshness]

        stored_keys: list[str] = []
        for entry in eligible:
            key = f"harvest:{entry.source_type}:{entry.source_id}"
            memory_value = " | ".join([entry.summary, entry.source_id, *entry.tags])
            await self._memory_api.store(
                key=key,
                value=memory_value,
                importance=entry.freshness_score,
                ttl=86400.0,
                tags=list(entry.tags) + ["harvest", entry.source_type],
            )
            stored_keys.append(key)

        query_result = await self._memory_api.query(
            query,
            memory_types=["holo"],
            limit=limit,
        )
        return MemoryQualityLoopRecord(
            harvested_source_ids=[entry.source_id for entry in eligible],
            stored_keys=stored_keys,
            query_result=query_result,
        )


__all__ = ["MemoryQualityLoop", "MemoryQualityLoopRecord"]
