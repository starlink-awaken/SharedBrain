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
# Test Genesis Hive Cli ≡ Test
# 内涵 ≝ {Test, Genesis, Hive, Cli}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestGenesisHiveCli)}
# 功能 ⊢ {Test_Genesis, Genesis_Hive, Hive_Init}
# =============================================================================



import json
from unittest.mock import patch

from bin.bos_cli.main import main


def test_genesis_hive_list_outputs_templates_json(capsys) -> None:
    with patch("sys.argv", ["bos_cli", "genesis", "hive", "list", "--json"]):
        main()

    payload = json.loads(capsys.readouterr().out)
    template_ids = {item["template_id"] for item in payload}
    assert {"personal_hive_v1", "family_hive_v1", "member_hive_v1", "work_hive_v1"} <= template_ids


def test_genesis_hive_list_includes_linked_roles_json(capsys) -> None:
    with patch("sys.argv", ["bos_cli", "genesis", "hive", "list", "--json"]):
        main()

    payload = json.loads(capsys.readouterr().out)
    family_hive = next(item for item in payload if item["template_id"] == "family_hive_v1")
    personal_hive = next(item for item in payload if item["template_id"] == "personal_hive_v1")

    assert "queen_system_v1" in family_hive["default_role_templates"]
    assert "reserved_historian_v1" in personal_hive["default_role_templates"]
