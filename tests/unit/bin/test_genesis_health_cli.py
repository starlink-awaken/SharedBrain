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
# Test Genesis Health Cli ≡ Test
# 内涵 ≝ {Test, Genesis, Health, Cli}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestGenesisHealthCli)}
# 功能 ⊢ {Test_Genesis, Genesis_Health, Health_Init}
# =============================================================================



import json
from unittest.mock import patch

from bin.bos_cli.main import main


def test_genesis_health_describe_outputs_manifest_json(capsys) -> None:
    with patch(
        "sys.argv",
        ["bos_cli", "genesis", "health", "describe", "--json"],
    ):
        main()

    payload = json.loads(capsys.readouterr().out)
    assert payload["role_template"]["template_id"] == "family_health_assistant_v1"
    assert payload["role_template"]["role_id"] == "family_health_assistant"
    assert payload["hive_template"]["template_id"] == "family_hive_v1"
    assert payload["assembly_preview"]["role_id"] == "family_health_assistant"
    assert payload["assembly_preview"]["sovereignty_level"] == "family"
    assert payload["recommended_spawn"]["control_plane"] == "health"


def test_genesis_health_spawn_outputs_materialized_node(capsys) -> None:
    with patch(
        "sys.argv",
        [
            "bos_cli",
            "genesis",
            "health",
            "spawn",
            "--created-by",
            "queen-governor",
            "--node-id",
            "family-health-assistant-001",
            "--json",
        ],
    ):
        main()

    payload = json.loads(capsys.readouterr().out)
    assert payload["node_id"] == "family-health-assistant-001"
    assert payload["role_template_id"] == "family_health_assistant_v1"
    assert payload["hive_template_id"] == "family_hive_v1"
    assert payload["assembly"]["role_id"] == "family_health_assistant"
    assert payload["assembly"]["hive_id"] == "family_hive_v1"
    assert payload["assembly"]["sovereignty_level"] == "family"
