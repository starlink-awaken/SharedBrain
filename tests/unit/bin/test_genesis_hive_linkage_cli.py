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
# Test Genesis Hive Linkage Cli ≡ Test
# 内涵 ≝ {Test, Genesis, Hive, Linkage, Cli}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestGenesisHiveLinkageCli)}
# 功能 ⊢ {Test_Genesis, Genesis_Hive, Hive_Init}
# =============================================================================



import json
from unittest.mock import patch

from bin.bos_cli.main import main


def test_genesis_hive_linkage_outputs_personal_family_bridge_json(capsys) -> None:
    with patch("sys.argv", ["bos_cli", "genesis", "hive", "linkage", "--json"]):
        main()

    payload = json.loads(capsys.readouterr().out)
    assert payload["summary"]["personal_hive_template_id"] == "personal_hive_v1"
    assert payload["summary"]["family_hive_template_id"] == "family_hive_v1"
    assert payload["summary"]["shared_default_roles"] == []
    assert payload["summary"]["shared_memory_mounts"] == []
    assert payload["summary"]["bridge_role_template_ids"] == [
        "digital_twin_v1",
        "reserved_historian_v1",
        "digital_steward_v1",
        "family_health_assistant_v1",
        "queen_system_v1",
    ]
    assert payload["linkage"]["control_path"][0]["from_role_template_id"] == "digital_twin_v1"
    assert payload["linkage"]["control_path"][0]["to_role_template_id"] == "digital_steward_v1"
