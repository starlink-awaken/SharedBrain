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
# Test Organ Incubator Spawn ≡ Test
# 内涵 ≝ {Test, Organ, Incubator, Spawn}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestOrganIncubatorSpawn)}
# 功能 ⊢ {Test_Organ, Organ_Incubator, Incubator_Init}
# =============================================================================

"""
Tests for OrganIncubator.spawn_instance functionality.

Phase 1: REPRO Capability - Instance Spawning Tests
"""

import json

# Import the module under test
import signal
from unittest.mock import Mock, patch

import pytest

from organs.D_Genesis.organs.organ_incubator import OrganIncubator


class TestSpawnInstance:
    """Test suite for spawn_instance method."""

    def test_spawn_instance_method_exists(self):
        """Verify spawn_instance method exists on OrganIncubator."""
        incubator = OrganIncubator()
        assert hasattr(incubator, "spawn_instance"), "spawn_instance method should exist"
        assert callable(incubator.spawn_instance), "spawn_instance should be callable"

    def test_spawn_instance_missing_port_config(self):
        """Test that missing 'port' in config raises ValueError."""
        incubator = OrganIncubator()

        with pytest.raises(ValueError, match="Missing required config key: port"):
            incubator.spawn_instance({"memory_limit": "512M", "organs": ["swarm"]})

    def test_spawn_instance_missing_memory_limit_config(self):
        """Test that missing 'memory_limit' in config raises ValueError."""
        incubator = OrganIncubator()

        with pytest.raises(ValueError, match="Missing required config key: memory_limit"):
            incubator.spawn_instance({"port": 8081, "organs": ["swarm"]})

    def test_spawn_instance_missing_organs_config(self):
        """Test that missing 'organs' in config raises ValueError."""
        incubator = OrganIncubator()

        with pytest.raises(ValueError, match="Missing required config key: organs"):
            incubator.spawn_instance({"port": 8081, "memory_limit": "512M"})

    @patch("subprocess.Popen")
    @patch("pathlib.Path.write_text")
    @patch("pathlib.Path.mkdir")
    @patch("os.getpid")
    def test_spawn_instance_creates_process(
        self, mock_getpid, _mock_mkdir, _mock_write, mock_popen
    ):
        """Test that spawn_instance creates a subprocess with correct config."""
        # Setup mocks
        mock_getpid.return_value = 12345
        mock_process = Mock()
        mock_process.pid = 54321
        mock_popen.return_value = mock_process

        incubator = OrganIncubator()

        config = {"port": 8081, "memory_limit": "512M", "organs": ["swarm", "knowledge_graph"]}

        child_pid = incubator.spawn_instance(config)

        # Verify PID was returned
        assert child_pid == 54321, "Should return child PID"

        # Verify subprocess.Popen was called with correct args
        mock_popen.assert_called_once()
        call_args = mock_popen.call_args

        # Check command
        assert "python" in call_args[0][0][0], "Should use Python executable"
        assert "-m" in call_args[0][0][1], "Should use -m flag"

        # Check environment variables
        env = call_args[1]["env"]
        assert env["BOS_PARENT_PID"] == "12345", "Should set parent PID"
        assert env["BOS_CHILD_PORT"] == "8081", "Should set child port"
        assert env["BOS_MEMORY_LIMIT"] == "512M", "Should set memory limit"
        assert env["BOS_ORGANS"] == "swarm,knowledge_graph", "Should set organs list"

    @patch("subprocess.Popen")
    @patch("pathlib.Path.write_text")
    @patch("pathlib.Path.mkdir")
    @patch("os.kill")
    def test_spawn_instance_tracks_child_instance(
        self,
        mock_kill,
        _mock_mkdir,
        _mock_write,
        mock_popen,
    ):
        """Test that spawn_instance tracks the child in internal registry."""
        mock_process = Mock()
        mock_process.pid = 54321
        mock_popen.return_value = mock_process

        incubator = OrganIncubator()

        config = {"port": 8081, "memory_limit": "512M", "organs": ["swarm"]}

        _child_pid = incubator.spawn_instance(config)

        # Verify child is tracked
        children = incubator.list_child_instances()
        assert len(children) == 1, "Should track one child"
        assert children[0]["pid"] == 54321, "Should track correct PID"
        assert children[0]["config"] == config, "Should track config"
        assert children[0]["status"] == "running", "Should show running status"
        mock_kill.assert_called_once_with(54321, 0)

    @patch("subprocess.Popen")
    @patch("pathlib.Path.write_text")
    @patch("pathlib.Path.mkdir")
    def test_spawn_instance_writes_metadata_file(self, _mock_mkdir, mock_write, mock_popen):
        """Test that spawn_instance writes child metadata to file."""
        mock_process = Mock()
        mock_process.pid = 54321
        mock_popen.return_value = mock_process

        incubator = OrganIncubator()

        config = {"port": 8081, "memory_limit": "512M", "organs": ["swarm"]}

        incubator.spawn_instance(config)

        # Verify metadata file was written
        assert mock_write.called, "Should write metadata file"

        # Verify metadata content
        written_content = mock_write.call_args[0][0]
        metadata = json.loads(written_content)

        assert metadata["pid"] == 54321, "Metadata should contain PID"
        assert metadata["config"] == config, "Metadata should contain config"
        assert "parent_pid" in metadata, "Metadata should contain parent PID"
        assert "started_at" in metadata, "Metadata should contain timestamp"

    def test_spawn_instance_wraps_supported_configuration_failures_in_runtime_error(self):
        """Configuration type errors after required-key validation are wrapped."""
        incubator = OrganIncubator()

        config = {
            "port": 8081,
            "memory_limit": "512M",
            "organs": ["swarm", 42],
        }

        with pytest.raises(RuntimeError, match="Failed to spawn child instance") as exc_info:
            incubator.spawn_instance(config)

        assert isinstance(exc_info.value.__cause__, TypeError)

    @patch("subprocess.Popen", side_effect=OSError("spawn failed"))
    def test_spawn_instance_wraps_supported_subprocess_failures_in_runtime_error(self, mock_popen):
        """Subprocess startup failures are surfaced as RuntimeError."""
        incubator = OrganIncubator()

        config = {
            "port": 8081,
            "memory_limit": "512M",
            "organs": ["swarm"],
        }

        with pytest.raises(RuntimeError, match="Failed to spawn child instance") as exc_info:
            incubator.spawn_instance(config)

        assert isinstance(exc_info.value.__cause__, OSError)
        mock_popen.assert_called_once()

    @patch("subprocess.Popen")
    @patch("pathlib.Path.write_text", side_effect=OSError("disk full"))
    @patch("pathlib.Path.mkdir")
    def test_spawn_instance_cleans_up_child_tracking_when_metadata_write_fails(
        self,
        mock_mkdir,
        mock_write,
        mock_popen,
    ):
        """Metadata write failures remove partial tracking and terminate the child."""
        mock_process = Mock()
        mock_process.pid = 54321
        mock_popen.return_value = mock_process

        incubator = OrganIncubator()
        config = {
            "port": 8081,
            "memory_limit": "512M",
            "organs": ["swarm"],
        }

        with pytest.raises(RuntimeError, match="Failed to spawn child instance") as exc_info:
            incubator.spawn_instance(config)

        assert isinstance(exc_info.value.__cause__, OSError)
        assert getattr(incubator, "_child_instances", {}) == {}
        assert incubator.list_child_instances() == []
        mock_process.terminate.assert_called_once_with()
        mock_write.assert_called_once()
        assert mock_mkdir.call_args_list[0].kwargs == {"parents": True, "exist_ok": True}


class TestListChildInstances:
    """Test suite for list_child_instances method."""

    def test_list_child_instances_empty(self):
        """Test list_child_instances returns empty list when no children."""
        incubator = OrganIncubator()
        children = incubator.list_child_instances()
        assert children == [], "Should return empty list when no children"

    @patch("subprocess.Popen")
    @patch("pathlib.Path.write_text")
    @patch("pathlib.Path.mkdir")
    @patch("os.kill")
    def test_list_child_instances_returns_all(
        self,
        mock_kill,
        _mock_mkdir,
        _mock_write,
        mock_popen,
    ):
        """Test list_child_instances returns all tracked children."""
        # Create two mock processes
        mock_process1 = Mock()
        mock_process1.pid = 54321
        mock_process2 = Mock()
        mock_process2.pid = 54322
        mock_popen.side_effect = [mock_process1, mock_process2]

        incubator = OrganIncubator()

        # Spawn two children
        config1 = {"port": 8081, "memory_limit": "512M", "organs": ["swarm"]}
        config2 = {"port": 8082, "memory_limit": "1G", "organs": ["knowledge_graph"]}

        incubator.spawn_instance(config1)
        incubator.spawn_instance(config2)

        # List children
        children = incubator.list_child_instances()

        assert len(children) == 2, "Should return two children"
        assert children[0]["pid"] == 54321, "Should have first child"
        assert children[1]["pid"] == 54322, "Should have second child"


class TestTerminateChildInstance:
    """Test suite for terminate_child_instance method."""

    def test_terminate_child_instance_no_children(self):
        """Test terminate_child_instance returns False when no children tracked."""
        incubator = OrganIncubator()
        result = incubator.terminate_child_instance(12345)
        assert not result, "Should return False when no children"

    @patch("subprocess.Popen")
    @patch("pathlib.Path.write_text")
    @patch("pathlib.Path.mkdir")
    @patch("pathlib.Path.exists", return_value=False)
    @patch("os.kill")
    def test_terminate_child_instance_sends_sigterm(
        self,
        mock_kill,
        _mock_exists,
        _mock_mkdir,
        _mock_write,
        mock_popen,
    ):
        """Test that terminate_child_instance sends SIGTERM first."""
        mock_process = Mock()
        mock_process.pid = 54321
        mock_popen.return_value = mock_process

        incubator = OrganIncubator()

        config = {"port": 8081, "memory_limit": "512M", "organs": ["swarm"]}
        incubator.spawn_instance(config)

        # Terminate should raise OSError (process already dead)
        mock_kill.side_effect = OSError("No such process")

        result = incubator.terminate_child_instance(54321)

        assert result is True, "Should return True on successful termination"
        assert mock_kill.call_args_list[0].args == (54321, signal.SIGTERM)
        assert mock_kill.call_args_list[1].args == (54321, 0)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
