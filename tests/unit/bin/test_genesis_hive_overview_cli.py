"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""

from __future__ import annotations

import json
from unittest.mock import patch

from bin.bos_cli.main import main


def test_genesis_hive_overview_outputs_summary_json(capsys) -> None:
    with patch("sys.argv", ["bos_cli", "genesis", "hive", "overview", "--json"]):
        main()

    payload = json.loads(capsys.readouterr().out)
    assert payload["summary"]["total_hives"] == 4
    assert payload["summary"]["sovereignty_groups"] == 4
    assert set(payload["groups"]) == {"family", "member", "personal", "work"}


def test_genesis_hive_overview_groups_roles_by_sovereignty(capsys) -> None:
    with patch("sys.argv", ["bos_cli", "genesis", "hive", "overview", "--json"]):
        main()

    payload = json.loads(capsys.readouterr().out)
    assert "digital_twin_v1" in payload["groups"]["personal"]["default_role_templates"]
    assert "queen_system_v1" in payload["groups"]["family"]["default_role_templates"]
    assert "family_health_assistant_v1" in payload["groups"]["member"]["default_role_templates"]
    assert "work_assistant_v1" in payload["groups"]["work"]["default_role_templates"]
