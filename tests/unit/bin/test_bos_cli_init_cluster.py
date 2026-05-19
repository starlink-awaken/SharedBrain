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
# Test Bos Cli Init Cluster ≡ Test
# 内涵 ≝ {Test, Bos, Cli, Init, Cluster}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestBosCliInitCluster)}
# 功能 ⊢ {Test_Bos, Bos_Cli, Cli_Init}
# =============================================================================

import argparse
import json
from unittest.mock import MagicMock, patch

import pytest

import bin.bos_cli.init_cmd as init_mod


class ExternalClusterInitError(RuntimeError):
    """Runtime error raised by an external cluster bootstrap dependency."""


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

    with patch.dict("sys.modules", {"nucleus.Z_Spore.interfaces.diagnostics": fake_diag}):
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


def test_handle_init_cluster_propagates_external_runtime_error(tmp_path, monkeypatch):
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

    class _BrokenManager:
        def init_cluster(self, _bootstrap):  # noqa: ANN001
            raise ExternalClusterInitError("cluster boom")

        def get_cluster_status(self):
            return {}

    fake_swarm_module = MagicMock(SwarmLifecycleManager=_BrokenManager)

    with (
        patch.dict(
            "sys.modules",
            {
                "nucleus.Z_Spore.interfaces.diagnostics": fake_diag,
                "organs.D_Execution.organs.swarm_lifecycle_manager": fake_swarm_module,
            },
        ),
        patch("click.prompt", side_effect=lambda msg, default=None: default),
        pytest.raises(ExternalClusterInitError, match="cluster boom"),
    ):
        args = argparse.Namespace(json=False, cluster=True, bootstrap=[], verbose=False)
        init_mod.handle_init(args)


def test_handle_init_cluster_wraps_supported_runtime_error(
    tmp_path,
    monkeypatch,
    capsys,
):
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

    class _BrokenManager:
        def init_cluster(self, _bootstrap):  # noqa: ANN001
            raise RuntimeError("cluster warning")

        def get_cluster_status(self):
            return {}

    fake_swarm_module = MagicMock(SwarmLifecycleManager=_BrokenManager)

    with (
        patch.dict(
            "sys.modules",
            {
                "nucleus.Z_Spore.interfaces.diagnostics": fake_diag,
                "organs.D_Execution.organs.swarm_lifecycle_manager": fake_swarm_module,
            },
        ),
        patch("click.prompt", side_effect=lambda msg, default=None: default),
    ):
        args = argparse.Namespace(json=False, cluster=True, bootstrap=[], verbose=False)
        init_mod.handle_init(args)

    output = capsys.readouterr().out
    assert "Cluster init error: cluster warning" in output
    assert marker.exists()


def test_handle_init_cluster_wraps_supported_key_error(
    tmp_path,
    monkeypatch,
    capsys,
):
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

    class _BrokenManager:
        def init_cluster(self, _bootstrap):  # noqa: ANN001
            raise KeyError("cluster-key")

        def get_cluster_status(self):
            return {}

    fake_swarm_module = MagicMock(SwarmLifecycleManager=_BrokenManager)

    with (
        patch.dict(
            "sys.modules",
            {
                "nucleus.Z_Spore.interfaces.diagnostics": fake_diag,
                "organs.D_Execution.organs.swarm_lifecycle_manager": fake_swarm_module,
            },
        ),
        patch("click.prompt", side_effect=lambda msg, default=None: default),
    ):
        args = argparse.Namespace(json=False, cluster=True, bootstrap=[], verbose=False)
        init_mod.handle_init(args)

    output = capsys.readouterr().out
    assert "Cluster init error:" in output
    assert "cluster-key" in output
    assert marker.exists()
