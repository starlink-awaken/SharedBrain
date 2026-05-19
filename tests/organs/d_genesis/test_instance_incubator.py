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
# Test Instance Incubator ≡ Test
# 内涵 ≝ {Test, Instance, Incubator}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestInstanceIncubator)}
# 功能 ⊢ {Test_Instance, Instance_Incubator, Incubator_Init}
# =============================================================================

"""
Tests for InstanceIncubator — B-OS instance reproduction manager.
"""

from unittest.mock import MagicMock, patch

import pytest

# Skip all tests if docker is not installed
docker = pytest.importorskip("docker")
from docker.errors import APIError

from organs.D_Genesis.organs.instances.config_loader import (
    ConfigLoader,
    InstanceConfig,
)
from organs.D_Genesis.organs.instances.instance_incubator import (
    InstanceIncubator,
)


@pytest.fixture
def mock_config():
    """Fixture for mock instance configuration."""
    return InstanceConfig(
        docker_image="sharedbrain-bos:latest",
        environment={"TEST": "value"},
        resource_limits={"memory": "512m"},
        port_mappings={"api": 7420},
    )


@pytest.fixture
def mock_docker_client():
    """Fixture for mock Docker client."""
    client = MagicMock()
    container = MagicMock()
    container.id = "test-container-id-123456"
    container.status = "running"
    client.containers.run.return_value = container
    client.containers.get.return_value = container
    return client


class TestSpawnInstance:
    """Test suite for spawn_instance method."""

    @pytest.mark.asyncio
    async def test_spawn_instance_success(self, mock_docker_client, mock_config):
        """Test successful instance spawning."""
        # Arrange
        with patch("docker.from_env", return_value=mock_docker_client):
            with patch.object(ConfigLoader, "load_template", return_value=mock_config):
                incubator = InstanceIncubator()

                # Act
                result = await incubator.spawn_instance(
                    template_name="default",
                    instance_id="test-instance-1",
                )

                # Assert
                assert result.success is True
                assert result.container_id == "test-container-id-123456"
                assert result.health_status == "healthy"
                assert "test-instance-1" in result.connection_info["instance_id"]

    @pytest.mark.asyncio
    async def test_spawn_instance_invalid_template(self):
        """Test spawning with non-existent template."""
        # Arrange
        with patch("docker.from_env"):
            incubator = InstanceIncubator()

            # Act
            result = await incubator.spawn_instance(
                template_name="nonexistent",
                instance_id="test-instance-2",
            )

            # Assert
            assert result.success is False
            assert "Template 'nonexistent' not found" in result.error_message

    @pytest.mark.asyncio
    async def test_spawn_instance_docker_error(self, mock_docker_client, mock_config):
        """Test spawning when Docker API fails."""
        # Arrange
        mock_docker_client.containers.run.side_effect = APIError("Docker error")

        with patch("docker.from_env", return_value=mock_docker_client):
            with patch.object(ConfigLoader, "load_template", return_value=mock_config):
                incubator = InstanceIncubator()

                # Act
                result = await incubator.spawn_instance(
                    template_name="default",
                    instance_id="test-instance-3",
                )

                # Assert
                assert result.success is False
                assert "Docker error" in result.error_message

    @pytest.mark.asyncio
    async def test_config_inheritance(self, mock_docker_client, mock_config):
        """Test configuration inheritance from parent."""
        # Arrange
        with patch("docker.from_env", return_value=mock_docker_client):
            with patch.object(ConfigLoader, "load_template", return_value=mock_config):
                incubator = InstanceIncubator()

                # Act
                result = await incubator.spawn_instance(
                    template_name="default",
                    instance_id="test-instance-4",
                    parent_id="parent-instance-1",
                )

                # Assert
                assert result.success is True
                assert result.connection_info["parent_id"] == "parent-instance-1"

    @pytest.mark.asyncio
    async def test_config_override(self, mock_docker_client, mock_config):
        """Test configuration override."""
        # Arrange
        with patch("docker.from_env", return_value=mock_docker_client):
            with patch.object(ConfigLoader, "load_template", return_value=mock_config):
                with patch.object(ConfigLoader, "apply_overrides", return_value=mock_config):
                    incubator = InstanceIncubator()

                    # Act
                    result = await incubator.spawn_instance(
                        template_name="default",
                        instance_id="test-instance-5",
                        config_overrides={"environment": {"OVERRIDE": "value"}},
                    )

                    # Assert
                    assert result.success is True


class TestCleanupOnFailure:
    """Test suite for cleanup on spawn failure."""

    @pytest.mark.asyncio
    async def test_cleanup_on_docker_failure(self, mock_docker_client, mock_config):
        """Test that containers are cleaned up when spawn fails."""
        # Arrange
        mock_docker_client.containers.run.side_effect = APIError("Create failed")
        mock_container = MagicMock()
        mock_container.id = "failed-container-id"
        mock_docker_client.containers.get.return_value = mock_container

        with patch("docker.from_env", return_value=mock_docker_client):
            with patch.object(ConfigLoader, "load_template", return_value=mock_config):
                incubator = InstanceIncubator()

                # Mock the provision to return a container ID before failing
                with patch.object(incubator, "_provision_container", return_value=mock_container):
                    with patch.object(
                        incubator, "_establish_umbilical", side_effect=Exception("Umbilical failed")
                    ):
                        # Act
                        result = await incubator.spawn_instance(
                            template_name="default",
                            instance_id="test-instance-fail",
                        )

                        # Assert
                        assert result.success is False
                        mock_container.remove.assert_called_once_with(force=True)
