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
# Test Genesis Member Cli ≡ Test
# 内涵 ≝ {Test, Genesis, Member, Cli}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestGenesisMemberCli)}
# 功能 ⊢ {Test_Genesis, Genesis_Member, Member_Init}
# =============================================================================



import json
from unittest.mock import patch

from bin.bos_cli.main import main


def test_genesis_member_describe_outputs_hive_json(capsys) -> None:
    with patch(
        "sys.argv",
        ["bos_cli", "genesis", "member", "describe", "--json"],
    ):
        main()

    payload = json.loads(capsys.readouterr().out)
    assert payload["template_id"] == "member_hive_v1"
    assert "digital_twin_v1" in payload["default_role_templates"]
    assert "family_health_assistant_v1" in payload["default_role_templates"]


def test_genesis_member_spawn_outputs_materialized_nodes(capsys) -> None:
    with patch(
        "sys.argv",
        [
            "bos_cli",
            "genesis",
            "member",
            "spawn",
            "--created-by",
            "queen-governor",
            "--hive-id",
            "member-hive-001",
            "--json",
        ],
    ):
        main()

    payload = json.loads(capsys.readouterr().out)
    assert isinstance(payload, list)
    assert all(item["hive_template_id"] == "member_hive_v1" for item in payload)
    assert any(item["role_template_id"] == "digital_twin_v1" for item in payload)
    assert any(item["role_template_id"] == "family_health_assistant_v1" for item in payload)
