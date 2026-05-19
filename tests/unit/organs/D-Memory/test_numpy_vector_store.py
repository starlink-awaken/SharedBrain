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
# Test Numpy Vector Store ≡ Test
# 内涵 ≝ {Test, Numpy, Vector, Store}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, TestNumpyVectorStore)}
# 功能 ⊢ {Test_Numpy, Numpy_Vector, Vector_Init}
# =============================================================================

# ---
# domain: D-Memory
# layer: test
# status: active
# ---

import os
import threading

import numpy as np
import pytest

from organs.D_Memory.organs.numpy_vector_store import NumpyVectorStore, VectorEntry


class TestVectorEntry:
    """Sanity checks for the dataclass."""

    def test_dataclass_defaults(self) -> None:
        vec = np.zeros(4, dtype=np.float32)
        entry = VectorEntry(entry_id="a", vector=vec)
        assert entry.metadata == {}
        assert entry.text == ""
        assert entry.created_at > 0


class TestAddAndGet:
    def test_add_and_get(self) -> None:
        store = NumpyVectorStore(dimension=4)
        vec = np.array([1.0, 0.0, 0.0, 0.0], dtype=np.float32)
        store.add("v1", vec, metadata={"tag": "x"}, text="hello")

        entry = store.get("v1")
        assert entry is not None
        np.testing.assert_array_almost_equal(entry.vector, vec)
        assert entry.metadata == {"tag": "x"}
        assert entry.text == "hello"

    def test_get_missing_returns_none(self) -> None:
        store = NumpyVectorStore(dimension=4)
        assert store.get("nope") is None


class TestAddText:
    def test_add_text(self) -> None:
        store = NumpyVectorStore(dimension=64)
        vec = store.add_text("t1", "hello world", metadata={"src": "test"})

        assert vec.shape == (64,)
        entry = store.get("t1")
        assert entry is not None
        assert entry.text == "hello world"
        np.testing.assert_array_almost_equal(entry.vector, vec)


class TestTextToVector:
    def test_deterministic(self) -> None:
        store = NumpyVectorStore(dimension=128)
        v1 = store.text_to_vector("hello")
        v2 = store.text_to_vector("hello")
        np.testing.assert_array_equal(v1, v2)

    def test_different_texts_produce_different_vectors(self) -> None:
        store = NumpyVectorStore(dimension=128)
        v1 = store.text_to_vector("apple")
        v2 = store.text_to_vector("banana")
        assert not np.allclose(v1, v2)

    def test_unit_norm(self) -> None:
        store = NumpyVectorStore(dimension=128)
        for text in ["a", "longer sentence", "日本語テスト", ""]:
            vec = store.text_to_vector(text)
            assert abs(float(np.linalg.norm(vec)) - 1.0) < 1e-5


class TestSearch:
    def test_search_exact_match(self) -> None:
        store = NumpyVectorStore(dimension=8)
        vec = store.text_to_vector("target")
        store.add("t", vec, text="target")

        results = store.search(vec, top_k=1)
        assert len(results) == 1
        eid, sim, _meta = results[0]
        assert eid == "t"
        assert sim > 0.99

    def test_search_similar_texts(self) -> None:
        """Hash-based embeddings are deterministic, so exact text → exact match.

        We verify that exact-text search returns the correct entry and that
        different texts produce distinct ranking positions.
        """
        store = NumpyVectorStore(dimension=128)
        store.add_text("cat", "the cat sat on the mat")
        store.add_text("dog", "the dog sat on the mat")
        store.add_text("quantum", "quantum chromodynamics theory")

        # Exact text should always be top-1
        results = store.search_text("the cat sat on the mat", top_k=3)
        assert results[0][0] == "cat"
        assert results[0][1] > 0.99

        # All three should appear when we allow negative similarities
        results_all = store.search_text("the cat sat on the mat", top_k=3, min_similarity=-1.0)
        ids = {r[0] for r in results_all}
        assert ids == {"cat", "dog", "quantum"}

    def test_search_top_k(self) -> None:
        store = NumpyVectorStore(dimension=16)
        for i in range(20):
            store.add_text(f"v{i}", f"document number {i}")

        results = store.search_text("document", top_k=5)
        assert len(results) == 5

    def test_search_min_similarity(self) -> None:
        store = NumpyVectorStore(dimension=8)
        store.add_text("a", "hello")
        store.add_text("b", "world")

        results = store.search_text("hello", top_k=10, min_similarity=0.99)
        # Only exact self-match should survive a 0.99 threshold
        assert all(sim >= 0.99 for _, sim, _ in results)

    def test_search_text_convenience(self) -> None:
        store = NumpyVectorStore(dimension=32)
        store.add_text("x", "foo bar baz")
        results = store.search_text("foo bar baz", top_k=1)
        assert len(results) == 1
        assert results[0][0] == "x"

    def test_search_empty_store(self) -> None:
        store = NumpyVectorStore(dimension=4)
        results = store.search(np.ones(4, dtype=np.float32), top_k=5)
        assert results == []


class TestBatchSearch:
    def test_batch_search(self) -> None:
        store = NumpyVectorStore(dimension=16)
        vecs = []
        for i in range(10):
            v = store.add_text(f"d{i}", f"document {i}")
            vecs.append(v)

        queries = [vecs[0], vecs[5]]
        batch_results = store.batch_search(queries, top_k=3)

        assert len(batch_results) == 2
        assert len(batch_results[0]) == 3
        # First query's best match should be d0
        assert batch_results[0][0][0] == "d0"
        assert batch_results[1][0][0] == "d5"

    def test_batch_search_empty_store(self) -> None:
        store = NumpyVectorStore(dimension=4)
        results = store.batch_search([np.ones(4, dtype=np.float32)])
        assert results == [[]]


class TestRemove:
    def test_remove(self) -> None:
        store = NumpyVectorStore(dimension=4)
        store.add("x", np.ones(4, dtype=np.float32))
        assert store.remove("x") is True
        assert store.get("x") is None
        assert store.count() == 0

    def test_remove_nonexistent(self) -> None:
        store = NumpyVectorStore(dimension=4)
        assert store.remove("nope") is False


class TestUpdate:
    def test_update_vector(self) -> None:
        store = NumpyVectorStore(dimension=4)
        v1 = np.array([1, 0, 0, 0], dtype=np.float32)
        v2 = np.array([0, 1, 0, 0], dtype=np.float32)
        store.add("u", v1)

        assert store.update("u", vector=v2) is True
        entry = store.get("u")
        assert entry is not None
        np.testing.assert_array_equal(entry.vector, v2)

    def test_update_metadata(self) -> None:
        store = NumpyVectorStore(dimension=4)
        store.add("m", np.ones(4, dtype=np.float32), metadata={"a": 1})
        store.update("m", metadata={"a": 2, "b": 3})

        entry = store.get("m")
        assert entry is not None
        assert entry.metadata == {"a": 2, "b": 3}

    def test_update_nonexistent(self) -> None:
        store = NumpyVectorStore(dimension=4)
        assert store.update("nope", metadata={"x": 1}) is False


class TestCountAndClear:
    def test_count(self) -> None:
        store = NumpyVectorStore(dimension=4)
        assert store.count() == 0
        store.add("a", np.ones(4, dtype=np.float32))
        store.add("b", np.ones(4, dtype=np.float32))
        assert store.count() == 2

    def test_clear(self) -> None:
        store = NumpyVectorStore(dimension=4)
        for i in range(5):
            store.add(f"v{i}", np.ones(4, dtype=np.float32))
        store.clear()
        assert store.count() == 0


class TestDimensionValidation:
    def test_wrong_dimension_raises(self) -> None:
        store = NumpyVectorStore(dimension=4)
        with pytest.raises(ValueError, match="dimension"):
            store.add("bad", np.ones(8, dtype=np.float32))

    def test_wrong_dimension_on_update(self) -> None:
        store = NumpyVectorStore(dimension=4)
        store.add("ok", np.ones(4, dtype=np.float32))
        with pytest.raises(ValueError, match="dimension"):
            store.update("ok", vector=np.ones(16, dtype=np.float32))


class TestPersistence:
    def test_save_and_load(self, tmp_path: os.PathLike) -> None:
        db = str(tmp_path / "vec.db")
        store = NumpyVectorStore(dimension=8)
        store.add_text("a", "alpha", metadata={"rank": 1})
        store.add_text("b", "beta", metadata={"rank": 2})
        store.save(db)

        store2 = NumpyVectorStore(dimension=8)
        loaded = store2.load(db)
        assert loaded == 2
        assert store2.count() == 2
        entry = store2.get("a")
        assert entry is not None
        assert entry.text == "alpha"
        assert entry.metadata == {"rank": 1}

    def test_persistence_roundtrip_search(self, tmp_path: os.PathLike) -> None:
        db = str(tmp_path / "rt.db")
        s1 = NumpyVectorStore(dimension=32)
        s1.add_text("x", "hello world")
        s1.add_text("y", "goodbye world")
        s1.save(db)

        s2 = NumpyVectorStore(dimension=32)
        s2.load(db)
        results = s2.search_text("hello world", top_k=1)
        assert results[0][0] == "x"
        assert results[0][1] > 0.99

    def test_auto_load_on_init(self, tmp_path: os.PathLike) -> None:
        db = str(tmp_path / "auto.db")
        s1 = NumpyVectorStore(dimension=16)
        s1.add_text("z", "test")
        s1.save(db)

        s2 = NumpyVectorStore(dimension=16, db_path=db)
        assert s2.count() == 1

    def test_incremental_persist(self, tmp_path: os.PathLike) -> None:
        db = str(tmp_path / "inc.db")
        store = NumpyVectorStore(dimension=8, db_path=db)
        store.add_text("a", "alpha")
        store.add_text("b", "beta")
        store.remove("a")

        fresh = NumpyVectorStore(dimension=8, db_path=db)
        assert fresh.count() == 1
        assert fresh.get("a") is None
        assert fresh.get("b") is not None


class TestLargeStore:
    def test_large_store_search(self) -> None:
        store = NumpyVectorStore(dimension=64)
        texts: dict[str, str] = {}
        for i in range(1000):
            t = f"document number {i} about topic {i % 7}"
            texts[f"doc{i}"] = t
            store.add_text(f"doc{i}", t)

        assert store.count() == 1000
        # Search with exact stored text → guaranteed top-1 match
        results = store.search_text(texts["doc42"], top_k=5)
        assert len(results) == 5
        assert results[0][0] == "doc42"
        assert results[0][1] > 0.99


class TestStats:
    def test_stats(self) -> None:
        store = NumpyVectorStore(dimension=16)
        store.add_text("a", "hello")
        store.add_text("b", "world")

        stats = store.get_stats()
        assert stats["count"] == 2
        assert stats["dimension"] == 16
        assert stats["memory_bytes"] > 0
        assert 0.9 < stats["avg_norm"] < 1.1
        assert stats["persistent"] is False

    def test_stats_empty(self) -> None:
        store = NumpyVectorStore(dimension=8)
        stats = store.get_stats()
        assert stats["count"] == 0
        assert stats["avg_norm"] == 0.0


class TestConcurrency:
    def test_concurrent_adds(self) -> None:
        store = NumpyVectorStore(dimension=32)
        errors: list[Exception] = []

        def _add_batch(start: int) -> None:
            try:
                for i in range(100):
                    store.add_text(f"t{start + i}", f"text {start + i}")
            except Exception as exc:  # noqa: BLE001
                errors.append(exc)

        threads = [threading.Thread(target=_add_batch, args=(i * 100,)) for i in range(5)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        assert errors == []
        assert store.count() == 500


class TestCosineSimilarityMath:
    def test_identical_vectors_similarity_one(self) -> None:
        store = NumpyVectorStore(dimension=4)
        v = np.array([1, 2, 3, 4], dtype=np.float32)
        v = v / np.linalg.norm(v)
        store.add("a", v)
        results = store.search(v, top_k=1)
        assert abs(results[0][1] - 1.0) < 1e-5

    def test_orthogonal_vectors_similarity_zero(self) -> None:
        store = NumpyVectorStore(dimension=4)
        v1 = np.array([1, 0, 0, 0], dtype=np.float32)
        v2 = np.array([0, 1, 0, 0], dtype=np.float32)
        store.add("a", v1)
        results = store.search(v2, top_k=1)
        assert abs(results[0][1]) < 1e-5

    def test_opposite_vectors_similarity_negative(self) -> None:
        store = NumpyVectorStore(dimension=4)
        v = np.array([1, 0, 0, 0], dtype=np.float32)
        store.add("a", v)
        results = store.search(-v, top_k=1, min_similarity=-1.0)
        assert results[0][1] < -0.99
