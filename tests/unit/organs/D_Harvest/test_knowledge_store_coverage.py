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
# Test Knowledge Store Coverage ≡ Test
# 内涵 ≝ {Test, Knowledge, Store, Coverage}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestKnowledgeStoreCoverage)}
# 功能 ⊢ {Test_Knowledge, Knowledge_Store, Store_Init}
# =============================================================================

"""
Coverage boost for storage/knowledge_store.py - KnowledgeStore SQLite implementation.

Tests KnowledgeStore initialization, CRUD operations, and utility methods.
"""


import sqlite3
import tempfile
from pathlib import Path

import pytest

from organs.D_Harvest.storage.knowledge_store import KnowledgeStore


class TestKnowledgeStoreInit:
    """Test KnowledgeStore initialization."""

    def test_init_with_default_path(self):
        """Test initialization with default database path."""
        store = KnowledgeStore()

        assert store.db_path == Path(".omc/store/knowledge.db")
        assert store.db_path.parent.exists()

    def test_init_with_custom_path(self):
        """Test initialization with custom database path."""
        with tempfile.TemporaryDirectory() as tmpdir:
            custom_path = Path(tmpdir) / "test.db"
            store = KnowledgeStore(db_path=custom_path)

            assert store.db_path == custom_path

    def test_init_creates_schema(self):
        """Test that initialization creates database schema."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = Path(tmpdir) / "test.db"
            _store = KnowledgeStore(db_path=db_path)

            # Verify tables were created
            conn = sqlite3.connect(str(db_path))
            cursor = conn.cursor()

            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = [row[0] for row in cursor.fetchall()]

            assert "knowledge_items" in tables
            assert "source_stats" in tables

            conn.close()


class TestKnowledgeStoreMethods:
    """Test KnowledgeStore methods."""

    def test_get_connection(self):
        """Test _get_connection returns connection."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = Path(tmpdir) / "test.db"
            store = KnowledgeStore(db_path=db_path)

            conn = store._get_connection()

            assert conn is not None
            assert isinstance(conn, sqlite3.Connection)

    def test_compute_content_hash(self):
        """Test content hash computation."""
        store = KnowledgeStore()

        # Same title+body should produce same hash (URI ignored for deduplication)
        hash1 = store._compute_content_hash("uri1", "Title", "Body content")
        hash2 = store._compute_content_hash("uri2", "Title", "Body content")
        assert hash1 == hash2

        # Different body should produce different hash
        hash3 = store._compute_content_hash("uri1", "Title", "Different content")
        assert hash1 != hash3

        # Different title should produce different hash
        hash4 = store._compute_content_hash("uri1", "Different Title", "Body content")
        assert hash1 != hash4

    @pytest.mark.asyncio
    async def test_store_knowledge_basic(self):
        """Test basic knowledge storage."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = Path(tmpdir) / "test.db"
            store = KnowledgeStore(db_path=db_path)

            # Store a knowledge item
            item_id = await store.store_knowledge(
                uri="test://example", title="Test Title", body="Test Body Content"
            )

            assert item_id is not None
            assert isinstance(item_id, int)

    @pytest.mark.asyncio
    async def test_store_knowledge_with_metadata(self):
        """Test knowledge storage with metadata."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = Path(tmpdir) / "test.db"
            store = KnowledgeStore(db_path=db_path)

            metadata = {"author": "test", "tags": ["test", "coverage"]}
            item_id = await store.store_knowledge(
                uri="test://example", title="Test Title", body="Test Body", metadata=metadata
            )

            assert item_id is not None

    @pytest.mark.asyncio
    async def test_store_knowledge_duplicate_detection(self):
        """Test duplicate detection via content hash."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = Path(tmpdir) / "test.db"
            store = KnowledgeStore(db_path=db_path)

            # Store same item twice
            id1 = await store.store_knowledge(
                uri="test://example", title="Test Title", body="Test Body"
            )
            id2 = await store.store_knowledge(
                uri="test://example2", title="Test Title", body="Test Body"
            )

            # Second insert should return None due to duplicate content hash
            assert id1 is not None
            assert id2 is None  # Duplicate


class TestKnowledgeStoreQuery:
    """Test KnowledgeStore query methods."""

    @pytest.mark.asyncio
    async def test_list_knowledge(self):
        """Test listing knowledge items."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = Path(tmpdir) / "test.db"
            store = KnowledgeStore(db_path=db_path)

            # Store multiple items
            await store.store_knowledge(uri="test://example1", title="Test 1", body="Body 1")
            await store.store_knowledge(uri="test://example2", title="Test 2", body="Body 2")

            # List items
            items = await store.list_knowledge(limit=10)
            assert len(items) >= 2

    @pytest.mark.asyncio
    async def test_search_knowledge(self):
        """Test searching knowledge by text."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = Path(tmpdir) / "test.db"
            store = KnowledgeStore(db_path=db_path)

            # Store an item
            await store.store_knowledge(uri="test://example", title="Python Async", body="Body content")

            # Search for it - use_bm25=False to avoid needing index
            results = await store.search_knowledge("Python", limit=10, use_bm25=False)
            assert len(results) > 0


class TestKnowledgeStoreStats:
    """Test KnowledgeStore statistics methods."""

    @pytest.mark.asyncio
    async def test_get_stats(self):
        """Test getting storage statistics."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = Path(tmpdir) / "test.db"
            store = KnowledgeStore(db_path=db_path)

            # Store some knowledge
            await store.store_knowledge(uri="test://example", title="Test", body="Body")

            # Get stats
            stats = await store.get_stats()
            assert "total_items" in stats
            assert stats["total_items"] >= 1
