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
# Test Genesis Historian Cli ≡ Test
# 内涵 ≝ {Test, Genesis, Historian, Cli}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestGenesisHistorianCli)}
# 功能 ⊢ {Test_Genesis, Genesis_Historian, Historian_Init}
# =============================================================================



import json
from unittest.mock import patch

from bin.bos_cli.main import main


def test_genesis_historian_describe_outputs_manifest_json(capsys) -> None:
    with patch(
        "sys.argv",
        ["bos_cli", "genesis", "historian", "describe", "--json"],
    ):
        main()

    payload = json.loads(capsys.readouterr().out)
    assert payload["role_template"]["template_id"] == "reserved_historian_v1"
    assert payload["role_template"]["role_id"] == "reserved_historian"
    assert payload["hive_template"]["template_id"] == "personal_hive_v1"
    assert payload["assembly_preview"]["role_id"] == "reserved_historian"
    assert payload["assembly_preview"]["sovereignty_level"] == "governed"
    assert payload["recommended_spawn"]["control_plane"] == "history"


def test_genesis_historian_spawn_outputs_materialized_node(capsys) -> None:
    with patch(
        "sys.argv",
        [
            "bos_cli",
            "genesis",
            "historian",
            "spawn",
            "--created-by",
            "queen-governor",
            "--node-id",
            "reserved-historian-001",
            "--json",
        ],
    ):
        main()

    payload = json.loads(capsys.readouterr().out)
    assert payload["node_id"] == "reserved-historian-001"
    assert payload["role_template_id"] == "reserved_historian_v1"
    assert payload["hive_template_id"] == "personal_hive_v1"
    assert payload["assembly"]["role_id"] == "reserved_historian"
    assert payload["assembly"]["hive_id"] == "personal_hive_v1"
    assert payload["assembly"]["sovereignty_level"] == "governed"
