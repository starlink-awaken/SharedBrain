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
# Test Legacy Keeper ≡ Test
# 内涵 ≝ {Test, Legacy, Keeper}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, TestLegacyKeeper)}
# 功能 ⊢ {Test_Legacy, Legacy_Keeper, Keeper_Init}
# =============================================================================

# ---
# domain: D-Memory
# layer: unit test
# status: active
# ---

from organs.D_Memory.organs.legacy_keeper import (
    EternalPersistence,
    IdentityTransfer,
    MemoryExporter,
    MemoryExportFormat,
)


def test_export_by_category_creates_retrievable_memory_export_record() -> None:
    exporter = MemoryExporter()

    record = exporter.export_by_category(
        user_id="user-1",
        category="knowledge",
        fmt=MemoryExportFormat.MARKDOWN,
    )

    assert record.format == MemoryExportFormat.MARKDOWN.value
    assert record.content["user_id"] == "user-1"
    assert record.content["category"] == "knowledge"
    assert record.content["_format"] == MemoryExportFormat.MARKDOWN.value
    assert exporter.get_export_record(record.record_id) is record
    assert exporter.verify_checksum(record) is True


def test_apply_package_rejects_credential_transfer_and_leaves_target_unset() -> None:
    transfer = IdentityTransfer()
    package = transfer.create_package(
        source_user_id="source-user",
        contents={
            "memories": [{"memory_id": "m-1"}],
            "credentials": {"password": "secret"},
        },
    )

    is_valid, reason = transfer.validate_package(package)

    assert is_valid is False
    assert "credentials" in reason
    assert transfer.apply_package(package, target_user_id="target-user") is False
    assert package.target_user_id is None
    assert transfer.get_package(package.package_id) is package


def test_restore_returns_copy_of_archived_content() -> None:
    persistence = EternalPersistence()
    archive = persistence.archive(memory_id="memory-1", replication_factor=5)

    restored = persistence.restore(archive.archive_id)

    assert restored is not None
    assert restored["memory_id"] == "memory-1"
    assert restored["replication_factor"] == 5
    restored["memory_id"] = "mutated-after-restore"

    restored_again = persistence.restore(archive.archive_id)

    assert restored_again is not None
    assert restored_again["memory_id"] == "memory-1"
    assert persistence.get_archive(archive.archive_id) is archive


def test_verify_integrity_marks_corrupted_archive_unverified() -> None:
    persistence = EternalPersistence()
    archive = persistence.archive(memory_id="memory-1")

    persistence._content_store[archive.archive_id]["memory_id"] = "tampered-memory"

    assert persistence.verify_integrity(archive.archive_id) is False
    assert persistence.get_archive(archive.archive_id) is not None
    assert persistence.get_archive(archive.archive_id).integrity_verified is False

    stats = persistence.get_archive_stats()

    assert stats["verified_count"] == 0
    assert stats["unverified_count"] == 1


def test_restore_rejects_tampered_archive_and_marks_it_unverified() -> None:
    persistence = EternalPersistence()
    archive = persistence.archive(memory_id="memory-1")

    persistence._content_store[archive.archive_id]["memory_id"] = "tampered-memory"

    restored = persistence.restore(archive.archive_id)

    assert restored is None
    stored_archive = persistence.get_archive(archive.archive_id)
    assert stored_archive is not None
    assert stored_archive.integrity_verified is False
