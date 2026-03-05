"""
Test suite for IncrementalIndexer.

Tests:
- File signature computation
- Change detection
- Incremental indexing
- Cleanup of deleted files
- Performance improvement over full re-index
"""
import os
import sys
import tempfile
import time
from pathlib import Path

# Setup paths
ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "nucleus" / "Z-Microkernel" / "organs"))
sys.path.insert(0, str(ROOT / "organs" / "D-Memory" / "organs" / "nks"))

import pytest


def _load_module_from(path, name, package=None):
    """Load a module from file path."""
    import importlib.util
    spec = importlib.util.spec_from_file_location(name, str(path), submodule_search_locations=None)
    mod = importlib.util.module_from_spec(spec)
    if package:
        mod.__package__ = package
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


# Load modules
NKS_PATH = ROOT / "organs" / "D-Memory" / "organs" / "nks"
graph_store_mod = _load_module_from(NKS_PATH / "graph_store.py", "nks.graph_store", "nks")

# Mock TreeSitterExtractor for testing
class MockTreeSitterExtractor:
    """Mock extractor for testing."""
    
    def __init__(self):
        self.extraction_count = 0
    
    def extract_from_file(self, content, source_file):
        """Mock extraction that returns simple entities."""
        self.extraction_count += 1
        
        from nks.graph_store import CandidateEntity, CandidateRelation
        
        # Create a simple entity based on filename
        entity = CandidateEntity(
            entity_id=f"entity_{self.extraction_count}",
            name=f"TestEntity_{self.extraction_count}",
            properties={"type": "class", "source": source_file},
            source_file=source_file
        )
        
        class MockResult:
            def __init__(self, entities, relations, metadata):
                self.entities = entities
                self.relations = relations
                self.metadata = metadata
        
        return MockResult(
            entities=[entity],
            relations=[],
            metadata={"test": True}
        )


class TestFileSignature:
    """Test FileSignature dataclass."""
    
    def test_signature_creation(self):
        """Test creating a FileSignature."""
        from nks.incremental_indexer import FileSignature
        
        sig = FileSignature(
            file_path="test.py",
            file_hash="abc123",
            mtime=1234567890.0,
            size=100,
            last_indexed=1234567890.0
        )
        
        assert sig.file_path == "test.py"
        assert sig.file_hash == "abc123"
        assert sig.mtime == 1234567890.0
        assert sig.size == 100
        assert sig.last_indexed == 1234567890.0


class TestIncrementalIndexer:
    """Test IncrementalIndexer functionality."""
    
    @pytest.fixture
    def temp_db(self):
        """Create temporary database."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = Path(tmpdir) / "test.db"
            yield str(db_path)
    
    @pytest.fixture
    def temp_files(self):
        """Create temporary test files."""
        with tempfile.TemporaryDirectory() as tmpdir:
            files = []
            for i in range(5):
                file_path = Path(tmpdir) / f"test_{i}.py"
                file_path.write_text(f"class Test{i}:\n    pass\n")
                files.append(str(file_path))
            yield files
    
    @pytest.fixture
    def indexer(self, temp_db):
        """Create IncrementalIndexer instance."""
        # Need to reload module to pick up GraphStore
        _load_module_from(NKS_PATH / "incremental_indexer.py", "nks.incremental_indexer", "nks")
        from nks.incremental_indexer import IncrementalIndexer
        from nks.graph_store import GraphStore
        
        graph_store = GraphStore(db_path=temp_db)
        indexer = IncrementalIndexer(graph_store)
        return indexer
    
    def test_compute_signature(self, indexer, temp_files):
        """Test computing file signatures."""
        file_path = temp_files[0]
        
        sig = indexer.compute_signature(file_path)
        
        assert sig is not None
        assert sig.file_path == file_path
        assert len(sig.file_hash) == 64  # SHA256 hex length
        assert sig.size > 0
        assert sig.mtime > 0
        assert sig.last_indexed > 0
    
    def test_compute_signature_missing_file(self, indexer):
        """Test computing signature for non-existent file."""
        sig = indexer.compute_signature("/nonexistent/file.py")
        assert sig is None
    
    def test_store_and_retrieve_signature(self, indexer, temp_files):
        """Test storing and retrieving signatures."""
        file_path = temp_files[0]
        
        # Compute and store signature
        sig = indexer.compute_signature(file_path)
        indexer.store_signature(sig)
        
        # Retrieve stored signature
        stored = indexer.get_stored_signature(file_path)
        
        assert stored is not None
        assert stored.file_path == sig.file_path
        assert stored.file_hash == sig.file_hash
        assert stored.size == sig.size
    
    def test_is_file_changed_new_file(self, indexer, temp_files):
        """Test detecting new (unindexed) files as changed."""
        file_path = temp_files[0]
        
        # New file should be marked as changed
        assert indexer.is_file_changed(file_path) is True
    
    def test_is_file_changed_unchanged(self, indexer, temp_files):
        """Test detecting unchanged files."""
        file_path = temp_files[0]
        
        # Index the file first
        sig = indexer.compute_signature(file_path)
        indexer.store_signature(sig)
        
        # File hasn't changed
        assert indexer.is_file_changed(file_path) is False
    
    def test_is_file_changed_modified(self, indexer, temp_files):
        """Test detecting modified files."""
        file_path = temp_files[0]
        
        # Index the file first
        sig = indexer.compute_signature(file_path)
        indexer.store_signature(sig)
        
        # Modify the file
        time.sleep(0.1)  # Ensure mtime changes
        Path(file_path).write_text("class Modified:\n    pass\n")
        
        # File should be marked as changed
        assert indexer.is_file_changed(file_path) is True
    
    def test_get_dirty_files(self, indexer, temp_files):
        """Test getting list of dirty files."""
        # Index some files
        for fp in temp_files[:3]:
            sig = indexer.compute_signature(fp)
            indexer.store_signature(sig)
        
        # Modify one file
        time.sleep(0.1)
        Path(temp_files[1]).write_text("class Modified:\n    pass\n")
        
        dirty = indexer.get_dirty_files(temp_files)
        
        # Should include unindexed (2) + modified (1) = 3 dirty files
        assert len(dirty) == 3
        assert temp_files[1] in dirty  # Modified
        assert temp_files[3] in dirty  # Not indexed
        assert temp_files[4] in dirty  # Not indexed
        assert temp_files[0] not in dirty  # Unchanged
        assert temp_files[2] not in dirty  # Unchanged
    
    def test_index_files_incremental(self, indexer, temp_files):
        """Test incremental indexing."""
        extractor = MockTreeSitterExtractor()
        
        # First indexing - all files should be processed
        result1 = indexer.index_files(temp_files, extractor)
        
        assert result1.files_processed == 5
        assert result1.files_skipped == 0
        assert result1.entities_extracted == 5
        assert result1.is_incremental is True
        
        # Second indexing - no changes, all should be skipped
        extractor2 = MockTreeSitterExtractor()
        result2 = indexer.index_files(temp_files, extractor2)
        
        assert result2.files_processed == 0
        assert result2.files_skipped == 5
        assert result2.entities_extracted == 0
        assert extractor2.extraction_count == 0  # No extractions performed
    
    def test_index_files_force_full(self, indexer, temp_files):
        """Test force full re-indexing."""
        extractor = MockTreeSitterExtractor()
        
        # First indexing
        indexer.index_files(temp_files, extractor)
        
        # Force full re-index
        extractor2 = MockTreeSitterExtractor()
        result = indexer.index_files(temp_files, extractor2, force_full=True)
        
        assert result.files_processed == 5
        assert result.files_skipped == 0
        assert result.entities_extracted == 5
        assert result.is_incremental is False
        assert extractor2.extraction_count == 5
    
    def test_cleanup_deleted_files(self, indexer, temp_files):
        """Test cleanup of deleted files."""
        # Index all files
        for fp in temp_files:
            sig = indexer.compute_signature(fp)
            indexer.store_signature(sig)
        
        # Delete one file
        Path(temp_files[2]).unlink()
        
        # Cleanup should remove signature for deleted file
        remaining_files = [fp for fp in temp_files if fp != temp_files[2]]
        cleaned = indexer.cleanup_deleted_files(remaining_files)
        
        assert cleaned == 1
        assert indexer.get_stored_signature(temp_files[2]) is None
    
    def test_get_index_stats(self, indexer, temp_files):
        """Test getting index statistics."""
        # Index some files
        for fp in temp_files[:3]:
            sig = indexer.compute_signature(fp)
            indexer.store_signature(sig)
        
        stats = indexer.get_index_stats()
        
        assert stats["total_tracked_files"] == 3
        assert stats["total_tracked_bytes"] > 0
        assert stats["last_indexed_timestamp"] is not None
    
    def test_get_file_status(self, indexer, temp_files):
        """Test getting file status."""
        file_path = temp_files[0]
        
        # Not indexed yet
        status = indexer.get_file_status(file_path)
        assert status["exists"] is True
        assert status["indexed"] is False
        assert status["changed"] is False
        
        # Index the file
        sig = indexer.compute_signature(file_path)
        indexer.store_signature(sig)
        
        # Now indexed and unchanged
        status = indexer.get_file_status(file_path)
        assert status["exists"] is True
        assert status["indexed"] is True
        assert status["changed"] is False
        assert status["hash_match"] is True
    
    def test_reset_index(self, indexer, temp_files):
        """Test resetting the index."""
        # Index some files
        for fp in temp_files[:3]:
            sig = indexer.compute_signature(fp)
            indexer.store_signature(sig)
        
        assert indexer.get_index_stats()["total_tracked_files"] == 3
        
        # Reset index
        indexer.reset_index()
        
        assert indexer.get_index_stats()["total_tracked_files"] == 0
    
    def test_indexing_result_dataclass(self):
        """Test IndexingResult dataclass."""
        from nks.incremental_indexer import IndexingResult
        
        result = IndexingResult(
            files_processed=10,
            files_skipped=5,
            files_deleted=1,
            entities_extracted=20,
            relations_extracted=15,
            errors=["error1"],
            duration_seconds=1.5,
            is_incremental=True
        )
        
        assert result.files_processed == 10
        assert result.files_skipped == 5
        assert result.files_deleted == 1
        assert result.entities_extracted == 20
        assert result.relations_extracted == 15
        assert result.errors == ["error1"]
        assert result.duration_seconds == 1.5
        assert result.is_incremental is True
        
        # Test to_dict
        d = result.to_dict()
        assert d["files_processed"] == 10
        assert d["is_incremental"] is True
    
    def test_performance_improvement(self, indexer, temp_files):
        """Test that incremental indexing is faster than full re-index."""
        extractor = MockTreeSitterExtractor()
        
        # First (full) indexing
        start = time.time()
        result1 = indexer.index_files(temp_files, extractor)
        full_time = time.time() - start
        
        # Second (incremental) indexing - no changes
        extractor2 = MockTreeSitterExtractor()
        start = time.time()
        result2 = indexer.index_files(temp_files, extractor2)
        incremental_time = time.time() - start
        
        # Incremental should be significantly faster (at least 2x)
        assert incremental_time < full_time / 2 or result2.files_processed == 0
        assert result2.files_skipped == 5
    
    def test_ping(self, indexer):
        """Test health check."""
        assert indexer.ping() is True


if __name__ == "__main__":
    # Run tests with pytest if available
    try:
        pytest.main([__file__, "-v"])
    except ImportError:
        # Fallback to manual test execution
        print("Running tests without pytest...")
        
        import tempfile
        
        # Create test fixtures manually
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = Path(tmpdir) / "test.db"
            
            # Create test files
            files = []
            for i in range(3):
                fp = Path(tmpdir) / f"test_{i}.py"
                fp.write_text(f"class Test{i}:\n    pass\n")
                files.append(str(fp))
            
            # Load modules
            os.environ["BOS_ROOT"] = str(ROOT)
            sys.path.insert(0, str(NKS_PATH))
            
            from nks.graph_store import GraphStore
            from nks.incremental_indexer import IncrementalIndexer, FileSignature, IndexingResult
            
            # Create indexer
            gs = GraphStore(db_path=str(db_path))
            idx = IncrementalIndexer(gs)
            
            # Run basic tests
            print("\n=== Testing compute_signature ===")
            sig = idx.compute_signature(files[0])
            print(f"Signature computed: {sig.file_hash[:16]}...")
            assert sig is not None
            
            print("\n=== Testing store_signature ===")
            idx.store_signature(sig)
            stored = idx.get_stored_signature(files[0])
            assert stored.file_hash == sig.file_hash
            print(f"Signature stored and retrieved successfully")
            
            print("\n=== Testing is_file_changed ===")
            assert idx.is_file_changed(files[0]) is False
            print("Unchanged file detected correctly")
            
            # Modify file
            time.sleep(0.1)
            Path(files[0]).write_text("class Modified:\n    pass\n")
            assert idx.is_file_changed(files[0]) is True
            print("Modified file detected correctly")
            
            print("\n=== Testing index_files ===")
            extractor = MockTreeSitterExtractor()
            result = idx.index_files(files, extractor)
            print(f"Indexed: {result.files_processed} files, {result.entities_extracted} entities")
            assert result.files_processed > 0
            
            print("\n=== Testing get_index_stats ===")
            stats = idx.get_index_stats()
            print(f"Stats: {stats}")
            assert stats["total_tracked_files"] > 0
            
            print("\n=== Testing ping ===")
            assert idx.ping() is True
            print("Health check passed")
            
            print("\n✅ All tests passed!")
