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
# Test Genesis Role Cli ≡ Test
# 内涵 ≝ {Test, Genesis, Role, Cli}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestGenesisRoleCli)}
# 功能 ⊢ {Test_Genesis, Genesis_Role, Role_Init}
# =============================================================================



import json
from unittest.mock import patch

from bin.bos_cli.main import main


def test_genesis_role_list_outputs_templates_json(capsys) -> None:
    with patch("sys.argv", ["bos_cli", "genesis", "role", "list", "--json"]):
        main()

    payload = json.loads(capsys.readouterr().out)
    template_ids = {item["template_id"] for item in payload}
    assert {
        "digital_twin_v1",
        "digital_steward_v1",
        "work_assistant_v1",
        "family_health_assistant_v1",
        "reserved_historian_v1",
        "queen_system_v1",
    } <= template_ids


def test_genesis_role_list_includes_control_planes_json(capsys) -> None:
    with patch("sys.argv", ["bos_cli", "genesis", "role", "list", "--json"]):
        main()

    payload = json.loads(capsys.readouterr().out)
    twin = next(item for item in payload if item["template_id"] == "digital_twin_v1")
    family = next(item for item in payload if item["template_id"] == "family_health_assistant_v1")

    assert twin["governance"]["control_plane"] == "cockpit"
    assert family["governance"]["control_plane"] == "health"
