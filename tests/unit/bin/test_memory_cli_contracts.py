from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Layer: tests/unit
Summary: Regression tests for bos memory CLI sovereignty summary output.
Tags:
  - tests
  - cli
  - memory
  - sovereignty
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Memory Cli Contracts ≡ Test
# 内涵 ≝ {Test, Memory, Cli, Contracts}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestMemoryCliContracts)}
# 功能 ⊢ {Test_Memory, Memory_Cli, Cli_Init}
# =============================================================================



import argparse
import json

from bin.bos_cli import memory


def test_offline_memory_reader_uses_bos_root(monkeypatch, tmp_path) -> None:
    """Offline memory readers should resolve default DB paths from BOS_ROOT."""

    monkeypatch.setenv("BOS_ROOT", str(tmp_path))

    reader = memory._OfflineMemoryReader()

    assert reader.hot_db == tmp_path / "data" / "db" / "organs" / "memory" / "memory.db"
    assert reader.warm_db == tmp_path / "data" / "db" / "memory" / "warm.db"
    assert reader.cold_db == tmp_path / "data" / "db" / "organs" / "memory" / "fact_graph.db"


def test_handle_memory_stats_json_includes_mount_summary(capsys) -> None:
    """bos memory stats --json should expose sovereign mount summary."""

    class _FakeReader:
        def stats(self) -> dict[str, object]:
            return {
                "total_entries": 12,
                "hot_entries": 2,
                "warm_entries": 5,
                "cold_entries": 5,
                "hot_status": "available",
                "warm_status": "available",
                "cold_status": "offline",
            }

    original_reader = memory._OfflineMemoryReader
    original_loader = getattr(memory, "_load_mount_summary", None)
    try:
        memory._OfflineMemoryReader = _FakeReader
        memory._load_mount_summary = lambda: {
            "owner_id": "agent-test",
            "primary_scope": "task-001",
            "mount_types": ["runtime", "shared"],
            "governance_scopes": ["agent-test", "task-001"],
            "writable_mount_ids": ["runtime:agent-test", "shared:task-001"],
        }

        memory.handle_memory_stats(argparse.Namespace(json=True))
    finally:
        memory._OfflineMemoryReader = original_reader
        if original_loader is None:
            delattr(memory, "_load_mount_summary")
        else:
            memory._load_mount_summary = original_loader

    payload = json.loads(capsys.readouterr().out)
    assert payload["mount_summary"]["owner_id"] == "agent-test"
    assert payload["mount_summary"]["primary_scope"] == "task-001"
    assert payload["mount_summary"]["writable_mount_ids"] == [
        "runtime:agent-test",
        "shared:task-001",
    ]


def test_handle_memory_stats_text_renders_mount_summary(capsys) -> None:
    """bos memory stats should show a compact sovereign mount summary block."""

    class _FakeReader:
        def stats(self) -> dict[str, object]:
            return {
                "total_entries": 9,
                "hot_entries": 1,
                "warm_entries": 3,
                "cold_entries": 5,
                "hot_status": "available",
                "warm_status": "available",
                "cold_status": "available",
            }

    original_reader = memory._OfflineMemoryReader
    original_loader = getattr(memory, "_load_mount_summary", None)
    try:
        memory._OfflineMemoryReader = _FakeReader
        memory._load_mount_summary = lambda: {
            "owner_id": "agent-demo",
            "primary_scope": "task-007",
            "mount_types": ["runtime", "shared"],
            "governance_scopes": ["agent-demo", "task-007"],
            "writable_mount_ids": ["runtime:agent-demo"],
        }

        memory.handle_memory_stats(argparse.Namespace(json=False))
    finally:
        memory._OfflineMemoryReader = original_reader
        if original_loader is None:
            delattr(memory, "_load_mount_summary")
        else:
            memory._load_mount_summary = original_loader

    output = capsys.readouterr().out
    assert "Owner" in output
    assert "agent-demo" in output
    assert "Scope" in output
    assert "task-007" in output
    assert "Writable Mounts" in output
    assert "runtime:agent-demo" in output


def test_handle_memory_stats_json_includes_role_mount_summary(capsys) -> None:
    """bos memory stats --json --role-id should expose role mount summary."""

    class _FakeReader:
        def stats(self) -> dict[str, object]:
            return {
                "total_entries": 4,
                "hot_entries": 1,
                "warm_entries": 1,
                "cold_entries": 2,
                "hot_status": "available",
                "warm_status": "available",
                "cold_status": "available",
            }

    original_reader = memory._OfflineMemoryReader
    original_loader = getattr(memory, "_load_mount_summary", None)
    original_role_loader = getattr(memory, "_load_role_mount_summary", None)
    try:
        memory._OfflineMemoryReader = _FakeReader
        memory._load_mount_summary = lambda: {}
        memory._load_role_mount_summary = lambda role_id: {
            "owner_id": role_id,
            "primary_scope": role_id,
            "mount_types": ["domain", "runtime"],
            "governance_scopes": [role_id],
            "writable_mount_ids": [f"role-runtime:{role_id}"],
        }

        memory.handle_memory_stats(argparse.Namespace(json=True, role_id="role-alpha"))
    finally:
        memory._OfflineMemoryReader = original_reader
        if original_loader is None:
            delattr(memory, "_load_mount_summary")
        else:
            memory._load_mount_summary = original_loader
        if original_role_loader is None:
            delattr(memory, "_load_role_mount_summary")
        else:
            memory._load_role_mount_summary = original_role_loader

    payload = json.loads(capsys.readouterr().out)
    assert payload["role_mount_summary"]["owner_id"] == "role-alpha"
    assert payload["role_mount_summary"]["writable_mount_ids"] == ["role-runtime:role-alpha"]


def test_handle_memory_stats_text_renders_role_mount_summary(capsys) -> None:
    """bos memory stats --role-id should show a role-scoped mount summary block."""

    class _FakeReader:
        def stats(self) -> dict[str, object]:
            return {
                "total_entries": 7,
                "hot_entries": 2,
                "warm_entries": 2,
                "cold_entries": 3,
                "hot_status": "available",
                "warm_status": "available",
                "cold_status": "available",
            }

    original_reader = memory._OfflineMemoryReader
    original_loader = getattr(memory, "_load_mount_summary", None)
    original_role_loader = getattr(memory, "_load_role_mount_summary", None)
    try:
        memory._OfflineMemoryReader = _FakeReader
        memory._load_mount_summary = lambda: {}
        memory._load_role_mount_summary = lambda role_id: {
            "owner_id": role_id,
            "primary_scope": role_id,
            "mount_types": ["domain", "runtime"],
            "governance_scopes": [role_id],
            "writable_mount_ids": [f"role-runtime:{role_id}"],
        }

        memory.handle_memory_stats(argparse.Namespace(json=False, role_id="role-alpha"))
    finally:
        memory._OfflineMemoryReader = original_reader
        if original_loader is None:
            delattr(memory, "_load_mount_summary")
        else:
            memory._load_mount_summary = original_loader
        if original_role_loader is None:
            delattr(memory, "_load_role_mount_summary")
        else:
            memory._load_role_mount_summary = original_role_loader

    output = capsys.readouterr().out
    assert "Role Mount Summary" in output
    assert "role-alpha" in output
    assert "role-runtime:role-alpha" in output


def test_handle_memory_query_text_hints_knowledge_guide(capsys, monkeypatch, tmp_path) -> None:
    """bos memory query should advertise the knowledge guide as a route chooser."""

    monkeypatch.setenv("BOS_ROOT", str(tmp_path))

    memory.handle_memory_query(
        argparse.Namespace(
            query="D-Execution",
            include_private=False,
            limit=5,
            json=False,
        )
    )

    output = capsys.readouterr().out
    assert "bos knowledge guide --goal find-facts" in output
    assert "bos knowledge doctor --goal find-facts" in output
