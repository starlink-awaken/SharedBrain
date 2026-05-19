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
# Test Memory Legacy Cli ≡ Test
# 内涵 ≝ {Test, Memory, Legacy, Cli}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestMemoryLegacyCli)}
# 功能 ⊢ {Test_Memory, Memory_Legacy, Legacy_Init}
# =============================================================================

# ---
# domain: D-Memory
# layer: test
# status: active
# ---

import json
from unittest.mock import patch

from bin.bos_cli.main import main


def test_memory_legacy_export_json_calls_memory_export_route(capsys) -> None:
    with patch(
        "bin.bos_cli.memory.bos_call",
        return_value={
            "status": "success",
            "data": {
                "record_id": "rec-1",
                "format": "markdown",
                "content": {"user_id": "user-1", "category": "knowledge"},
            },
            "policy": {"requested_blast_radius": "node"},
            "audit": {"artifact_type": "MemoryExportRecord"},
        },
    ) as bos_call_mock:
        with patch(
            "sys.argv",
            [
                "bos_cli",
                "memory",
                "legacy",
                "export",
                "--user-id",
                "user-1",
                "--category",
                "knowledge",
                "--format",
                "markdown",
                "--json",
            ],
        ):
            main()

    bos_call_mock.assert_called_once_with(
        "bos://memory/export",
        {
            "user_id": "user-1",
            "category": "knowledge",
            "format": "markdown",
            "blast_radius": "node",
        },
    )
    payload = json.loads(capsys.readouterr().out)
    assert payload["record_id"] == "rec-1"
    assert payload["format"] == "markdown"


def test_memory_legacy_transfer_apply_json_calls_memory_transfer_route(capsys) -> None:
    with patch(
        "bin.bos_cli.memory.bos_call",
        return_value={
            "status": "success",
            "data": {
                "package_id": "pkg-1",
                "target_user_id": "target-user",
            },
            "policy": {"requested_blast_radius": "family"},
        },
    ) as bos_call_mock:
        with patch(
            "sys.argv",
            [
                "bos_cli",
                "memory",
                "legacy",
                "transfer",
                "--action",
                "apply",
                "--package-id",
                "pkg-1",
                "--target-user-id",
                "target-user",
                "--blast-radius",
                "family",
                "--governed",
                "--json",
            ],
        ):
            main()

    bos_call_mock.assert_called_once_with(
        "bos://memory/transfer",
        {
            "action": "apply",
            "package_id": "pkg-1",
            "target_user_id": "target-user",
            "blast_radius": "family",
            "governed": True,
        },
    )
    payload = json.loads(capsys.readouterr().out)
    assert payload["package_id"] == "pkg-1"
    assert payload["target_user_id"] == "target-user"


def test_memory_legacy_restore_json_calls_memory_restore_route(capsys) -> None:
    with patch(
        "bin.bos_cli.memory.bos_call",
        return_value={
            "status": "success",
            "data": {"memory_id": "memory-1", "replication_factor": 5},
            "policy": {"requested_blast_radius": "family"},
        },
    ) as bos_call_mock:
        with patch(
            "sys.argv",
            [
                "bos_cli",
                "memory",
                "legacy",
                "restore",
                "--archive-id",
                "archive-1",
                "--blast-radius",
                "family",
                "--governed",
                "--json",
            ],
        ):
            main()

    bos_call_mock.assert_called_once_with(
        "bos://memory/restore",
        {
            "archive_id": "archive-1",
            "blast_radius": "family",
            "governed": True,
        },
    )
    payload = json.loads(capsys.readouterr().out)
    assert payload["memory_id"] == "memory-1"
    assert payload["replication_factor"] == 5


def test_memory_legacy_archive_cluster_approval_required_prints_details(capsys) -> None:
    with patch(
        "bin.bos_cli.memory.bos_call",
        return_value={
            "status": "approval_required",
            "proposal_id": "proposal-memory-1",
            "requested_by": "memory:legacy-continuity",
            "summary": "Approval required for archive creation on cluster-scope legacy continuity",
            "approval_type": "legacy_continuity",
            "blast_radius": "cluster",
            "required_fields": ["approval_receipt"],
        },
    ) as bos_call_mock:
        with patch(
            "sys.argv",
            [
                "bos_cli",
                "memory",
                "legacy",
                "archive",
                "--memory-id",
                "memory-1",
                "--blast-radius",
                "cluster",
            ],
        ):
            main()

    bos_call_mock.assert_called_once_with(
        "bos://memory/archive",
        {
            "memory_id": "memory-1",
            "replication_factor": 3,
            "blast_radius": "cluster",
        },
    )
    output = capsys.readouterr().out
    assert "proposal-memory-1" in output
    assert "legacy_continuity" in output
    assert "cluster" in output
    assert "archive creation on cluster-scope legacy continuity" in output
    assert "memory:legacy-continuity" in output
    assert "Required fields: approval_receipt" in output
    assert "Approval preflight (legacy continuity): informational only" in output
    assert "Scope category: cluster" in output
    assert "bos approval show <proposal_id>" in output
    assert "compat:" in output
    assert "bos federation" in output
    assert "approval-show <proposal_id>" in output
    assert "bos approval submit <proposal_id>" in output
    assert "approval-submit <proposal_id>" in output
