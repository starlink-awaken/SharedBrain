#!/usr/bin/env python3
"""
Performance monitoring utilities for SharedBrain scripts.

Provides decorators and utilities for tracking execution time and performance metrics.
"""

import time
import logging
from functools import wraps
from typing import Callable, Any, Dict

# Setup logger
logger = logging.getLogger(__name__)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Global performance metrics storage
_performance_metrics: Dict[str, list] = {}


def monitor_performance(func: Callable) -> Callable:
    """Decorator to monitor function execution time.
    
    Usage:
        @monitor_performance
        def my_function():
            pass
    
    Results are logged and stored in _performance_metrics.
    """
    @wraps(func)
    def wrapper(*args, **kwargs) -> Any:
        start_time = time.perf_counter()
        
        try:
            result = func(*args, **kwargs)
            elapsed = time.perf_counter() - start_time
            
            # Log performance
            logger.info(
                f"⚡ {func.__name__} completed in {elapsed:.3f}s "
                f"({elapsed*1000:.1f}ms)"
            )
            
            # Store metric
            if func.__name__ not in _performance_metrics:
                _performance_metrics[func.__name__] = []
            _performance_metrics[func.__name__].append(elapsed)
            
            return result
            
        except Exception as e:
            elapsed = time.perf_counter() - start_time
            logger.error(
                f"❌ {func.__name__} failed after {elapsed:.3f}s: {e}"
            )
            raise
    
    return wrapper


def get_performance_metrics() -> Dict[str, Dict[str, float]]:
    """Get aggregated performance metrics for all monitored functions.
    
    Returns:
        dict: Function name -> {avg, min, max, total, count}
    """
    metrics = {}
    
    for func_name, times in _performance_metrics.items():
        if not times:
            continue
            
        metrics[func_name] = {
            "avg": sum(times) / len(times),
            "min": min(times),
            "max": max(times),
            "total": sum(times),
            "count": len(times),
        }
    
    return metrics


def reset_performance_metrics() -> None:
    """Reset all stored performance metrics."""
    global _performance_metrics
    _performance_metrics = {}


def print_performance_summary() -> None:
    """Print a formatted summary of all performance metrics."""
    metrics = get_performance_metrics()
    
    if not metrics:
        print("No performance metrics collected.")
        return
    
    print("\n" + "="*70)
    print("⚡ PERFORMANCE SUMMARY")
    print("="*70)
    
    for func_name, stats in sorted(metrics.items()):
        print(f"\n{func_name}:")
        print(f"  Average: {stats['avg']:.3f}s ({stats['avg']*1000:.1f}ms)")
        print(f"  Min:     {stats['min']:.3f}s ({stats['min']*1000:.1f}ms)")
        print(f"  Max:     {stats['max']:.3f}s ({stats['max']*1000:.1f}ms)")
        print(f"  Total:   {stats['total']:.3f}s")
        print(f"  Calls:   {stats['count']}")
    
    print("\n" + "="*70)


class PerformanceTimer:
    """Context manager for timing code blocks.
    
    Usage:
        with PerformanceTimer("My Operation"):
            # code to time
            pass
    """
    
    def __init__(self, name: str, verbose: bool = True):
        self.name = name
        self.verbose = verbose
        self.start_time = None
        self.elapsed = None
    
    def __enter__(self):
        self.start_time = time.perf_counter()
        if self.verbose:
            print(f"⏱️  Starting: {self.name}")
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.elapsed = time.perf_counter() - self.start_time
        
        if exc_type is None:
            if self.verbose:
                print(
                    f"✅ {self.name} completed in {self.elapsed:.3f}s "
                    f"({self.elapsed*1000:.1f}ms)"
                )
        else:
            if self.verbose:
                print(
                    f"❌ {self.name} failed after {self.elapsed:.3f}s"
                )
        
        return False  # Don't suppress exceptions


if __name__ == "__main__":
    # Demo
    @monitor_performance
    def example_function():
        time.sleep(0.1)
        return "done"
    
    # Run multiple times
    for _ in range(3):
        example_function()
    
    # Show summary
    print_performance_summary()
    
    # Context manager demo
    with PerformanceTimer("Custom operation"):
        time.sleep(0.05)
