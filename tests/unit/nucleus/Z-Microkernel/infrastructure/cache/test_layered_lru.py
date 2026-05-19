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
# Test Layered Lru ≡ Test
# 内涵 ≝ {Test, Layered, Lru}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestLayeredLru)}
# 功能 ⊢ {Test_Layered, Layered_Lru, Lru_Init}
# =============================================================================

from nucleus.Z_Microkernel.infrastructure.cache.layered_lru import LayeredLRUCache


def test_lru_eviction():
    cache = LayeredLRUCache(max_items=3, mem_limit_mb=float("inf"))
    cache.put("a", 1)
    cache.put("b", 2)
    cache.put("c", 3)

    # 访问 a，使其变新
    assert cache.get("a") == 1

    # 加入 d，应该淘汰最老的 b
    cache.put("d", 4)
    assert cache.get("b") is None
    assert cache.get("a") == 1
    assert cache.get("d") == 4


def test_lru_memory_shield(monkeypatch):
    """验证当内存超标时，LRU 会强制淘汰。"""

    # 正常使用时，内存不超标
    import psutil

    class NormalMem:
        rss = 5 * 1024 * 1024  # 5MB

    class NormalProcess:
        def memory_info(self):
            return NormalMem()

    monkeypatch.setattr(psutil, "Process", lambda: NormalProcess())

    cache = LayeredLRUCache(max_items=100, mem_limit_mb=10.0)
    for i in range(10):
        cache.put(f"k{i}", i)

    assert cache.stats()["size"] == 10

    # Mock 内存使用量超标
    class HighMem:
        rss = 20 * 1024 * 1024  # 20MB

    class HighProcess:
        def memory_info(self):
            return HighMem()

    monkeypatch.setattr(psutil, "Process", lambda: HighProcess())

    # 触发保护
    cache.put("trigger", 99)

    # 验证强制淘汰 (淘汰了 30% 即 3 条，加上新放进来的 1 条)
    # 原来 10 条，减 3 + 1 = 8 条
    assert cache.stats()["size"] == 8
