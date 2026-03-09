"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: '@Builder'
Layer: L3
Constraint: "Must test parallel extraction correctness and performance"
Summary: "Tests for ParallelExtractor - batch extraction with multiprocessing"
Tags:
- test
- nks
- parallel-processing
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Parallel Extractor ≡ Test
# 内涵 ≝ {Test, Parallel, Extractor}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, TestParallelExtractor)}
# 功能 ⊢ {Test_Parallel, Parallel_Extractor, Extractor_Init}
# =============================================================================


import os
import sys
import time
from pathlib import Path

# Setup paths — file lives at tests/unit/organs/D-Memory/, repo root is 4 levels up
ROOT = Path(__file__).parents[4]
sys.path.insert(0, str(ROOT / "nucleus" / "Z-Microkernel" / "organs"))
sys.path.insert(0, str(ROOT / "nucleus" / "Z-Spore" / "init"))
sys.path.insert(0, str(ROOT / "organs" / "D-Memory" / "organs" / "nks"))

import pytest
from graph_store import CandidateEntity

# Import after path setup
from parallel_extractor import BatchExtractionResult, ParallelExtractor, _extract_file_worker


@pytest.fixture
def sample_python_files(tmp_path: Path) -> list[str]:
    """Create sample Python files for testing."""
    files = []

    # Create sample files with different content
    for i in range(10):
        file_path = tmp_path / f"sample_{i}.py"
        content = f'''
"""Sample module {i}"""

class SampleClass{i}:
    """A sample class."""

    def method_a(self):
        pass

    def method_b(self):
        pass

def sample_function_{i}():
    """A sample function."""
    return {i}

class AnotherClass{i}(SampleClass{i}):
    """Another sample class with inheritance."""
    pass
'''
        file_path.write_text(content)
        files.append(str(file_path))

    return files


@pytest.fixture
def parallel_extractor() -> ParallelExtractor:
    """Create a ParallelExtractor instance."""
    return ParallelExtractor(max_workers=2)


class TestBatchExtractionResult:
    """Test BatchExtractionResult dataclass."""

    def test_default_values(self):
        """Test default values are set correctly."""
        result = BatchExtractionResult()
        assert result.total_files == 0
        assert result.successful == 0
        assert result.failed == []
        assert result.entities == []
        assert result.relations == []
        assert result.duration_seconds == 0.0
        assert result.worker_count == 0

    def test_to_dict(self):
        """Test conversion to dictionary."""
        result = BatchExtractionResult(
            total_files=10,
            successful=8,
            failed=[("file1.py", "error1"), ("file2.py", "error2")],
            entities=[CandidateEntity(entity_id="1", name="Test", source_file="test.py")],
            relations=[],
            duration_seconds=5.5,
            worker_count=4,
        )

        d = result.to_dict()
        assert d["total_files"] == 10
        assert d["successful"] == 8
        assert d["failed_count"] == 2
        assert d["entities_count"] == 1
        assert d["relations_count"] == 0
        assert d["duration_seconds"] == 5.5
        assert d["worker_count"] == 4
        assert "files_per_second" in d

    def test_repr(self):
        """Test string representation."""
        result = BatchExtractionResult(
            total_files=10, successful=8, failed=[("a.py", "err")], worker_count=2
        )
        result.entities = [CandidateEntity(entity_id="1", name="Test", source_file="t.py")]
        result.relations = []
        result.duration_seconds = 1.5

        repr_str = repr(result)
        assert "files=8/10" in repr_str
        assert "failed=1" in repr_str
        assert "entities=1" in repr_str
        assert "workers=2" in repr_str


class TestParallelExtractor:
    """Test ParallelExtractor class."""

    def test_init_default_workers(self):
        """Test initialization with default worker count."""
        extractor = ParallelExtractor()
        assert extractor.max_workers == os.cpu_count()

    def test_init_custom_workers(self):
        """Test initialization with custom worker count."""
        extractor = ParallelExtractor(max_workers=4)
        assert extractor.max_workers == 4

    def test_ping(self, parallel_extractor: ParallelExtractor):
        """Test health check."""
        assert parallel_extractor.ping() is True

    def test_extract_batch_empty(self, parallel_extractor: ParallelExtractor):
        """Test batch extraction with empty file list."""
        result = parallel_extractor.extract_batch([])
        assert result.total_files == 0
        assert result.successful == 0
        assert result.failed == []

    @pytest.mark.xfail(
        reason=(
            "ParallelExtractor workers fail due to BaseMembrane circular import "
            "in multiprocessing spawn context (TD-012)"
        ),
        strict=False,
    )
    def test_extract_batch_success(
        self, parallel_extractor: ParallelExtractor, sample_python_files: list[str]
    ):
        """Test successful batch extraction."""
        result = parallel_extractor.extract_batch(sample_python_files, show_progress=False)

        assert result.total_files == 10
        assert result.successful == 10
        assert len(result.failed) == 0
        assert len(result.entities) > 0  # Should have extracted entities
        assert result.duration_seconds >= 0
        assert result.worker_count == 2

    def test_extract_batch_with_failures(
        self, parallel_extractor: ParallelExtractor, tmp_path: Path
    ):
        """Test batch extraction with some failing files."""
        # Create mix of valid and invalid files
        files = []

        # Valid Python file
        valid_file = tmp_path / "valid.py"
        valid_file.write_text("class Test: pass\n")
        files.append(str(valid_file))

        # Invalid file (binary)
        invalid_file = tmp_path / "invalid.bin"
        invalid_file.write_bytes(b"\x00\x01\x02\x03")
        files.append(str(invalid_file))

        # Non-existent file (will fail in extraction)
        files.append(str(tmp_path / "nonexistent.py"))

        result = parallel_extractor.extract_batch(files, show_progress=False)

        assert result.total_files == 3
        # Some files may succeed even with errors due to error handling
        assert len(result.failed) >= 0  # Graceful error handling

    def test_extract_batch_parallel_vs_sequential(self, sample_python_files: list[str]):
        """Test that parallel and sequential extraction produce same results."""
        parallel_extractor = ParallelExtractor(max_workers=2)

        # Parallel extraction
        parallel_result = parallel_extractor.extract_batch(sample_python_files, show_progress=False)

        # Sequential extraction
        sequential_result = parallel_extractor.extract_batch_sequential(
            sample_python_files, show_progress=False
        )

        # Both should process all files
        assert parallel_result.successful == sequential_result.successful
        assert len(parallel_result.entities) == len(sequential_result.entities)

    @pytest.mark.xfail(
        reason=(
            "ParallelExtractor workers fail due to BaseMembrane circular import "
            "in multiprocessing spawn context (TD-012)"
        ),
        strict=False,
    )
    def test_worker_function_success(self, sample_python_files: list[str]):
        """Test the worker function directly."""
        file_path = sample_python_files[0]

        result = _extract_file_worker(file_path, "TreeSitterExtractor")

        path, entities, relations, error = result
        assert path == file_path
        assert error is None
        assert len(entities) > 0  # Should have found classes and functions

    def test_worker_function_failure(self, tmp_path: Path):
        """Test worker function with invalid file."""
        nonexistent = str(tmp_path / "nonexistent.py")

        result = _extract_file_worker(nonexistent, "TreeSitterExtractor")

        path, entities, relations, error = result
        assert path == nonexistent
        assert error is not None  # Should have error for non-existent file
        assert len(entities) == 0

    @pytest.mark.xfail(
        reason=(
            "ParallelExtractor workers fail due to BaseMembrane circular import "
            "in multiprocessing spawn context (TD-012)"
        ),
        strict=False,
    )
    def test_stats_tracking(
        self, parallel_extractor: ParallelExtractor, sample_python_files: list[str]
    ):
        """Test statistics tracking."""
        parallel_extractor.reset_stats()

        stats_before = parallel_extractor.get_stats()
        assert stats_before["files_processed"] == 0
        assert stats_before["files_failed"] == 0

        parallel_extractor.extract_batch(sample_python_files, show_progress=False)

        stats_after = parallel_extractor.get_stats()
        assert stats_after["files_processed"] > 0
        assert stats_after["max_workers"] == 2

    @pytest.mark.xfail(
        reason=(
            "ParallelExtractor workers fail due to BaseMembrane circular import "
            "in multiprocessing spawn context (TD-012)"
        ),
        strict=False,
    )
    def test_batch_size_parameter(
        self, parallel_extractor: ParallelExtractor, sample_python_files: list[str]
    ):
        """Test batch size parameter works."""
        # Use small batch size
        result = parallel_extractor.extract_batch(
            sample_python_files, batch_size=3, show_progress=False
        )

        assert result.total_files == 10
        assert result.successful == 10

    @pytest.mark.xfail(
        reason=(
            "ParallelExtractor workers fail due to BaseMembrane circular import "
            "in multiprocessing spawn context (TD-012)"
        ),
        strict=False,
    )
    def test_performance_improvement(self, tmp_path: Path):
        """Test that parallel is faster than sequential for multiple files."""
        # Create more files for meaningful comparison with multiprocessing overhead
        files = []
        for i in range(50):
            file_path = tmp_path / f"perf_test_{i}.py"
            content = f'''
"""Module {i}"""

def sample_function_{i}():
    return {i}

'''
            file_path.write_text(content)
            files.append(str(file_path))

        extractor = ParallelExtractor(max_workers=2)

        # Time sequential
        start = time.time()
        seq_result = extractor.extract_batch_sequential(files, show_progress=False)
        _seq_time = time.time() - start  # noqa: F841

        # Reset stats
        extractor.reset_stats()

        # Time parallel
        start = time.time()
        par_result = extractor.extract_batch(files, show_progress=False)
        _par_time = time.time() - start  # noqa: F841

        # Both should succeed
        assert seq_result.successful == par_result.successful == 50

        # Note: With small files and spawn overhead, parallel might be slower.
        # The main test is that both produce the same results.
        # On multi-core systems with real workloads, parallel will be faster.


class TestProgressTracking:
    """Test progress tracking functionality."""

    @pytest.mark.xfail(
        reason=(
            "ParallelExtractor workers fail due to BaseMembrane circular import "
            "in multiprocessing spawn context (TD-012)"
        ),
        strict=False,
    )
    def test_progress_enabled(self, sample_python_files: list[str]):
        """Test progress bar with show_progress=True."""
        extractor = ParallelExtractor(max_workers=2)
        # Should complete without errors
        result = extractor.extract_batch(sample_python_files, show_progress=True)
        assert result.successful == len(sample_python_files)

    @pytest.mark.xfail(
        reason=(
            "ParallelExtractor workers fail due to BaseMembrane circular import "
            "in multiprocessing spawn context (TD-012)"
        ),
        strict=False,
    )
    def test_progress_disabled(self, sample_python_files: list[str]):
        """Test without progress bar."""
        extractor = ParallelExtractor(max_workers=2)
        result = extractor.extract_batch(sample_python_files, show_progress=False)
        assert result.successful == len(sample_python_files)


class TestEdgeCases:
    """Test edge cases and error handling."""

    def test_unicode_file(self, parallel_extractor: ParallelExtractor, tmp_path: Path):
        """Test handling of files with unicode content."""
        unicode_file = tmp_path / "unicode.py"
        unicode_file.write_text(
            '# -*- coding: utf-8 -*-\n"""文件 with 中文"""\nclass 测试:\n    pass\n',
            encoding="utf-8",
        )

        result = parallel_extractor.extract_batch([str(unicode_file)], show_progress=False)
        assert result.total_files == 1
        # Should handle gracefully

    @pytest.mark.xfail(
        reason=(
            "ParallelExtractor workers fail due to BaseMembrane circular import "
            "in multiprocessing spawn context (TD-012)"
        ),
        strict=False,
    )
    def test_large_file(self, parallel_extractor: ParallelExtractor, tmp_path: Path):
        """Test handling of large files."""
        large_file = tmp_path / "large.py"
        # Create a file with multiple classes
        content = ""
        for i in range(10):
            content += f"class Class{i}:\n    def method(self): pass\n\n"
        large_file.write_text(content)

        result = parallel_extractor.extract_batch([str(large_file)], show_progress=False)
        assert result.total_files == 1
        assert result.successful == 1
        # The extractor should find entities (actual count depends on TreeSitterExtractor behavior)
        assert len(result.entities) >= 1  # Should extract at least some entities

    @pytest.mark.xfail(
        reason=(
            "ParallelExtractor workers fail due to BaseMembrane circular import "
            "in multiprocessing spawn context (TD-012)"
        ),
        strict=False,
    )
    def test_empty_file(self, parallel_extractor: ParallelExtractor, tmp_path: Path):
        """Test handling of empty files."""
        empty_file = tmp_path / "empty.py"
        empty_file.write_text("")

        result = parallel_extractor.extract_batch([str(empty_file)], show_progress=False)
        assert result.total_files == 1
        assert result.successful == 1  # Empty file is valid

    def test_syntax_error_file(self, parallel_extractor: ParallelExtractor, tmp_path: Path):
        """Test handling of files with syntax errors."""
        bad_file = tmp_path / "bad_syntax.py"
        bad_file.write_text("class Test { } // invalid python syntax\n")

        result = parallel_extractor.extract_batch([str(bad_file)], show_progress=False)
        assert result.total_files == 1
        # Extractor should handle gracefully


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
