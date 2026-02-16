#!/usr/bin/env python3
"""
Performance benchmark for synapse.py parallelization.

Compares sequential vs parallel file scanning performance.
"""

import sys
import time
from pathlib import Path

# Add script directory to path
SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

from synapse import (
    get_md_files, 
    parse_layermap, 
    scan_all_files,
    ROOT_DIR
)
from performance_utils import PerformanceTimer, print_performance_summary


def benchmark_scan(parallel: bool, max_workers: int = 4, iterations: int = 3):
    """Benchmark the scan_all_files function.
    
    Args:
        parallel: Enable parallel processing
        max_workers: Number of worker threads
        iterations: Number of benchmark iterations
    
    Returns:
        tuple: (avg_time, min_time, max_time)
    """
    print(f"\n{'='*70}")
    mode = f"PARALLEL (workers={max_workers})" if parallel else "SEQUENTIAL"
    print(f"Benchmarking: {mode}")
    print(f"{'='*70}")
    
    # Get files and layer map once
    files = get_md_files()
    layer_map = parse_layermap()
    
    print(f"Files to process: {len(files)}")
    print(f"Running {iterations} iterations...\n")
    
    times = []
    
    for i in range(iterations):
        print(f"  Iteration {i+1}/{iterations}...", end=" ", flush=True)
        
        start = time.perf_counter()
        result = scan_all_files(files, layer_map, parallel=parallel, max_workers=max_workers)
        elapsed = time.perf_counter() - start
        
        times.append(elapsed)
        print(f"{elapsed:.3f}s (nodes: {len(result['nodes'])}, edges: {len(result['edges'])})")
    
    avg_time = sum(times) / len(times)
    min_time = min(times)
    max_time = max(times)
    
    print(f"\nResults:")
    print(f"  Average: {avg_time:.3f}s")
    print(f"  Min:     {min_time:.3f}s")
    print(f"  Max:     {max_time:.3f}s")
    
    return avg_time, min_time, max_time


def main():
    """Run comprehensive performance benchmarks."""
    print(f"\n{'='*70}")
    print("⚡ SYNAPSE PERFORMANCE BENCHMARK")
    print(f"{'='*70}")
    print(f"Root directory: {ROOT_DIR}")
    
    iterations = 3
    
    # Benchmark sequential
    seq_avg, seq_min, seq_max = benchmark_scan(
        parallel=False, 
        iterations=iterations
    )
    
    # Benchmark parallel (4 workers)
    par4_avg, par4_min, par4_max = benchmark_scan(
        parallel=True, 
        max_workers=4, 
        iterations=iterations
    )
    
    # Benchmark parallel (8 workers)
    par8_avg, par8_min, par8_max = benchmark_scan(
        parallel=True, 
        max_workers=8, 
        iterations=iterations
    )
    
    # Calculate speedup
    speedup_4 = seq_avg / par4_avg
    speedup_8 = seq_avg / par8_avg
    
    # Summary
    print(f"\n{'='*70}")
    print("📊 PERFORMANCE COMPARISON")
    print(f"{'='*70}")
    print(f"\nSequential:      {seq_avg:.3f}s (baseline)")
    print(f"Parallel (4w):   {par4_avg:.3f}s (speedup: {speedup_4:.2f}x)")
    print(f"Parallel (8w):   {par8_avg:.3f}s (speedup: {speedup_8:.2f}x)")
    
    # Efficiency analysis
    efficiency_4 = (speedup_4 / 4) * 100
    efficiency_8 = (speedup_8 / 8) * 100
    
    print(f"\nParallel Efficiency:")
    print(f"  4 workers: {efficiency_4:.1f}%")
    print(f"  8 workers: {efficiency_8:.1f}%")
    
    # Recommendation
    print(f"\n{'='*70}")
    print("💡 RECOMMENDATION")
    print(f"{'='*70}")
    
    if speedup_4 >= 2.0:
        print("✅ Parallelization is HIGHLY EFFECTIVE")
        print(f"   Recommended: Use parallel mode with {4 if speedup_4 >= speedup_8 else 8} workers")
    elif speedup_4 >= 1.3:
        print("✅ Parallelization is EFFECTIVE")
        print(f"   Recommended: Use parallel mode with 4 workers")
    elif speedup_4 >= 1.1:
        print("⚠️  Parallelization shows MODEST improvement")
        print("   Parallel mode may be beneficial for large workloads")
    else:
        print("❌ Parallelization shows MINIMAL improvement")
        print("   Sequential mode recommended (overhead too high)")
    
    print(f"\n{'='*70}\n")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nBenchmark interrupted by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Benchmark failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
