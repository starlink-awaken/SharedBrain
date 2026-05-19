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
# Test Harvest Integration Bridge ≡ Test
# 内涵 ≝ {Test, Harvest, Integration, Bridge}
# 外延 ≝ {e | e ∈ D-KnowledgeIntegration ∧ implements(e, TestHarvestIntegrationBridge)}
# 功能 ⊢ {Test_Harvest, Harvest_Integration, Integration_Init}
# =============================================================================

# ---
# domain: D-KnowledgeIntegration
# layer: test
# status: active
# ---
"""Tests for HarvestIntegrationBridge — real SQLite, no mocks."""


import json
import sqlite3
import threading
from pathlib import Path

import pytest

from organs.D_KnowledgeIntegration.organs.harvest_integration_bridge import (
    HarvestIntegrationBridge,
    HarvestItem,
    SyncResult,
)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _insert_item(
    conn: sqlite3.Connection,
    *,
    title: str = "Test Title",
    content: str = "Some knowledge content here.",
    source_url: str = "https://example.com/article",
    quality_score: float = 0.8,
    content_hash: str = "abc123",
    created_at: str = "2025-01-01T00:00:00",
    synced: int = 0,
) -> int:
    cur = conn.execute(
        "INSERT INTO knowledge_items "
        "(title, content, source_url, quality_score, content_hash, created_at, synced_to_graph) "
        "VALUES (?, ?, ?, ?, ?, ?, ?)",
        (title, content, source_url, quality_score, content_hash, created_at, synced),
    )
    conn.commit()
    return cur.lastrowid  # type: ignore[return-value]


@pytest.fixture()
def bridge(tmp_path: Path) -> HarvestIntegrationBridge:
    harvest_db = tmp_path / "harvest.db"
    fact_graph_db = tmp_path / "fact_graph.db"
    b = HarvestIntegrationBridge(harvest_db, fact_graph_db)
    yield b  # type: ignore[misc]
    b.close()


# ---------------------------------------------------------------------------
# Schema tests
# ---------------------------------------------------------------------------


class TestSchemaCreation:
    def test_harvest_store_schema_created(self, tmp_path: Path) -> None:
        b = HarvestIntegrationBridge(tmp_path / "h.db", tmp_path / "fg.db")
        cur = b._harvest_conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='knowledge_items'"
        )
        assert cur.fetchone() is not None
        b.close()

    def test_fact_graph_schema_created(self, tmp_path: Path) -> None:
        b = HarvestIntegrationBridge(tmp_path / "h.db", tmp_path / "fg.db")
        cur = b._fact_graph_conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='fact_triples'"
        )
        assert cur.fetchone() is not None
        b.close()


# ---------------------------------------------------------------------------
# Validation tests
# ---------------------------------------------------------------------------


class TestValidation:
    def test_validate_item_valid(self, bridge: HarvestIntegrationBridge) -> None:
        item = HarvestItem(
            id=1,
            title="Good Title",
            content="Good content.",
            source_url="https://example.com",
            quality_score=0.9,
            content_hash="h1",
            created_at="2025-01-01",
            synced=False,
        )
        vr = bridge.validate_item(item)
        assert vr.valid is True
        assert vr.reason == "ok"

    def test_validate_item_empty_content(self, bridge: HarvestIntegrationBridge) -> None:
        item = HarvestItem(
            id=2,
            title="Title",
            content="",
            source_url="",
            quality_score=0.9,
            content_hash="h2",
            created_at="2025-01-01",
            synced=False,
        )
        vr = bridge.validate_item(item)
        assert vr.valid is False
        assert "empty content" in vr.reason

    def test_validate_item_low_quality(self, bridge: HarvestIntegrationBridge) -> None:
        item = HarvestItem(
            id=3,
            title="Title",
            content="Some content",
            source_url="",
            quality_score=0.1,
            content_hash="h3",
            created_at="2025-01-01",
            synced=False,
        )
        vr = bridge.validate_item(item)
        assert vr.valid is False
        assert "quality" in vr.reason


# ---------------------------------------------------------------------------
# Transform tests
# ---------------------------------------------------------------------------


class TestTransform:
    def test_transform_to_triples_all_fields(self, bridge: HarvestIntegrationBridge) -> None:
        item = HarvestItem(
            id=10,
            title="Machine Learning Basics",
            content="ML is a subset of AI.",
            source_url="https://ml.org",
            quality_score=0.95,
            content_hash="mlh",
            created_at="2025-06-01",
            synced=False,
        )
        triples = bridge.transform_to_triples(item)
        preds = [t.predicate for t in triples]
        assert "is_about" in preds
        assert "contains_knowledge" in preds
        assert "sourced_from" in preds
        assert "has_quality" in preds
        assert len(triples) == 4

    def test_transform_to_triples_no_source(self, bridge: HarvestIntegrationBridge) -> None:
        item = HarvestItem(
            id=11,
            title="Local Note",
            content="Some local knowledge.",
            source_url="",
            quality_score=0.7,
            content_hash="loc",
            created_at="2025-06-01",
            synced=False,
        )
        triples = bridge.transform_to_triples(item)
        preds = [t.predicate for t in triples]
        assert "sourced_from" not in preds
        assert len(triples) == 3


# ---------------------------------------------------------------------------
# Sync tests
# ---------------------------------------------------------------------------


class TestSync:
    def test_sync_empty_harvest_store(self, bridge: HarvestIntegrationBridge) -> None:
        result = bridge.sync_harvest_to_facts()
        assert result.synced_count == 0
        assert result.skipped_count == 0
        assert result.failed_count == 0

    def test_sync_single_item_produces_triples(self, bridge: HarvestIntegrationBridge) -> None:
        _insert_item(bridge._harvest_conn)
        result = bridge.sync_harvest_to_facts()
        assert result.synced_count == 1

        cur = bridge._fact_graph_conn.execute("SELECT COUNT(*) FROM fact_triples")
        count = cur.fetchone()[0]
        assert count >= 3  # at least is_about, contains_knowledge, has_quality

    def test_sync_skips_low_quality_items(self, bridge: HarvestIntegrationBridge) -> None:
        _insert_item(bridge._harvest_conn, quality_score=0.1)
        result = bridge.sync_harvest_to_facts()
        assert result.synced_count == 0
        assert result.skipped_count == 1

    def test_sync_marks_items_as_synced(self, bridge: HarvestIntegrationBridge) -> None:
        _insert_item(bridge._harvest_conn)
        bridge.sync_harvest_to_facts()

        cur = bridge._harvest_conn.execute(
            "SELECT synced_to_graph FROM knowledge_items WHERE id = 1"
        )
        assert cur.fetchone()[0] == 1

    def test_sync_idempotent_no_double_sync(self, bridge: HarvestIntegrationBridge) -> None:
        _insert_item(bridge._harvest_conn)
        r1 = bridge.sync_harvest_to_facts()
        r2 = bridge.sync_harvest_to_facts()
        assert r1.synced_count == 1
        assert r2.synced_count == 0

        cur = bridge._fact_graph_conn.execute("SELECT COUNT(*) FROM fact_triples")
        count = cur.fetchone()[0]
        # triples written only once
        assert count == 4  # is_about + contains_knowledge + sourced_from + has_quality

    def test_sync_batch_size_respected(self, bridge: HarvestIntegrationBridge) -> None:
        for i in range(10):
            _insert_item(
                bridge._harvest_conn,
                title=f"Item {i}",
                content=f"Content {i}",
                content_hash=f"hash_{i}",
            )
        result = bridge.sync_harvest_to_facts(batch_size=3)
        assert result.synced_count == 3

    def test_sync_status_counts(self, bridge: HarvestIntegrationBridge) -> None:
        for i in range(5):
            _insert_item(
                bridge._harvest_conn,
                title=f"Item {i}",
                content=f"Content {i}",
                content_hash=f"hash_{i}",
            )
        bridge.sync_harvest_to_facts(batch_size=2)
        status = bridge.get_sync_status()
        assert status.total == 5
        assert status.synced == 2
        assert status.pending == 3

    def test_sync_large_batch(self, bridge: HarvestIntegrationBridge) -> None:
        for i in range(150):
            _insert_item(
                bridge._harvest_conn,
                title=f"Bulk {i}",
                content=f"Bulk content {i}",
                content_hash=f"bulk_{i}",
            )
        result = bridge.sync_harvest_to_facts(batch_size=200)
        assert result.synced_count == 150

    def test_sync_concurrent_safety(self, bridge: HarvestIntegrationBridge) -> None:
        for i in range(20):
            _insert_item(
                bridge._harvest_conn,
                title=f"Conc {i}",
                content=f"Concurrent content {i}",
                content_hash=f"conc_{i}",
            )

        results: list[SyncResult] = []

        def _worker() -> None:
            results.append(bridge.sync_harvest_to_facts(batch_size=20))

        threads = [threading.Thread(target=_worker) for _ in range(3)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        total_synced = sum(r.synced_count for r in results)
        assert total_synced == 20  # each item synced exactly once

    def test_sync_result_error_tracking(self, tmp_path: Path) -> None:
        harvest_db = tmp_path / "h.db"
        fact_graph_db = tmp_path / "fg.db"
        b = HarvestIntegrationBridge(harvest_db, fact_graph_db)

        _insert_item(b._harvest_conn, title="Good", content="Valid content", content_hash="g1")

        # Corrupt fact_graph table to force write failure
        b._fact_graph_conn.execute("DROP TABLE fact_triples")
        b._fact_graph_conn.commit()

        result = b.sync_harvest_to_facts()
        assert result.failed_count == 1
        assert len(result.errors) == 1
        b.close()

    def test_sync_preserves_provenance_metadata(self, bridge: HarvestIntegrationBridge) -> None:
        _insert_item(
            bridge._harvest_conn,
            title="Provenance Test",
            content="Check metadata.",
            source_url="https://prov.example.com",
            content_hash="provhash",
        )
        bridge.sync_harvest_to_facts()

        cur = bridge._fact_graph_conn.execute(
            "SELECT metadata FROM fact_triples WHERE pred = 'is_about'"
        )
        row = cur.fetchone()
        assert row is not None
        meta = json.loads(row[0])
        assert meta["harvest_id"] == "1"
        assert meta["content_hash"] == "provhash"
        assert meta["source_url"] == "https://prov.example.com"
