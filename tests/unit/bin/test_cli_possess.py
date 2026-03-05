import pytest
import os
import json
import yaml
from unittest.mock import patch, MagicMock
from bin.bos_cli.main import main

def test_cli_possess_command(tmp_path):
    # Create a dummy soul file
    soul_file = tmp_path / "my_soul.yaml"
    soul_data = {
        "identity": {"name": "TestRole", "role_id": "role_test_001"},
        "capabilities": ["test"]
    }
    soul_file.write_text(yaml.dump(soul_data))
    
    # Mock the daemon response
    with patch("urllib.request.urlopen") as mock_urlopen:
        mock_response = MagicMock()
        mock_response.read.return_value = json.dumps({
            "status": "success", 
            "session_id": "mock-session-123"
        }).encode()
        mock_response.__enter__.return_value = mock_response
        mock_urlopen.return_value = mock_response
        
        # Simulate running: bos_cli possess /path/to/soul.yaml
        with patch("sys.argv", ["bos_cli", "possess", str(soul_file)]):
            main()
            
        # Verify local session file creation (assuming we store it in ~/.bos/session or similar)
        # For simplicity, let's assume it's in the current directory for now or a known env var path
        session_file = os.path.join(os.getcwd(), ".bos_session")
        assert os.path.exists(session_file)
        with open(session_file, "r") as f:
            data = json.load(f)
            assert data["session_id"] == "mock-session-123"
            assert data["role_id"] == "role_test_001"
    
    # Cleanup
    if os.path.exists(session_file):
        os.remove(session_file)
