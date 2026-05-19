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
# Test Genesis Steward Cli ≡ Test
# 内涵 ≝ {Test, Genesis, Steward, Cli}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestGenesisStewardCli)}
# 功能 ⊢ {Test_Genesis, Genesis_Steward, Steward_Init}
# =============================================================================



import json
from unittest.mock import patch

from bin.bos_cli.main import main


def test_genesis_steward_describe_outputs_manifest_json(capsys) -> None:
    with patch(
        "sys.argv",
        ["bos_cli", "genesis", "steward", "describe", "--json"],
    ):
        main()

    payload = json.loads(capsys.readouterr().out)
    assert payload["role_template"]["template_id"] == "digital_steward_v1"
    assert payload["role_template"]["role_id"] == "digital_steward"
    assert payload["hive_template"]["template_id"] == "family_hive_v1"
    assert payload["assembly_preview"]["role_id"] == "digital_steward"
    assert payload["assembly_preview"]["sovereignty_level"] == "family"
    assert payload["recommended_spawn"]["control_plane"] == "household"


def test_genesis_steward_spawn_outputs_materialized_node(capsys) -> None:
    with patch(
        "sys.argv",
        [
            "bos_cli",
            "genesis",
            "steward",
            "spawn",
            "--created-by",
            "queen-governor",
            "--node-id",
            "digital-steward-001",
            "--json",
        ],
    ):
        main()

    payload = json.loads(capsys.readouterr().out)
    assert payload["node_id"] == "digital-steward-001"
    assert payload["role_template_id"] == "digital_steward_v1"
    assert payload["hive_template_id"] == "family_hive_v1"
    assert payload["assembly"]["role_id"] == "digital_steward"
    assert payload["assembly"]["hive_id"] == "family_hive_v1"
    assert payload["assembly"]["sovereignty_level"] == "family"
