from __future__ import annotations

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
# Test Agentfs ≡ Test
# 内涵 ≝ {Test, Agentfs}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, TestAgentfs)}
# 功能 ⊢ {Test_Agentfs, Init_Test, Validate_Agentfs}
# =============================================================================

"""
Tests for AgentFileSystem (Layer M: Memory Fabric)

Tests ACID transactions, file operations, operation logging, and snapshots.
"""
import shutil
import sqlite3
import sys
import tempfile
import time
import traceback
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import pytest

from organs.D_Memory.organs.nks.agent_file_system import AgentFileSystem

_AGENTFS_RUNNER_ERRORS = (
    AssertionError,
    AttributeError,
    LookupError,
    OSError,
    RuntimeError,
    TypeError,
    ValueError,
    sqlite3.Error,
)
_AGENTFS_RUNNER_SUPPORTED_ERROR_MODULE_PREFIXES = ("builtins", "sqlite3")


def _is_supported_agentfs_test_error(exc: BaseException) -> bool:
    module_name = type(exc).__module__
    return any(
        module_name == prefix or module_name.startswith(f"{prefix}.")
        for prefix in _AGENTFS_RUNNER_SUPPORTED_ERROR_MODULE_PREFIXES
    )


def _run_agentfs_check(name: str, check) -> bool:
    try:
        check()
    except _AGENTFS_RUNNER_ERRORS as exc:
        if not _is_supported_agentfs_test_error(exc):
            raise
        print(f"  ✗ {name}: {exc}")
        traceback.print_exc()
        return False
    return True


class TestAgentFileSystem:
    """Test suite for AgentFileSystem."""

    @classmethod
    def setup_class(cls):
        """Setup test environment."""
        cls.temp_dir = tempfile.mkdtemp(prefix="nks_agentfs_test_")

    @classmethod
    def teardown_class(cls):
        """Cleanup test environment."""
        if hasattr(cls, "temp_dir") and Path(cls.temp_dir).exists():
            shutil.rmtree(cls.temp_dir)

    def test_01_initialization(self):
        """Test 1.1: AgentFS initialization."""
        print("\n[1.1] Testing initialization...")
        agentfs = AgentFileSystem(root_dir=self.temp_dir)
        assert agentfs.root_dir.exists(), "Root directory should exist"
        assert agentfs.db_path.exists(), "Database should exist"
        assert agentfs.ping(), "Health check should pass"
        print("  ✓ Initialization successful")

    def test_02_file_write_read(self):
        """Test 1.2: File write and read operations."""
        print("\n[1.2] Testing file write/read...")
        agentfs = AgentFileSystem(root_dir=self.temp_dir)

        # Write text file
        content = "Hello, NKS World!"
        node = agentfs.write_file("test.txt", content, "text/plain")

        assert node.path == "test.txt", "Path should match"
        assert node.size == len(content), "Size should match"
        assert node.content_type == "text/plain", "Content type should match"
        print(f"  ✓ Written: {node.path}, hash: {node.hash}")

        # Read back
        read_content = agentfs.read_file("test.txt")
        assert read_content == content.encode("utf-8"), "Content should match"
        print("  ✓ Read content matches")

        # Get metadata
        meta = agentfs.get_file_node("test.txt")
        assert meta is not None, "File metadata should exist"
        assert meta.path == "test.txt", "Metadata path should match"
        print("  ✓ Metadata retrieval works")

    def test_03_file_write_bytes(self):
        """Test 1.3: Write binary file."""
        print("\n[1.3] Testing binary file write...")
        agentfs = AgentFileSystem(root_dir=self.temp_dir)

        content = b"\x00\x01\x02\x03\x04"
        node = agentfs.write_file("binary.dat", content, "application/octet-stream")

        assert node.size == len(content), "Binary size should match"
        read_back = agentfs.read_file("binary.dat")
        assert read_back == content, "Binary content should match"
        print("  ✓ Binary file operations work")

    def test_04_file_update(self):
        """Test 1.4: Update existing file."""
        print("\n[1.4] Testing file update...")
        agentfs = AgentFileSystem(root_dir=self.temp_dir)

        # Write initial
        original_content = "Original content"
        node1 = agentfs.write_file("update.txt", original_content)
        original_hash = node1.hash

        # Update
        updated_content = "Updated content"
        node2 = agentfs.write_file("update.txt", updated_content)

        assert node2.hash != original_hash, "Hash should change"
        assert node2.created_at == node1.created_at, "Creation time should be preserved"
        assert node2.modified_at > node1.modified_at, "Modified time should update"
        print("  ✓ File update preserves created_at, updates hash")

    def test_05_file_delete(self):
        """Test 1.5: Delete file."""
        print("\n[1.5] Testing file deletion...")
        agentfs = AgentFileSystem(root_dir=self.temp_dir)

        # Write then delete
        agentfs.write_file("delete_me.txt", "content")
        result = agentfs.delete_file("delete_me.txt")

        assert result is True, "Delete should succeed"

        # Verify deleted
        meta = agentfs.get_file_node("delete_me.txt")
        assert meta is None, "Metadata should be removed"
        print("  ✓ File deletion works")

    def test_06_directory_listing(self):
        """Test 1.6: Directory listing."""
        print("\n[1.6] Testing directory listing...")
        agentfs = AgentFileSystem(root_dir=self.temp_dir)

        # Create multiple files
        agentfs.write_file("dir1/file1.txt", "content1")
        agentfs.write_file("dir1/file2.txt", "content2")
        agentfs.write_file("dir2/file3.txt", "content3")
        agentfs.write_file("root.txt", "root")

        # List root (includes files from previous tests: test.txt, binary.dat, update.txt, plus root.txt)
        files = agentfs.list_files("")
        assert len(files) >= 1, f"Should have at least 1 file in root, got {len(files)}"
        assert any(f.path == "root.txt" for f in files), "Should find root.txt"
        print("  ✓ Root directory listing works")

        # List subdirectory
        subfiles = agentfs.list_files("dir1/")
        assert len(subfiles) == 2, f"Should have 2 files in dir1, got {len(subfiles)}"
        print("  ✓ Subdirectory listing works")

    def test_07_acid_transaction(self):
        """Test 1.7: ACID transaction rollback."""
        print("\n[1.7] Testing ACID transaction...")
        agentfs = AgentFileSystem(root_dir=self.temp_dir)

        # Count initial files
        initial_count = len(agentfs.list_files(""))

        with pytest.raises(RuntimeError, match="Simulated failure"):
            # Force transaction failure by invalid operation
            # This tests that partial writes are rolled back
            with agentfs._begin_transaction() as conn:
                # Simulate partial state
                conn.execute(
                    "INSERT INTO files VALUES (?, ?, ?, ?, ?, ?, ?)",
                    ("partial.txt", "hash123", 100, time.time(), time.time(), "text/plain", "{}"),
                )
                raise RuntimeError("Simulated failure")

        # Verify rollback
        final_count = len(agentfs.list_files(""))
        assert final_count == initial_count, "Partial writes should be rolled back"
        print("  ✓ ACID transaction rollback works")

    def test_08_operation_logging(self):
        """Test 1.8: Operation log recording."""
        print("\n[1.8] Testing operation logging...")
        agentfs = AgentFileSystem(root_dir=self.temp_dir)

        # Perform operations
        agentfs.write_file("log_test.txt", "content", metadata={"test": "value"})
        agentfs.write_file("log_test2.txt", "content2")
        agentfs.delete_file("log_test.txt")

        # Get operations
        ops = agentfs.get_operations_log(limit=10)

        assert len(ops) >= 3, f"Should have at least 3 operations, got {len(ops)}"
        write_ops = [o for o in ops if o.operation == "write"]
        delete_ops = [o for o in ops if o.operation == "delete"]
        assert len(write_ops) >= 2, "Should have write operations"
        assert len(delete_ops) >= 1, "Should have delete operation"

        # Check operation metadata
        write_op = [o for o in write_ops if "log_test.txt" in o.path][0]
        assert "new_hash" in write_op.metadata, "Write should record new hash"
        print("  ✓ Operation logging works")

    def test_09_snapshot_creation(self):
        """Test 1.9: Snapshot creation."""
        print("\n[1.9] Testing snapshot creation...")
        agentfs = AgentFileSystem(root_dir=self.temp_dir)

        # Create files
        agentfs.write_file("snap1.txt", "file1")
        agentfs.write_file("snap2.txt", "file2")

        # Create snapshot
        snapshot = agentfs.create_snapshot(description="Test snapshot")

        assert snapshot.snapshot_id, "Snapshot ID should exist"
        assert snapshot.root_hash, "Root hash should exist"
        assert snapshot.description == "Test snapshot", "Description should match"
        print(f"  ✓ Created snapshot: {snapshot.snapshot_id}")

        # List snapshots
        snapshots = agentfs.list_snapshots()
        assert len(snapshots) >= 1, "Should have at least one snapshot"
        assert snapshots[0].snapshot_id == snapshot.snapshot_id, "Snapshot should match"
        print("  ✓ Snapshot listing works")

    def test_10_snapshot_retrieval(self):
        """Test 1.10: Snapshot retrieval."""
        print("\n[1.10] Testing snapshot retrieval...")
        agentfs = AgentFileSystem(root_dir=self.temp_dir)

        # Create and retrieve
        snapshot = agentfs.create_snapshot(description="Retrieval test")
        retrieved = agentfs.get_snapshot(snapshot.snapshot_id)

        assert retrieved is not None, "Snapshot should be retrievable"
        assert retrieved.snapshot_id == snapshot.snapshot_id, "ID should match"
        assert retrieved.root_hash == snapshot.root_hash, "Hash should match"
        print("  ✓ Snapshot retrieval works")

    def test_11_concurrent_operations(self):
        """Test 1.11: Concurrent file operations."""
        print("\n[1.11] Testing concurrent operations...")
        agentfs = AgentFileSystem(root_dir=self.temp_dir)

        results = []

        def write_file(num):
            agentfs.write_file(f"concurrent_{num}.txt", f"content_{num}")
            return num

        # Launch concurrent writes
        with ThreadPoolExecutor(max_workers=10) as executor:
            futures = [executor.submit(write_file, i) for i in range(10)]
            for future in as_completed(futures):
                results.append(future.result())

        # Verify all succeeded
        assert len(results) == 10, f"All concurrent writes should succeed, got {len(results)}"
        files = agentfs.list_files("")
        concurrent_files = [f for f in files if f.path.startswith("concurrent_")]
        assert len(concurrent_files) == 10, "All concurrent files should exist"
        print(f"  ✓ {len(results)} concurrent operations succeeded")

    def test_12_large_file(self):
        """Test 1.12: Large file handling."""
        print("\n[1.12] Testing large file handling...")
        agentfs = AgentFileSystem(root_dir=self.temp_dir)

        # Create 1MB file
        large_content = b"x" * (1024 * 1024)
        node = agentfs.write_file("large.bin", large_content, "application/octet-stream")

        assert node.size == len(large_content), "Large file size should match"

        # Read and verify
        read_back = agentfs.read_file("large.bin")
        assert read_back == large_content, "Large file content should match"
        print(f"  ✓ Handled {len(large_content)} byte file")

    def test_13_file_with_metadata(self):
        """Test 1.13: File with custom metadata."""
        print("\n[1.13] Testing file metadata...")
        agentfs = AgentFileSystem(root_dir=self.temp_dir)

        metadata = {"author": "test_user", "tags": ["tag1", "tag2"], "custom": {"nested": "value"}}

        agentfs.write_file("meta_test.txt", "content", metadata=metadata)

        # Verify metadata stored
        retrieved = agentfs.get_file_node("meta_test.txt")
        assert retrieved.metadata == metadata, "Metadata should match"
        print("  ✓ Custom metadata preserved")

    def test_14_empty_file_operations(self):
        """Test 1.14: Empty file operations (edge case)."""
        print("\n[1.14] Testing empty file operations...")
        root_dir = Path(self.temp_dir) / "empty_fs"
        db_path = root_dir / ".agentfs.db"
        agentfs = AgentFileSystem(root_dir=str(root_dir), db_path=str(db_path))

        # Write empty file
        agentfs.write_file("empty.txt", b"")
        content = agentfs.read_file("empty.txt")
        metadata = agentfs.get_file_node("empty.txt")

        assert content == b"", "Empty file should have no content"
        assert metadata is not None, "Empty file should have metadata"
        assert metadata.size == 0, "Empty file should have size 0"
        print("  ✓ Empty file operations work")

    def test_15_special_characters_in_paths(self):
        """Test 1.15: Special characters in paths (edge case)."""
        print("\n[1.15] Testing special characters in paths...")
        root_dir = Path(self.temp_dir) / "special_fs"
        db_path = root_dir / ".agentfs.db"
        agentfs = AgentFileSystem(root_dir=str(root_dir), db_path=str(db_path))

        # Files with special characters
        special_paths = [
            "file with spaces.txt",
            "file-with-dashes.txt",
            "file_with_underscores.txt",
            "file.with.dots.txt",
            "日本語.txt",  # Unicode
            "файл.txt",  # Cyrillic
        ]

        for path in special_paths:
            agentfs.write_file(path, b"test content")

        for path in special_paths:
            content = agentfs.read_file(path)
            agentfs.get_file_node(path)
            assert content == b"test content", f"Should handle {path}"

        print("  ✓ Special characters in paths work")

    def test_16_deep_directory_structure(self):
        """Test 1.16: Deep directory structure (edge case)."""
        print("\n[1.16] Testing deep directory structure...")
        root_dir = Path(self.temp_dir) / "deep_fs"
        db_path = root_dir / ".agentfs.db"

        agentfs = AgentFileSystem(root_dir=str(root_dir), db_path=str(db_path))

        # Create deeply nested file
        deep_path = "a/b/c/d/e/f/g/h/i/j/file.txt"
        agentfs.write_file(deep_path, b"nested")

        # Verify it exists
        content = agentfs.read_file(deep_path)
        assert content == b"nested", "Deep file should be accessible"

        # Get metadata
        agentfs.get_file_node(deep_path)

        # List directory containing the file (not root directory)
        files = agentfs.list_files("a/b/c/d/e/f/g/h/i/j")
        assert len(files) > 0, "Should find files in deep directory"
        assert files[0].path == deep_path, f"Should find {deep_path}"

        # Intermediate directories should be empty (no direct files)
        mid_files = agentfs.list_files("a/b/c")
        assert len(mid_files) == 0, "Intermediate directory should be empty"

        print("  ✓ Deep directory structure works")

    def test_17_file_overwrite(self):
        """Test 1.17: File overwrite (edge case)."""
        print("\n[1.17] Testing file overwrite...")
        root_dir = Path(self.temp_dir) / "overwrite_fs"
        db_path = root_dir / ".agentfs.db"
        agentfs = AgentFileSystem(root_dir=str(root_dir), db_path=str(db_path))

        # Write file
        agentfs.write_file("test.txt", b"original")
        original_metadata = agentfs.get_file_node("test.txt")

        # Overwrite
        agentfs.write_file("test.txt", b"updated")

        # Verify updated
        content = agentfs.read_file("test.txt")
        metadata = agentfs.get_file_node("test.txt")
        assert content == b"updated", "File should be updated"
        assert metadata.modified_at > original_metadata.modified_at, (
            "Modified time should increment"
        )

        print("  ✓ File overwrite works")

    def test_18_non_existent_file_read(self):
        """Test 1.18: Reading non-existent file (edge case)."""
        print("\n[1.18] Testing non-existent file read...")
        root_dir = Path(self.temp_dir) / "missing_fs"
        db_path = root_dir / ".agentfs.db"
        agentfs = AgentFileSystem(root_dir=str(root_dir), db_path=str(db_path))

        try:
            agentfs.read_file("does_not_exist.txt")
            raise AssertionError("Should raise FileNotFoundError")
        except FileNotFoundError:
            print("  ✓ Non-existent file raises error")

    def test_19_file_version_tracking(self):
        """Test 1.19: File version tracking (edge case)."""
        print("\n[1.19] Testing file version tracking...")
        root_dir = Path(self.temp_dir) / "version_fs"
        db_path = root_dir / ".agentfs.db"
        agentfs = AgentFileSystem(root_dir=str(root_dir), db_path=str(db_path))

        # Write multiple versions
        v1_metadata = agentfs.write_file("version_test.txt", "version 1")
        import time

        time.sleep(0.01)  # Ensure different timestamps
        v2_metadata = agentfs.write_file("version_test.txt", "version 2")
        time.sleep(0.01)
        v3_metadata = agentfs.write_file("version_test.txt", "version 3")

        # Verify timestamps are increasing
        assert v1_metadata.modified_at < v2_metadata.modified_at, "V1 < V2"
        assert v2_metadata.modified_at < v3_metadata.modified_at, "V2 < V3"

        # Current version should be V3
        current = agentfs.get_file_node("version_test.txt")
        assert current.modified_at == v3_metadata.modified_at, "Current should be V3"

        print("  ✓ File version tracking works")

    def test_20_concurrent_file_writes(self):
        """Test 1.20: Concurrent file writes (edge case)."""
        print("\n[1.20] Testing concurrent file writes...")
        root_dir = Path(self.temp_dir) / "concurrent_fs"
        db_path = root_dir / ".agentfs.db"
        agentfs = AgentFileSystem(root_dir=str(root_dir), db_path=str(db_path))
        from concurrent.futures import ThreadPoolExecutor, as_completed

        def write_file(path, content):
            agentfs.write_file(path, content)

        # Write multiple files concurrently
        with ThreadPoolExecutor(max_workers=10) as executor:
            futures = []
            for i in range(10):
                future = executor.submit(write_file, f"file_{i}.txt", f"content_{i}".encode())
                futures.append(future)

            # Wait for all to complete
            for future in as_completed(futures):
                future.result()  # Raise any exceptions

        # Verify all files exist
        for i in range(10):
            content = agentfs.read_file(f"file_{i}.txt")
            assert content == f"content_{i}".encode(), f"File {i} should exist"

        print("  ✓ Concurrent file writes work")


def run_tests():
    """Run all AgentFS tests."""
    print("=" * 60)
    print("AgentFileSystem Test Suite (Layer M)")
    print("=" * 60)

    test_instance = TestAgentFileSystem()

    # Setup
    test_instance.setup_class()

    tests = [
        test_instance.test_01_initialization,
        test_instance.test_02_file_write_read,
        test_instance.test_03_file_write_bytes,
        test_instance.test_04_file_update,
        test_instance.test_05_file_delete,
        test_instance.test_06_directory_listing,
        test_instance.test_07_acid_transaction,
        test_instance.test_08_operation_logging,
        test_instance.test_09_snapshot_creation,
        test_instance.test_10_snapshot_retrieval,
        test_instance.test_11_concurrent_operations,
        test_instance.test_12_large_file,
        test_instance.test_13_file_with_metadata,
        test_instance.test_14_empty_file_operations,
        test_instance.test_15_special_characters_in_paths,
        test_instance.test_16_deep_directory_structure,
        test_instance.test_17_file_overwrite,
        test_instance.test_18_non_existent_file_read,
        test_instance.test_19_file_version_tracking,
        test_instance.test_20_concurrent_file_writes,
    ]

    passed = 0
    failed = 0

    for test in tests:
        if _run_agentfs_check(test.__name__, test):
            passed += 1
        else:
            failed += 1

    # Teardown
    test_instance.teardown_class()

    print("\n" + "=" * 60)
    print(f"Results: {passed} passed, {failed} failed")
    print("=" * 60)

    return failed == 0


if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)
