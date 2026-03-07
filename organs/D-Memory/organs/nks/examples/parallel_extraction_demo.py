from __future__ import annotations

import logging
import sys
import tempfile
import time
from pathlib import Path

from nks.parallel_extractor import ParallelExtractor

"""
---
Type: Example
Status: ACTIVE
Version: 1.0.0
Owner: '@Builder'
Layer: L3
Constraint: "Example usage of ParallelExtractor"
Summary: "Demo script showing parallel batch extraction for NKS"
Tags:
- nks
- example
- parallel-processing
Authority: organs/D-Memory/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Parallel Extraction Demo ≡ Module
# 内涵 ≝ {Parallel, Extraction, Demo}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, ParallelExtractionDemo)}
# 功能 ⊢ {Parallel_Extraction, Extraction_Demo, Demo_Init}
# =============================================================================

_log = logging.getLogger(__name__)
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

# Add parent of nks to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

_log = logging.getLogger(__name__)



def create_sample_files(directory: Path, count: int = 20) -> list[str]:
    """Create sample Python files for testing."""
    files = []

    for i in range(count):
        file_path = directory / f"sample_module_{i}.py"
        content = f'''"""
Sample module {i} - Demonstrates parallel extraction.
"""

class DataProcessor{i}:
    """A data processor class."""

    def __init__(self, config: dict):
        self.config = config

    def process(self, data: list) -> list:
        """Process the data."""
        return [item for item in data if item]

    def validate(self, result: list) -> bool:
        """Validate the result."""
        return len(result) > 0

class AdvancedProcessor{i}(DataProcessor{i}):
    """An advanced data processor with inheritance."""

    def transform(self, data: list) -> list:
        """Transform the data before processing."""
        return [d.upper() if isinstance(d, str) else d for d in data]

def utility_function_{i}(value: int) -> int:
    """A utility function."""
    return value * 2

def helper_function_{i}(items: list) -> dict:
    """A helper function that returns a dict."""
    return {{"count": len(items), "items": items}}
'''
        file_path.write_text(content)
        files.append(str(file_path))

    return files


def main():
    """Run the parallel extraction demo."""
    _log.info("=" * 60)
    _log.info("ParallelExtractor Demo - NKS Batch Processing")
    _log.info("=" * 60)

    # Create temporary directory with sample files
    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_path = Path(tmp_dir)

        _log.info("\n1. Creating sample Python files...")
        file_paths = create_sample_files(tmp_path, count=20)
        _log.info("   Created {len(file_paths)} sample files")

        # Initialize extractor
        _log.info("\n2. Initializing ParallelExtractor...")
        extractor = ParallelExtractor(max_workers=4)
        _log.info("   Workers: {extractor.max_workers}")
        _log.info("   CPU count: {extractor.get_stats()['cpu_count']}")

        # Run parallel extraction
        _log.info("\n3. Running parallel extraction...")
        start_time = time.time()
        result = extractor.extract_batch(file_paths, show_progress=True)
        parallel_time = time.time() - start_time

        _log.info("\n   Parallel Results:")
        _log.info("   - Files processed: {result.successful}/{result.total_files}")
        _log.info("   - Failed: {len(result.failed)}")
        _log.info("   - Entities extracted: {len(result.entities)}")
        _log.info("   - Relations extracted: {len(result.relations)}")
        _log.info("   - Duration: {result.duration_seconds:.2f}s")
        _log.info("   - Files/second: {result.total_files / result.duration_seconds:.1f}")

        # Run sequential extraction for comparison
        _log.info("\n4. Running sequential extraction for comparison...")
        extractor.reset_stats()

        start_time = time.time()
        extractor.extract_batch_sequential(file_paths, show_progress=False)
        sequential_time = time.time() - start_time

        _log.info("\n   Sequential Results:")
        _log.info("   - Duration: {sequential_time:.2f}s")
        _log.info("   - Files/second: {seq_result.total_files / sequential_time:.1f}")

        # Performance comparison
        _log.info("\n5. Performance Comparison:")
        if parallel_time < sequential_time:
            sequential_time / parallel_time
            _log.info("   ✓ Parallel is {speedup:.1f}x faster")
        else:
            parallel_time / sequential_time
            _log.info("   ℹ Sequential is {overhead:.1f}x faster (small file overhead)")

        # Show extracted entity types
        _log.info("\n6. Extracted Entity Summary:")
        entity_types: dict[str, int] = {}
        for entity in result.entities:
            etype = entity.properties.get("type", "unknown")
            entity_types[etype] = entity_types.get(etype, 0) + 1

        for _etype, _count in sorted(entity_types.items()):
            _log.info("   - {etype}: {count}")

        # Show a sample entity
        if result.entities:
            _log.info("\n7. Sample Entity:")
            result.entities[0]
            _log.info("   - Name: {sample.name}")
            _log.info("   - ID: {sample.entity_id}")
            _log.info("   - Type: {sample.properties.get('type', 'unknown')}")
            _log.info("   - Source: {sample.source_file}")

        # Health check
        _log.info("\n8. Health Check:")
        extractor.ping()
        _log.info("   - Status: {'✓ HEALTHY' if healthy else '✗ UNHEALTHY'}")

    _log.info("\n" + "=" * 60)
    _log.info("Demo complete!")
    _log.info("=" * 60)


if __name__ == "__main__":
    main()
