"""
# ---
# Type: Test
# Status: ACTIVE
# Version: 1.0.0
# Authority: organs/D-Memory/AGENTS.md
# Layer: tests/unit
# Domain: D-Memory
# ---
"""
from __future__ import annotations

from organs.D_Memory.organs.fact_graph_access import (
    FactRecord,
    load_fact_graph,
    write_fact_records,
)


def test_write_fact_records_skips_existing_records_when_requested(tmp_path) -> None:
    db_path = str(tmp_path / "fact_graph.db")
    records = [
        FactRecord(
            subject="Coffee",
            predicate="impact_on_mitochondria",
            object="stabilizes mitochondrial DNA",
            metadata={"source": "Journal of Longevity"},
        )
    ]

    first = write_fact_records(records, db_path=db_path, skip_existing=True)
    second = write_fact_records(records, db_path=db_path, skip_existing=True)

    assert first.total == 1
    assert first.injected == 1
    assert first.skipped == 0
    assert len(first.ids) == 1

    assert second.total == 1
    assert second.injected == 0
    assert second.skipped == 1
    assert second.ids == ()


def test_load_fact_graph_uses_requested_database_path(tmp_path) -> None:
    db_path = str(tmp_path / "fact_graph.db")
    graph = load_fact_graph(db_path=db_path)

    fact_id = graph.add_fact(
        "Coffee",
        "has_dosage_variant",
        "Coffee_Moderate",
        metadata={"consensus": "Council-2026-0427"},
    )

    assert fact_id
    assert graph.query(sub="Coffee", pred="has_dosage_variant", obj="Coffee_Moderate")
