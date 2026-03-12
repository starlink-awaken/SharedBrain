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

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Cli Possess ≡ Test
# 内涵 ≝ {Test, Cli, Possess}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestCliPossess)}
# 功能 ⊢ {Test_Cli, Cli_Possess, Possess_Init}
# =============================================================================
import json
import os
from unittest.mock import patch

import yaml

from bin.bos_cli.main import main


def test_cli_possess_command(tmp_path):
    # Create a dummy soul file
    soul_file = tmp_path / "my_soul.yaml"
    soul_data = {
        "identity": {"name": "TestRole", "role_id": "role_test_001"},
        "capabilities": ["test"]
    }
    soul_file.write_text(yaml.dump(soul_data))

    # Mock the api_client.make_request response
    with patch("bin.bos_cli.main.make_request") as mock_make_request:
        mock_make_request.return_value = {
            "status": "success",
            "session_id": "mock-session-123"
        }

        # Simulate running: bos_cli possess /path/to/soul.yaml
        with patch("sys.argv", ["bos_cli", "possess", str(soul_file)]):
            main()

        # Verify local session file creation
        session_file = os.path.join(os.getcwd(), ".bos_session")
        assert os.path.exists(session_file)
        with open(session_file) as f:
            data = json.load(f)
            assert data["session_id"] == "mock-session-123"
            assert data["role_id"] == "role_test_001"

    # Cleanup
    if os.path.exists(session_file):
        os.remove(session_file)
