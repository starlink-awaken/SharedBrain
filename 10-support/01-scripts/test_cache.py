#!/usr/bin/env python3
"""
Test the effectiveness of @lru_cache optimization for resolve_layer.
"""

import sys
import time
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

from synapse import (
    get_md_files,
    parse_layermap,
    resolve_layer,
    _resolve_layer_cached,
    ROOT_DIR
)


def test_cache_effectiveness():
    """Test how effective the LRU cache is."""
    print("="*70)
    print("🧪 TESTING @lru_cache EFFECTIVENESS")
    print("="*70)
    
    # Get all files
    files = get_md_files()
    layer_map = parse_layermap()
    
    print(f"\nFiles: {len(files)}")
    print(f"Layer map entries: {len(layer_map)}")
    
    # Get all relative paths
    rel_paths = [str(f.relative_to(ROOT_DIR)) for f in files]
    
    # Test 1: First pass (cold cache)
    print("\n--- First Pass (Cold Cache) ---")
    start = time.perf_counter()
    layers_1 = [resolve_layer(path, layer_map) for path in rel_paths]
    time_1 = time.perf_counter() - start
    print(f"Time: {time_1:.4f}s ({time_1*1000:.2f}ms)")
    print(f"Cache info: {_resolve_layer_cached.cache_info()}")
    
    # Test 2: Second pass (warm cache)
    print("\n--- Second Pass (Warm Cache) ---")
    start = time.perf_counter()
    layers_2 = [resolve_layer(path, layer_map) for path in rel_paths]
    time_2 = time.perf_counter() - start
    print(f"Time: {time_2:.4f}s ({time_2*1000:.2f}ms)")
    print(f"Cache info: {_resolve_layer_cached.cache_info()}")
    
    # Verify results are identical
    assert layers_1 == layers_2, "Results should be identical!"
    
    # Calculate speedup
    speedup = time_1 / time_2 if time_2 > 0 else float('inf')
    
    print("\n" + "="*70)
    print("📊 CACHE EFFECTIVENESS")
    print("="*70)
    print(f"Cold cache: {time_1:.4f}s ({time_1*1000:.2f}ms)")
    print(f"Warm cache: {time_2:.4f}s ({time_2*1000:.2f}ms)")
    print(f"Speedup:    {speedup:.2f}x")
    
    cache_info = _resolve_layer_cached.cache_info()
    hit_rate = cache_info.hits / (cache_info.hits + cache_info.misses) * 100 if cache_info.misses > 0 else 0
    
    print(f"\nCache Statistics:")
    print(f"  Hits:       {cache_info.hits}")
    print(f"  Misses:     {cache_info.misses}")
    print(f"  Hit Rate:   {hit_rate:.1f}%")
    print(f"  Size:       {cache_info.currsize}/{cache_info.maxsize}")
    
    if speedup >= 10:
        print(f"\n✅ Cache is HIGHLY EFFECTIVE (>{speedup:.0f}x speedup)")
    elif speedup >= 3:
        print(f"\n✅ Cache is EFFECTIVE ({speedup:.1f}x speedup)")
    elif speedup >= 1.5:
        print(f"\n⚠️  Cache is MODERATELY EFFECTIVE ({speedup:.1f}x speedup)")
    else:
        print(f"\n❌ Cache shows minimal benefit ({speedup:.1f}x speedup)")
    
    print("="*70)


if __name__ == "__main__":
    test_cache_effectiveness()
