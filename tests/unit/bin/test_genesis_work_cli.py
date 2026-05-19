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
# Test Genesis Work Cli ≡ Test
# 内涵 ≝ {Test, Genesis, Work, Cli}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestGenesisWorkCli)}
# 功能 ⊢ {Test_Genesis, Genesis_Work, Work_Init}
# =============================================================================



import json
from unittest.mock import patch

from bin.bos_cli.main import main


def test_genesis_work_describe_outputs_manifest_json(capsys) -> None:
    with patch(
        "sys.argv",
        ["bos_cli", "genesis", "work", "describe", "--json"],
    ):
        main()

    payload = json.loads(capsys.readouterr().out)
    assert payload["role_template"]["template_id"] == "work_assistant_v1"
    assert payload["role_template"]["role_id"] == "work_assistant"
    assert payload["hive_template"]["template_id"] == "work_hive_v1"
    assert payload["assembly_preview"]["role_id"] == "work_assistant"
    assert payload["assembly_preview"]["sovereignty_level"] == "domain"
    assert payload["recommended_spawn"]["control_plane"] == "work"


def test_genesis_work_spawn_outputs_materialized_node(capsys) -> None:
    with patch(
        "sys.argv",
        [
            "bos_cli",
            "genesis",
            "work",
            "spawn",
            "--created-by",
            "queen-governor",
            "--node-id",
            "work-assistant-001",
            "--json",
        ],
    ):
        main()

    payload = json.loads(capsys.readouterr().out)
    assert payload["node_id"] == "work-assistant-001"
    assert payload["role_template_id"] == "work_assistant_v1"
    assert payload["hive_template_id"] == "work_hive_v1"
    assert payload["assembly"]["role_id"] == "work_assistant"
    assert payload["assembly"]["hive_id"] == "work_hive_v1"
    assert payload["assembly"]["sovereignty_level"] == "domain"
