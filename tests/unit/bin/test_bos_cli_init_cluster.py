import json
import os
import argparse
from unittest.mock import patch, MagicMock
import pytest
from bin.bos_cli.init_cmd import handle_init

def test_handle_init_cluster_flag(tmp_path):
    # Mock PROJECT_ROOT and MARKER_FILE
    with patch("bin.bos_cli.init_cmd.PROJECT_ROOT", tmp_path), \
         patch("bin.bos_cli.init_cmd.MARKER_FILE", tmp_path / "config" / ".bos_initialized"), \
         patch.dict(os.environ, {"BOS_NON_INTERACTIVE": "1"}), \
         patch("bin.bos_cli.init_cmd.click.prompt") as mock_prompt, \
         patch("bin.bos_cli.init_cmd._detect_project_context") as mock_detect, \
         patch("nucleus.interfaces.diagnostics.get_system_doctor") as mock_doctor:
        
        # Setup mocks
        mock_detect.return_value = {
            "domains": ["D-Memory"],
            "domain_count": 1,
            "role_count": 0,
            "plugin_count": 0
        }
        
        doctor_inst = MagicMock()
        mock_doctor.return_value = doctor_inst
        report = MagicMock()
        report.overall_status.value = "pass"
        report.passed = 1
        report.warned = 0
        report.failed = 0
        doctor_inst.run.return_value = report
        
        # Run handle_init with --cluster
        args = argparse.Namespace(json=False, cluster=True)
        
        # In cluster mode, it's auto-generated, no prompt for Node ID or Ollama
        # But we still mock click.prompt just in case or for future
        
        handle_init(args)
        
        # Verify node_identity.json
        identity_file = tmp_path / "config" / "node_identity.json"
        assert identity_file.exists()
        data = json.loads(identity_file.read_text())
        assert data["node_id"].startswith("node-")
        assert data["is_cluster"] is True
        assert data["p2p_port"] == 8080
        
        # Verify federation.yaml exists
        fed_file = tmp_path / "config" / "federation.yaml"
        assert fed_file.exists()
        
        # Verify marker file
        marker_file = tmp_path / "config" / ".bos_initialized"
        assert marker_file.exists()
