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
---
"""
from __future__ import annotations

import sys
import tempfile
import time
from pathlib import Path

# Add parent of nks to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from nks.parallel_extractor import ParallelExtractor, BatchExtractionResult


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
    print("=" * 60)
    print("ParallelExtractor Demo - NKS Batch Processing")
    print("=" * 60)

    # Create temporary directory with sample files
    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_path = Path(tmp_dir)

        print("\n1. Creating sample Python files...")
        file_paths = create_sample_files(tmp_path, count=20)
        print(f"   Created {len(file_paths)} sample files")

        # Initialize extractor
        print("\n2. Initializing ParallelExtractor...")
        extractor = ParallelExtractor(max_workers=4)
        print(f"   Workers: {extractor.max_workers}")
        print(f"   CPU count: {extractor.get_stats()['cpu_count']}")

        # Run parallel extraction
        print("\n3. Running parallel extraction...")
        start_time = time.time()
        result = extractor.extract_batch(file_paths, show_progress=True)
        parallel_time = time.time() - start_time

        print(f"\n   Parallel Results:")
        print(f"   - Files processed: {result.successful}/{result.total_files}")
        print(f"   - Failed: {len(result.failed)}")
        print(f"   - Entities extracted: {len(result.entities)}")
        print(f"   - Relations extracted: {len(result.relations)}")
        print(f"   - Duration: {result.duration_seconds:.2f}s")
        print(f"   - Files/second: {result.total_files / result.duration_seconds:.1f}")

        # Run sequential extraction for comparison
        print("\n4. Running sequential extraction for comparison...")
        extractor.reset_stats()

        start_time = time.time()
        seq_result = extractor.extract_batch_sequential(file_paths, show_progress=False)
        sequential_time = time.time() - start_time

        print(f"\n   Sequential Results:")
        print(f"   - Duration: {sequential_time:.2f}s")
        print(f"   - Files/second: {seq_result.total_files / sequential_time:.1f}")

        # Performance comparison
        print("\n5. Performance Comparison:")
        if parallel_time < sequential_time:
            speedup = sequential_time / parallel_time
            print(f"   ✓ Parallel is {speedup:.1f}x faster")
        else:
            overhead = parallel_time / sequential_time
            print(f"   ℹ Sequential is {overhead:.1f}x faster (small file overhead)")

        # Show extracted entity types
        print("\n6. Extracted Entity Summary:")
        entity_types: dict[str, int] = {}
        for entity in result.entities:
            etype = entity.properties.get("type", "unknown")
            entity_types[etype] = entity_types.get(etype, 0) + 1

        for etype, count in sorted(entity_types.items()):
            print(f"   - {etype}: {count}")

        # Show a sample entity
        if result.entities:
            print("\n7. Sample Entity:")
            sample = result.entities[0]
            print(f"   - Name: {sample.name}")
            print(f"   - ID: {sample.entity_id}")
            print(f"   - Type: {sample.properties.get('type', 'unknown')}")
            print(f"   - Source: {sample.source_file}")

        # Health check
        print("\n8. Health Check:")
        healthy = extractor.ping()
        print(f"   - Status: {'✓ HEALTHY' if healthy else '✗ UNHEALTHY'}")

    print("\n" + "=" * 60)
    print("Demo complete!")
    print("=" * 60)


if __name__ == "__main__":
    main()
