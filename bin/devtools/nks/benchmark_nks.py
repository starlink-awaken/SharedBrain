from __future__ import annotations

"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: '@Builder'
Layer: L2
Constraint: "Benchmark NKS performance on real B-OS codebase"
Summary: "NKS Benchmark Tool - Measure and validate Enhanced NKS performance"
Tags:
- benchmark
- nks
- performance
- testing
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Benchmark Nks ≡ Module
# 内涵 ≝ {Benchmark, Nks}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, BenchmarkNks)}
# 功能 ⊢ {Benchmark_Nks, Init_Benchmark, Validate_Nks}
# =============================================================================

"""
NKS Benchmark Tool - Measure and validate Enhanced NKS performance on real B-OS codebase.

This tool benchmarks:
1. Extraction performance (sequential vs parallel)
2. Indexing performance (full vs incremental)
3. Query performance (cold vs warm cache)
4. Memory usage during operations

Usage:
    python3 bin/devtools/benchmark_nks.py --all
    python3 bin/devtools/benchmark_nks.py --extraction --parallel-workers 8
    python3 bin/devtools/benchmark_nks.py --output report.json
"""

import argparse
import gc
import hashlib
import json
import os
import random
import sys
import tempfile
import time
import tracemalloc
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path
from statistics import mean, median
from typing import Any

# Setup paths
ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "organs" / "D-Memory" / "organs" / "nks"))
sys.path.insert(0, str(ROOT / "nucleus" / "Z-Microkernel" / "organs"))
sys.path.insert(0, str(ROOT / "nucleus" / "Z-Spore" / "init"))

# NKS Imports
import click

from organs.D_Memory.organs.nks.graph_store import (
    Entity,
    GraphStore,
)
from organs.D_Memory.organs.nks.query_engine import GraphQueryEngine
from organs.D_Memory.organs.nks.tree_sitter_extractor import TreeSitterExtractor

# =============================================================================
# Data Classes for Benchmark Results
# =============================================================================


@dataclass
class SystemInfo:
    """System information for benchmark context."""

    cpu_count: int
    memory_gb: float
    python_version: str
    platform: str


@dataclass
class DatasetInfo:
    """Dataset information."""

    total_files: int
    total_size_mb: float
    avg_file_size_kb: float
    languages: dict[str, int] = field(default_factory=dict)


@dataclass
class ExtractionResult:
    """Extraction benchmark result."""

    time_s: float
    files_per_sec: float
    total_entities: int
    total_relations: int
    speedup: float = 1.0
    memory_peak_mb: float = 0.0


@dataclass
class IndexingResult:
    """Indexing benchmark result."""

    time_s: float
    entities_per_sec: float
    speedup: float = 1.0


@dataclass
class QueryResult:
    """Query benchmark result."""

    cold_ms: float
    warm_ms: float
    cache_speedup: float = 1.0


@dataclass
class MemoryResult:
    """Memory benchmark result."""

    peak_mb: float
    per_1000_entities_mb: float
    graph_size_mb: float


@dataclass
class BenchmarkReport:
    """Complete benchmark report."""

    timestamp: str
    system_info: SystemInfo
    dataset: DatasetInfo
    extraction: dict[str, ExtractionResult]
    indexing: dict[str, IndexingResult]
    queries: dict[str, QueryResult]
    memory: MemoryResult

    def to_dict(self) -> dict[str, Any]:
        """Convert report to dictionary."""
        return {
            "timestamp": self.timestamp,
            "system_info": asdict(self.system_info),
            "dataset": asdict(self.dataset),
            "extraction": {
                k: asdict(v) if isinstance(v, ExtractionResult) else v
                for k, v in self.extraction.items()
            },
            "indexing": {
                k: asdict(v) if isinstance(v, IndexingResult) else v
                for k, v in self.indexing.items()
            },
            "queries": {
                k: asdict(v) if isinstance(v, QueryResult) else v for k, v in self.queries.items()
            },
            "memory": asdict(self.memory),
        }


# =============================================================================
# Benchmark Runner
# =============================================================================


class NKSBenchmark:
    """NKS Performance Benchmark Suite."""

    def __init__(self, root_dir: Path, output_dir: Path | None = None):
        """Initialize benchmark suite.

        Args:
            root_dir: Root directory of codebase to benchmark
            output_dir: Directory for output files
        """
        self.root_dir = root_dir
        self.output_dir = output_dir or Path(".")
        self.extractor = TreeSitterExtractor()

        # Find all Python files
        self.python_files = list(root_dir.rglob("*.py"))
        # Filter out common non-source directories
        self.python_files = [
            f
            for f in self.python_files
            if not any(
                part.startswith(".") or part in ["__pycache__", "venv", ".venv", "node_modules"]
                for part in f.parts
            )
        ]

        # Temporary database for benchmarks
        self.temp_dir = tempfile.mkdtemp(prefix="nks_benchmark_")
        self.db_path = Path(self.temp_dir) / "benchmark.db"

    def _get_system_info(self) -> SystemInfo:
        """Gather system information."""
        import platform

        # Get memory info
        memory_gb = 0.0
        try:
            import psutil

            mem = psutil.virtual_memory()
            memory_gb = mem.total / (1024**3)
        except ImportError:
            # Fallback: try reading from /proc/meminfo on Linux
            try:
                with open("/proc/meminfo") as f:
                    for line in f:
                        if line.startswith("MemTotal:"):
                            kb = int(line.split()[1])
                            memory_gb = kb / (1024 * 1024)
                            break
            except Exception:  # noqa: BLE001
                pass

        return SystemInfo(
            cpu_count=os.cpu_count() or 1,
            memory_gb=round(memory_gb, 2),
            python_version=f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}",
            platform=platform.platform(),
        )

    def _get_dataset_info(self) -> DatasetInfo:
        """Gather dataset information."""
        total_size = sum(f.stat().st_size for f in self.python_files if f.exists())
        total_size_mb = total_size / (1024 * 1024)
        avg_size_kb = (total_size / len(self.python_files)) / 1024 if self.python_files else 0

        # Count by language (just Python for now)
        languages = {"python": len(self.python_files)}

        return DatasetInfo(
            total_files=len(self.python_files),
            total_size_mb=round(total_size_mb, 2),
            avg_file_size_kb=round(avg_size_kb, 2),
            languages=languages,
        )

    def _measure_memory(self, func: Callable, *args, **kwargs) -> tuple[Any, float]:
        """Measure peak memory usage of a function.

        Returns:
            Tuple of (result, peak_memory_mb)
        """
        gc.collect()
        tracemalloc.start()

        result = func(*args, **kwargs)

        current, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()

        return (result, peak / (1024 * 1024))  # Convert to MB

    def _measure_time(self, func: Callable, *args, **kwargs) -> tuple[Any, float]:
        """Measure execution time of a function.

        Returns:
            Tuple of (result, time_seconds)
        """
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed = time.perf_counter() - start
        return result, elapsed

    def benchmark_sequential_extraction(self, sample_size: int | None = None) -> ExtractionResult:
        """Benchmark sequential extraction.

        Args:
            sample_size: Number of files to sample (None for all)

        Returns:
            ExtractionResult with metrics
        """
        files = self.python_files
        if sample_size:
            files = files[:sample_size]

        total_entities = 0
        total_relations = 0

        gc.collect()
        tracemalloc.start()
        start = time.perf_counter()

        for file_path in files:
            try:
                content = file_path.read_text(encoding="utf-8", errors="ignore")
                result = self.extractor.extract_from_file(content, str(file_path), "python")
                total_entities += len(result.entities)
                total_relations += len(result.relations)
            except Exception as e:  # noqa: BLE001
                if os.environ.get("BOS_DEBUG"):
                    click.echo(f"  Error extracting {file_path}: {e}")

        elapsed = time.perf_counter() - start
        current, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()

        return ExtractionResult(
            time_s=round(elapsed, 2),
            files_per_sec=round(len(files) / elapsed, 2) if elapsed > 0 else 0,
            total_entities=total_entities,
            total_relations=total_relations,
            memory_peak_mb=round(peak / (1024 * 1024), 2),
        )

    def _extract_file_worker(self, file_path: Path) -> tuple[int, int]:
        """Worker function for parallel extraction.

        Returns:
            Tuple of (entity_count, relation_count)
        """
        try:
            content = file_path.read_text(encoding="utf-8", errors="ignore")
            result = self.extractor.extract_from_file(content, str(file_path), "python")
            return len(result.entities), len(result.relations)
        except Exception:  # noqa: BLE001
            return 0, 0

    def benchmark_parallel_extraction(
        self, workers: int, sample_size: int | None = None
    ) -> ExtractionResult:
        """Benchmark parallel extraction with specified workers.

        Args:
            workers: Number of parallel workers
            sample_size: Number of files to sample (None for all)

        Returns:
            ExtractionResult with metrics
        """
        files = self.python_files
        if sample_size:
            files = files[:sample_size]

        gc.collect()
        tracemalloc.start()
        start = time.perf_counter()

        total_entities = 0
        total_relations = 0

        # Use ThreadPoolExecutor (I/O bound with regex parsing)
        with ThreadPoolExecutor(max_workers=workers) as executor:
            results = list(executor.map(self._extract_file_worker, files))

        for entities, relations in results:
            total_entities += entities
            total_relations += relations

        elapsed = time.perf_counter() - start
        current, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()

        return ExtractionResult(
            time_s=round(elapsed, 2),
            files_per_sec=round(len(files) / elapsed, 2) if elapsed > 0 else 0,
            total_entities=total_entities,
            total_relations=total_relations,
            memory_peak_mb=round(peak / (1024 * 1024), 2),
        )

    def benchmark_full_indexing(self) -> IndexingResult:
        """Benchmark full indexing of all files.

        Returns:
            IndexingResult with metrics
        """
        # Clean up any existing database
        if self.db_path.exists():
            self.db_path.unlink()

        store = GraphStore(db_path=str(self.db_path))

        total_entities = 0

        def index_all():
            nonlocal total_entities
            for file_path in self.python_files:
                try:
                    content = file_path.read_text(encoding="utf-8", errors="ignore")
                    result = self.extractor.extract_from_file(content, str(file_path), "python")

                    # Store entities
                    for candidate in result.entities:
                        entity_id = hashlib.sha256(
                            f"{candidate.source_file}:{candidate.name}".encode()
                        ).hexdigest()[:16]

                        entity = Entity(
                            entity_id=entity_id,
                            name=candidate.name,
                            properties=candidate.properties,
                            source_files=[candidate.source_file],
                        )
                        store.add_entity(entity)
                        total_entities += 1

                except Exception as e:  # noqa: BLE001
                    if os.environ.get("BOS_DEBUG"):
                        click.echo(f"  Error indexing {file_path}: {e}")

        _, elapsed = self._measure_time(index_all)

        return IndexingResult(
            time_s=round(elapsed, 2),
            entities_per_sec=round(total_entities / elapsed, 2) if elapsed > 0 else 0,
        )

    def benchmark_incremental_indexing(self, change_pct: float = 0.1) -> IndexingResult:
        """Benchmark incremental indexing with changed files.

        Args:
            change_pct: Percentage of files to "change" (0.0-1.0)

        Returns:
            IndexingResult with metrics
        """
        store = GraphStore(db_path=str(self.db_path))

        # Select random files to "change"
        num_changed = max(1, int(len(self.python_files) * change_pct))
        changed_files = random.sample(self.python_files, min(num_changed, len(self.python_files)))

        total_entities = 0

        def index_incremental():
            nonlocal total_entities
            for file_path in changed_files:
                try:
                    content = file_path.read_text(encoding="utf-8", errors="ignore")
                    result = self.extractor.extract_from_file(content, str(file_path), "python")

                    # Store entities (simulating incremental update)
                    for candidate in result.entities:
                        entity_id = hashlib.sha256(
                            f"{candidate.source_file}:{candidate.name}".encode()
                        ).hexdigest()[:16]

                        entity = Entity(
                            entity_id=entity_id,
                            name=candidate.name,
                            properties=candidate.properties,
                            source_files=[candidate.source_file],
                        )
                        store.add_entity(entity)
                        total_entities += 1

                except Exception as e:  # noqa: BLE001
                    if os.environ.get("BOS_DEBUG"):
                        click.echo(f"  Error indexing {file_path}: {e}")

        _, elapsed = self._measure_time(index_incremental)

        return IndexingResult(
            time_s=round(elapsed, 2),
            entities_per_sec=round(total_entities / elapsed, 2) if elapsed > 0 else 0,
        )

    def benchmark_queries(self) -> dict[str, QueryResult]:
        """Benchmark various query types.

        Returns:
            Dictionary of query name -> QueryResult
        """
        store = GraphStore(db_path=str(self.db_path))
        query_engine = GraphQueryEngine(graph_store=store)

        results = {}

        # Get some entities to query
        all_entities = store.search_entities(name_pattern="%", limit=100)
        if len(all_entities) < 2:
            click.echo("  Warning: Not enough entities for query benchmarks")
            return results

        # Benchmark 1: Entity Lookup
        entity_id = all_entities[0].entity_id

        def lookup_entity():
            return store.get_entity(entity_id)

        # Cold run
        _, cold_time = self._measure_time(lookup_entity)

        # Warm runs
        warm_times = []
        for _ in range(5):
            _, t = self._measure_time(lookup_entity)
            warm_times.append(t)

        results["entity_lookup"] = QueryResult(
            cold_ms=round(cold_time * 1000, 2),
            warm_ms=round(median(warm_times) * 1000, 2),
            cache_speedup=round(cold_time / median(warm_times), 2) if warm_times else 1.0,
        )

        # Benchmark 2: Search Entities
        def search_entities():
            return store.search_entities(name_pattern="%", limit=100)

        _, cold_time = self._measure_time(search_entities)

        warm_times = []
        for _ in range(5):
            _, t = self._measure_time(search_entities)
            warm_times.append(t)

        results["entity_search"] = QueryResult(
            cold_ms=round(cold_time * 1000, 2),
            warm_ms=round(median(warm_times) * 1000, 2),
            cache_speedup=round(cold_time / median(warm_times), 2) if warm_times else 1.0,
        )

        # Benchmark 3: Call Graph (if enough entities)
        if len(all_entities) >= 3:
            center_id = all_entities[0].entity_id

            def get_call_graph():
                try:
                    return query_engine.get_call_graph(center_id, depth=2, direction="both")
                except Exception:  # noqa: BLE001
                    return {}

            _, cold_time = self._measure_time(get_call_graph)

            warm_times = []
            for _ in range(5):
                _, t = self._measure_time(get_call_graph)
                warm_times.append(t)

            results["call_graph_depth2"] = QueryResult(
                cold_ms=round(cold_time * 1000, 2),
                warm_ms=round(median(warm_times) * 1000, 2),
                cache_speedup=round(cold_time / median(warm_times), 2) if warm_times else 1.0,
            )

        # Benchmark 4: Centrality Analysis
        def get_centrality():
            return query_engine.get_centrality_scores(top_n=20)

        _, cold_time = self._measure_time(get_centrality)

        warm_times = []
        for _ in range(3):  # Fewer runs - more expensive
            _, t = self._measure_time(get_centrality)
            warm_times.append(t)

        results["centrality_analysis"] = QueryResult(
            cold_ms=round(cold_time * 1000, 2),
            warm_ms=round(median(warm_times) * 1000, 2),
            cache_speedup=round(cold_time / median(warm_times), 2) if warm_times else 1.0,
        )

        # Benchmark 5: Orphan Finding
        def find_orphans():
            return query_engine.find_orphans()

        _, cold_time = self._measure_time(find_orphans)

        warm_times = []
        for _ in range(3):
            _, t = self._measure_time(find_orphans)
            warm_times.append(t)

        results["orphan_detection"] = QueryResult(
            cold_ms=round(cold_time * 1000, 2),
            warm_ms=round(median(warm_times) * 1000, 2),
            cache_speedup=round(cold_time / median(warm_times), 2) if warm_times else 1.0,
        )

        return results

    def benchmark_memory(self) -> MemoryResult:
        """Benchmark memory usage.

        Returns:
            MemoryResult with memory metrics
        """
        # Clean up and rebuild for memory benchmark
        if self.db_path.exists():
            self.db_path.unlink()

        gc.collect()
        tracemalloc.start()

        store = GraphStore(db_path=str(self.db_path))
        total_entities = 0

        for file_path in self.python_files:
            try:
                content = file_path.read_text(encoding="utf-8", errors="ignore")
                result = self.extractor.extract_from_file(content, str(file_path), "python")

                for candidate in result.entities:
                    entity_id = hashlib.sha256(
                        f"{candidate.source_file}:{candidate.name}".encode()
                    ).hexdigest()[:16]

                    entity = Entity(
                        entity_id=entity_id,
                        name=candidate.name,
                        properties=candidate.properties,
                        source_files=[candidate.source_file],
                    )
                    store.add_entity(entity)
                    total_entities += 1

            except Exception:  # noqa: BLE001
                pass

        current, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()

        peak_mb = peak / (1024 * 1024)
        per_1000 = (peak_mb / total_entities * 1000) if total_entities > 0 else 0

        # Get database size
        graph_size_mb = self.db_path.stat().st_size / (1024 * 1024) if self.db_path.exists() else 0

        return MemoryResult(
            peak_mb=round(peak_mb, 2),
            per_1000_entities_mb=round(per_1000, 4),
            graph_size_mb=round(graph_size_mb, 2),
        )

    def run_all_benchmarks(
        self,
        extraction: bool = True,
        indexing: bool = True,
        queries: bool = True,
        memory: bool = True,
        parallel_workers: list[int] | None = None,
        sample_size: int | None = None,
    ) -> BenchmarkReport:
        """Run all requested benchmarks.

        Args:
            extraction: Run extraction benchmarks
            indexing: Run indexing benchmarks
            queries: Run query benchmarks
            memory: Run memory benchmarks
            parallel_workers: List of worker counts for parallel extraction
            sample_size: Limit to sample_size files (for quick testing)

        Returns:
            BenchmarkReport with all results
        """
        parallel_workers = parallel_workers or [2, 4, 8]

        click.echo(f"\n{'='*60}")
        click.echo("NKS Performance Benchmark Suite")
        click.echo(f"{'='*60}")
        click.echo(f"Codebase: {self.root_dir}")
        click.echo(f"Files: {len(self.python_files)}")
        click.echo(f"Temp DB: {self.db_path}")

        system_info = self._get_system_info()
        click.echo(f"\nSystem: {system_info.cpu_count} CPUs, {system_info.memory_gb} GB RAM")

        dataset = self._get_dataset_info()
        click.echo(f"Dataset: {dataset.total_files} files, {dataset.total_size_mb} MB")

        report = BenchmarkReport(
            timestamp=datetime.now().isoformat(),
            system_info=system_info,
            dataset=dataset,
            extraction={},
            indexing={},
            queries={},
            memory=MemoryResult(peak_mb=0, per_1000_entities_mb=0, graph_size_mb=0),
        )

        # === Extraction Benchmarks ===
        if extraction:
            click.echo(f"\n{'='*60}")
            click.echo("EXTRACTION BENCHMARKS")
            click.echo(f"{'='*60}")

            click.echo("\n[1/4] Sequential extraction...")
            seq_result = self.benchmark_sequential_extraction(sample_size)
            report.extraction["sequential"] = seq_result
            click.echo(f"  Time: {seq_result.time_s}s")
            click.echo(f"  Throughput: {seq_result.files_per_sec} files/sec")
            click.echo(f"  Entities: {seq_result.total_entities}")
            click.echo(f"  Peak Memory: {seq_result.memory_peak_mb} MB")

            for workers in parallel_workers:
                click.echo(f"\n[2/4] Parallel extraction ({workers} workers)...")
                par_result = self.benchmark_parallel_extraction(workers, sample_size)
                par_result.speedup = round(seq_result.time_s / par_result.time_s, 2)
                report.extraction[f"parallel_{workers}"] = par_result
                click.echo(f"  Time: {par_result.time_s}s")
                click.echo(f"  Throughput: {par_result.files_per_sec} files/sec")
                click.echo(f"  Speedup: {par_result.speedup}x")
                click.echo(f"  Peak Memory: {par_result.memory_peak_mb} MB")

        # === Indexing Benchmarks ===
        if indexing:
            click.echo(f"\n{'='*60}")
            click.echo("INDEXING BENCHMARKS")
            click.echo(f"{'='*60}")

            click.echo("\n[1/2] Full index...")
            full_result = self.benchmark_full_indexing()
            report.indexing["full_index"] = full_result
            click.echo(f"  Time: {full_result.time_s}s")
            click.echo(f"  Entities/sec: {full_result.entities_per_sec}")

            click.echo("\n[2/2] Incremental index (10% changed)...")
            incr_result = self.benchmark_incremental_indexing(change_pct=0.1)
            incr_result.speedup = round(full_result.time_s / incr_result.time_s, 2)
            report.indexing["incremental_10pct"] = incr_result
            click.echo(f"  Time: {incr_result.time_s}s")
            click.echo(f"  Speedup vs full: {incr_result.speedup}x")

        # === Query Benchmarks ===
        if queries:
            click.echo(f"\n{'='*60}")
            click.echo("QUERY BENCHMARKS")
            click.echo(f"{'='*60}")

            query_results = self.benchmark_queries()
            report.queries = query_results

            for name, result in query_results.items():
                click.echo(f"\n[{name}]")
                click.echo(f"  Cold: {result.cold_ms}ms")
                click.echo(f"  Warm: {result.warm_ms}ms")
                click.echo(f"  Cache speedup: {result.cache_speedup}x")

        # === Memory Benchmarks ===
        if memory:
            click.echo(f"\n{'='*60}")
            click.echo("MEMORY BENCHMARKS")
            click.echo(f"{'='*60}")

            mem_result = self.benchmark_memory()
            report.memory = mem_result
            click.echo(f"\n  Peak Memory: {mem_result.peak_mb} MB")
            click.echo(f"  Per 1000 entities: {mem_result.per_1000_entities_mb} MB")
            click.echo(f"  Graph DB size: {mem_result.graph_size_mb} MB")

        # Cleanup
        if self.db_path.exists():
            self.db_path.unlink()

        return report


# =============================================================================
# Output Formatters
# =============================================================================


def format_console_report(report: BenchmarkReport) -> str:
    """Format benchmark report for console output.

    Args:
        report: BenchmarkReport to format

    Returns:
        Formatted string
    """
    lines = []
    lines.append("\n" + "=" * 70)
    lines.append("NKS BENCHMARK SUMMARY")
    lines.append("=" * 70)
    lines.append(f"Timestamp: {report.timestamp}")
    lines.append(f"System: {report.system_info.cpu_count} CPUs, {report.system_info.memory_gb} GB")
    lines.append(f"Python: {report.system_info.python_version}")
    lines.append(f"Dataset: {report.dataset.total_files} files ({report.dataset.total_size_mb} MB)")

    # Extraction Summary
    if report.extraction:
        lines.append("\n" + "-" * 70)
        lines.append("EXTRACTION PERFORMANCE")
        lines.append("-" * 70)
        lines.append(
            f"{'Mode':<20} {'Time (s)':<12} {'Files/sec':<12} {'Speedup':<10} {'Memory (MB)':<12}"
        )
        lines.append("-" * 70)

        for name, result in report.extraction.items():
            lines.append(
                f"{name:<20} {result.time_s:<12} {result.files_per_sec:<12} "
                f"{result.speedup:<10} {result.memory_peak_mb:<12}"
            )

    # Indexing Summary
    if report.indexing:
        lines.append("\n" + "-" * 70)
        lines.append("INDEXING PERFORMANCE")
        lines.append("-" * 70)
        lines.append(f"{'Mode':<20} {'Time (s)':<12} {'Entities/sec':<15} {'Speedup':<10}")
        lines.append("-" * 70)

        for name, result in report.indexing.items():
            lines.append(
                f"{name:<20} {result.time_s:<12} {result.entities_per_sec:<15} {result.speedup:<10}"
            )

    # Query Summary
    if report.queries:
        lines.append("\n" + "-" * 70)
        lines.append("QUERY PERFORMANCE (Cold vs Warm Cache)")
        lines.append("-" * 70)
        lines.append(f"{'Query Type':<25} {'Cold (ms)':<12} {'Warm (ms)':<12} {'Speedup':<10}")
        lines.append("-" * 70)

        for name, result in report.queries.items():
            lines.append(
                f"{name:<25} {result.cold_ms:<12} {result.warm_ms:<12} {result.cache_speedup:<10}"
            )

    # Memory Summary
    lines.append("\n" + "-" * 70)
    lines.append("MEMORY USAGE")
    lines.append("-" * 70)
    lines.append(f"  Peak Memory:        {report.memory.peak_mb} MB")
    lines.append(f"  Per 1000 Entities:  {report.memory.per_1000_entities_mb} MB")
    lines.append(f"  Graph DB Size:      {report.memory.graph_size_mb} MB")

    lines.append("\n" + "=" * 70)
    return "\n".join(lines)


def generate_markdown_report(report: BenchmarkReport) -> str:
    """Generate Markdown format report.

    Args:
        report: BenchmarkReport to format

    Returns:
        Markdown formatted string
    """
    lines = []
    lines.append("# NKS Performance Benchmark Report")
    lines.append("")
    lines.append(f"**Timestamp:** {report.timestamp}")
    lines.append("")

    # System Info
    lines.append("## System Information")
    lines.append("")
    lines.append(f"- **CPU Count:** {report.system_info.cpu_count}")
    lines.append(f"- **Memory:** {report.system_info.memory_gb} GB")
    lines.append(f"- **Python Version:** {report.system_info.python_version}")
    lines.append(f"- **Platform:** {report.system_info.platform}")
    lines.append("")

    # Dataset
    lines.append("## Dataset")
    lines.append("")
    lines.append(f"- **Total Files:** {report.dataset.total_files}")
    lines.append(f"- **Total Size:** {report.dataset.total_size_mb} MB")
    lines.append(f"- **Avg File Size:** {report.dataset.avg_file_size_kb} KB")
    lines.append("")

    # Extraction
    if report.extraction:
        lines.append("## Extraction Performance")
        lines.append("")
        lines.append("| Mode | Time (s) | Files/sec | Speedup | Memory (MB) |")
        lines.append("|------|----------|-----------|---------|-------------|")

        for name, result in report.extraction.items():
            lines.append(
                f"| {name} | {result.time_s} | {result.files_per_sec} | {result.speedup}x | {result.memory_peak_mb} |"
            )
        lines.append("")

    # Indexing
    if report.indexing:
        lines.append("## Indexing Performance")
        lines.append("")
        lines.append("| Mode | Time (s) | Entities/sec | Speedup |")
        lines.append("|------|----------|--------------|---------|")

        for name, result in report.indexing.items():
            lines.append(
                f"| {name} | {result.time_s} | {result.entities_per_sec} | {result.speedup}x |"
            )
        lines.append("")

    # Queries
    if report.queries:
        lines.append("## Query Performance")
        lines.append("")
        lines.append("| Query Type | Cold (ms) | Warm (ms) | Speedup |")
        lines.append("|------------|-----------|-----------|---------|")

        for name, result in report.queries.items():
            lines.append(
                f"| {name} | {result.cold_ms} | {result.warm_ms} | {result.cache_speedup}x |"
            )
        lines.append("")

    # Memory
    lines.append("## Memory Usage")
    lines.append("")
    lines.append(f"- **Peak Memory:** {report.memory.peak_mb} MB")
    lines.append(f"- **Per 1000 Entities:** {report.memory.per_1000_entities_mb} MB")
    lines.append(f"- **Graph DB Size:** {report.memory.graph_size_mb} MB")
    lines.append("")

    # Conclusion
    lines.append("## Summary")
    lines.append("")

    if report.extraction and "sequential" in report.extraction:
        seq = report.extraction["sequential"]
        lines.append(
            f"- Sequential extraction: **{seq.files_per_sec} files/sec** " f"({seq.time_s}s total)"
        )

    if report.extraction:
        par_keys = [k for k in report.extraction.keys() if k.startswith("parallel_")]
        if par_keys:
            best_par = max(par_keys, key=lambda k: report.extraction[k].speedup)
            par_result = report.extraction[best_par]
            lines.append(f"- Best parallel speedup: **{par_result.speedup}x** with {best_par}")

    if report.indexing and "incremental_10pct" in report.indexing:
        incr = report.indexing["incremental_10pct"]
        lines.append(f"- Incremental indexing speedup: **{incr.speedup}x** (vs full index)")

    if report.queries:
        avg_cache_speedup = mean(q.cache_speedup for q in report.queries.values())
        lines.append(f"- Average query cache speedup: **{avg_cache_speedup:.2f}x**")

    lines.append("")

    return "\n".join(lines)


# =============================================================================
# CLI Interface
# =============================================================================


def create_parser() -> argparse.ArgumentParser:
    """Create argument parser for CLI."""
    parser = argparse.ArgumentParser(
        description="NKS Performance Benchmark Tool for B-OS",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run all benchmarks
  python3 bin/devtools/benchmark_nks.py --all

  # Run only extraction benchmarks
  python3 bin/devtools/benchmark_nks.py --extraction

  # Run with custom parallel workers
  python3 bin/devtools/benchmark_nks.py --extraction --parallel-workers 2 4 8 16

  # Quick test on sample
  python3 bin/devtools/benchmark_nks.py --all --sample 100

  # Output to JSON file
  python3 bin/devtools/benchmark_nks.py --all --output report.json
        """,
    )

    # Benchmark selection
    parser.add_argument("--all", action="store_true", help="Run all benchmarks")
    parser.add_argument("--extraction", action="store_true", help="Run extraction benchmarks")
    parser.add_argument("--indexing", action="store_true", help="Run indexing benchmarks")
    parser.add_argument("--queries", action="store_true", help="Run query benchmarks")
    parser.add_argument("--memory", action="store_true", help="Run memory benchmarks")

    # Options
    parser.add_argument(
        "--parallel-workers",
        type=int,
        nargs="+",
        default=[2, 4, 8],
        help="Worker counts for parallel extraction (default: 2 4 8)",
    )
    parser.add_argument(
        "--sample",
        type=int,
        metavar="N",
        help="Sample N files for quick testing",
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=Path("."),
        help="Root directory to benchmark (default: current directory)",
    )

    # Output
    parser.add_argument(
        "--output",
        type=Path,
        metavar="FILE",
        help="Write JSON results to FILE",
    )
    parser.add_argument(
        "--markdown",
        type=Path,
        metavar="FILE",
        help="Write Markdown report to FILE",
    )
    parser.add_argument("--quiet", "-q", action="store_true", help="Suppress console output")

    return parser


def main() -> int:
    """Main entry point.

    Returns:
        Exit code
    """
    parser = create_parser()
    args = parser.parse_args()

    # If no benchmark specified, show help
    if not any([args.all, args.extraction, args.indexing, args.queries, args.memory]):
        parser.print_help()
        return 1

    # Determine which benchmarks to run
    run_extraction = args.all or args.extraction
    run_indexing = args.all or args.indexing
    run_queries = args.all or args.queries
    run_memory = args.all or args.memory

    # Create benchmark runner
    benchmark = NKSBenchmark(root_dir=args.root)

    if len(benchmark.python_files) == 0:
        click.echo(f"Error: No Python files found in {args.root}", err=True)
        return 1

    # Run benchmarks
    report = benchmark.run_all_benchmarks(
        extraction=run_extraction,
        indexing=run_indexing,
        queries=run_queries,
        memory=run_memory,
        parallel_workers=args.parallel_workers,
        sample_size=args.sample,
    )

    # Generate console output
    console_output = format_console_report(report)
    if not args.quiet:
        click.echo(console_output)

    # Write JSON output
    if args.output:
        json_data = json.dumps(report.to_dict(), indent=2)
        args.output.write_text(json_data)
        if not args.quiet:
            click.echo(f"\nJSON report written to: {args.output}")

    # Write Markdown output
    if args.markdown:
        md_data = generate_markdown_report(report)
        args.markdown.write_text(md_data)
        if not args.quiet:
            click.echo(f"Markdown report written to: {args.markdown}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
