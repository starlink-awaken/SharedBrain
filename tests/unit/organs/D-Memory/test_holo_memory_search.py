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
# Test Holo Memory Search ≡ Test
# 内涵 ≝ {Test, Holo, Memory, Search}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, TestHoloMemorySearch)}
# 功能 ⊢ {Test_Holo, Holo_Memory, Memory_Init}
# =============================================================================

import sys
from pathlib import Path

import pytest

# ── 标准导入 ─────────────────────────────────────────────────

# 由于 conftest.py 已经配置了 sys.path，我们可以直接导入
try:
    from holo_memory import HoloMemory
except ImportError:
    # 兼容性回退
    root_path = Path(__file__).parent.parent.parent.parent.parent
    memory_path = root_path / "organs/D-Memory/organs"
    if str(memory_path) not in sys.path:
        sys.path.insert(0, str(memory_path))
    from holo_memory import HoloMemory


@pytest.fixture
def memory(tmp_path):
    # Use a temporary database for testing
    test_db = str(tmp_path / "test_memory.db")

    mem = HoloMemory(db_path=test_db)
    yield mem
    # Cleanup handled by tmp_path


def test_keyword_search(memory):
    # Write some data
    memory.write("bos://test/1", "The quick brown fox jumps over the lazy dog", sacred=True)
    memory.write("bos://test/2", "A fast brown fox", sacred=True)
    memory.write("bos://test/3", "Something completely different", sacred=True)

    # Consolidate to move from working memory to LTM (and FTS)
    memory.consolidate("bos://test/1")
    memory.consolidate("bos://test/2")
    memory.consolidate("bos://test/3")

    # Search
    results = memory.keyword_search("brown fox")
    assert len(results) == 2
    keys = [r["key"] for r in results]
    assert "bos://test/1" in keys
    assert "bos://test/2" in keys


def test_semantic_search(memory):
    # Ensure numpy is available
    try:
        import numpy as np
    except ImportError:
        pytest.skip("numpy not installed, skipping semantic search test")

    # Mock EmbeddingEngine BEFORE consolidate so vectors are stored during consolidation
    try:
        import sentence_transformers  # noqa: F401
    except ImportError:
        from embedding_engine import EmbeddingEngine

        class MockModel:
            def encode(self, text):
                if "fruit" in text.lower() or "apple" in text.lower() or "banana" in text.lower():
                    return np.array([1.0, 0.0, 0.0], dtype=np.float32)
                elif "car" in text.lower() or "vehicle" in text.lower():
                    return np.array([0.0, 1.0, 0.0], dtype=np.float32)
                else:
                    return np.array([0.0, 0.0, 1.0], dtype=np.float32)

        EmbeddingEngine()._model = MockModel()

    # Write some data
    memory.write("bos://test/apple", "Apple is a fruit.", sacred=True)
    memory.write("bos://test/car", "A car is a vehicle with four wheels.", sacred=True)
    memory.write("bos://test/banana", "Banana is also a fruit, yellow in color.", sacred=True)

    # Consolidate — vectors are embedded using the mock engine above
    memory.consolidate("bos://test/apple")
    memory.consolidate("bos://test/car")
    memory.consolidate("bos://test/banana")

    # Semantic search for "fruit"
    results = memory.semantic_search("fruit", limit=2)

    if not results:
        pytest.fail("Semantic search returned empty results even with mock")
    assert len(results) == 2
    keys = [r["key"] for r in results]
    assert "bos://test/apple" in keys
    assert "bos://test/banana" in keys
    assert "bos://test/car" not in keys
