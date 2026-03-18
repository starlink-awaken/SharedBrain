import argparse
import json
from unittest.mock import MagicMock, patch

import bin.bos_cli.init_cmd as init_mod


def test_handle_init_cluster_flag(tmp_path, monkeypatch):
    # Use monkeypatch (same pattern as working wave2 tests)
    monkeypatch.setattr(init_mod, "PROJECT_ROOT", tmp_path)
    marker = tmp_path / "config" / ".bos_initialized"
    monkeypatch.setattr(init_mod, "MARKER_FILE", marker)
    monkeypatch.setenv("BOS_NON_INTERACTIVE", "1")
    monkeypatch.delenv("BOS_NODE_ID", raising=False)

    mock_report = MagicMock()
    mock_report.overall_status.value = "pass"
    mock_report.passed = 1
    mock_report.warned = 0
    mock_report.failed = 0
    mock_doctor = MagicMock()
    mock_doctor.run.return_value = mock_report

    fake_diag = MagicMock()
    fake_diag.get_system_doctor.return_value = mock_doctor

    with patch.dict("sys.modules", {"nucleus.interfaces.diagnostics": fake_diag}):
        with patch("click.prompt", side_effect=lambda msg, default=None: default):
            args = argparse.Namespace(json=False, cluster=True, bootstrap=[])
            init_mod.handle_init(args)

    # Verify node_identity.json created
    identity_file = tmp_path / "config" / "node_identity.json"
    assert identity_file.exists()
    data = json.loads(identity_file.read_text())
    assert data["node_id"].startswith("node-")

    # Verify marker file with cluster_mode flag
    assert marker.exists()
    marker_data = json.loads(marker.read_text())
    assert marker_data["cluster_mode"] is True
