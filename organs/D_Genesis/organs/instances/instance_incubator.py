from __future__ import annotations

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Team-Alpha'
Authority: MASTER-BLUEPRINT.md
Layer: L3
Summary: 'InstanceIncubator — B-OS instance reproduction manager.'
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Instance Incubator ≡ Module
# 内涵 ≝ {Instance, Incubator}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, InstanceIncubator)}
# 功能 ⊢ {Instance_Incubator, Init_Instance, Validate_Incubator}
# =============================================================================



import asyncio
import logging
import random
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from typing import Any

import docker
from docker.errors import APIError, DockerException
from docker.models.containers import Container

from organs.D_Genesis.organs.instances.config_loader import (
    ConfigLoader,
    InstanceConfig,
)

_log = logging.getLogger(__name__)


@dataclass
class SpawnResult:
    """Result of an instance spawn operation."""

    success: bool
    container_id: str | None = None
    connection_info: dict[str, Any] = field(default_factory=dict)
    error_message: str | None = None
    health_status: str = "unknown"

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "success": self.success,
            "container_id": self.container_id,
            "connection_info": self.connection_info,
            "error_message": self.error_message,
            "health_status": self.health_status,
        }


class InstanceIncubator:
    """B-OS instance reproduction manager.

    Manages the lifecycle of complete B-OS instances (Docker containers),
    as opposed to individual organs. This enables meta-reproduction —
    the ability to spawn new digital life forms from templates.

    Responsibilities
    ----------------
    1. Load instance template configurations
    2. Provision Docker containers with proper isolation
    3. Establish umbilical connections (parent-child communication)
    4. Monitor instance health
    5. Handle cleanup on failure
    """

    def __init__(self, config_loader: ConfigLoader | None = None) -> None:
        """Initialize the instance incubator.

        Parameters
        ----------
        config_loader:
            Optional configuration loader instance. Creates a new one if None.
        """
        self._config_loader = config_loader or ConfigLoader()
        self._logger = logging.getLogger(__name__)

        try:
            self._docker_client = docker.from_env()
            self._logger.info("Connected to Docker daemon")
        except DockerException as exc:
            self._logger.error("Failed to connect to Docker: %s", exc)
            raise

    async def spawn_instance(
        self,
        template_name: str,
        instance_id: str,
        parent_id: str | None = None,
        config_overrides: dict[str, Any] | None = None,
    ) -> SpawnResult:
        """Spawn a new B-OS instance from a template.

        This is the core reproduction method. It:
        1. Loads the template configuration
        2. Applies inheritance from parent (if any)
        3. Provisions a Docker container
        4. Establishes umbilical connection
        5. Starts health monitoring

        Parameters
        ----------
        template_name:
            Name of the instance template.
        instance_id:
            Unique identifier for the new instance.
        parent_id:
            Optional parent instance ID for configuration inheritance.
        config_overrides:
            Optional configuration overrides.

        Returns
        -------
        SpawnResult
            Result object with container ID, connection info, and status.
        """
        result = SpawnResult(success=False)

        try:
            # Step 1: Load template configuration
            config = await self._load_config(template_name, parent_id, config_overrides)

            # Step 2: Provision Docker container
            container = await self._provision_container(instance_id, config)
            result.container_id = container.id

            # Step 3: Establish umbilical connection
            await self._establish_umbilical(instance_id, parent_id, config)

            # Step 4: Start health monitoring
            await self._start_health_monitor(container, instance_id)

            result.success = True
            result.health_status = "healthy"
            result.connection_info = {
                "instance_id": instance_id,
                "container_name": f"sb-{instance_id}",
                "ports": config.port_mappings,
                "parent_id": parent_id,
            }

            self._logger.info(
                "✅ Instance '%s' spawned successfully (container: %s)",
                instance_id,
                container.id[:12],
            )

        except (OSError, RuntimeError, ValueError) as exc:
            result.error_message = str(exc)
            result.health_status = "failed"
            self._logger.error("❌ Failed to spawn instance '%s': %s", instance_id, exc)

            # Cleanup on failure
            if result.container_id:
                await self._cleanup_resources(result.container_id)

        return result

    async def _load_config(
        self,
        template_name: str,
        parent_id: str | None,
        overrides: dict[str, Any] | None,
    ) -> InstanceConfig:
        """Load and prepare instance configuration.

        Parameters
        ----------
        template_name:
            Template name.
        parent_id:
            Optional parent ID for inheritance.
        overrides:
            Configuration overrides.

        Returns
        -------
        InstanceConfig
            Validated configuration object.

        Raises
        ------
        TemplateNotFoundError
            If template does not exist.
        """
        config = self._config_loader.load_template(template_name, parent_id)

        if overrides:
            config = self._config_loader.apply_overrides(config, overrides)

        return config

    async def _provision_container(self, instance_id: str, config: InstanceConfig) -> Container:
        """Provision a Docker container for the instance.

        Parameters
        ----------
        instance_id:
            Instance identifier.
        config:
            Instance configuration.

        Returns
        -------
        Container
            Docker container object.

        Raises
        ------
        APIError
            If container creation fails.
        """
        container_name = f"sb-{instance_id}"

        # Prepare environment variables
        environment = {
            **config.environment,
            "INSTANCE_ID": instance_id,
            "BOS_ROLE": "child",
        }

        # Prepare port mappings
        ports = {
            f"{port}/tcp": port + random.randint(1, 1000) for port in config.port_mappings.values()
        }

        # Prepare volume mounts
        volume_path = f"/data/instances/{instance_id}"
        volumes = {volume_path: {"bind": "/app/data", "mode": "rw"}}

        # Prepare resource limits
        mem_limit = config.resource_limits.get("memory", "512m")
        cpu_quota = config.resource_limits.get("cpu", "0.5")

        try:
            self._logger.info("Creating container '%s'...", container_name)

            container = self._docker_client.containers.run(
                image=config.docker_image,
                name=container_name,
                environment=environment,
                ports=ports,
                volumes=volumes,
                mem_limit=mem_limit,
                cpu_quota=int(float(cpu_quota) * 100000),
                detach=True,
                auto_remove=False,
            )

            self._logger.info("Container '%s' created: %s", container_name, container.id[:12])
            return container

        except APIError as exc:
            self._logger.error("Failed to create container: %s", exc)
            raise

    async def _establish_umbilical(
        self, instance_id: str, parent_id: str | None, config: InstanceConfig
    ) -> None:
        """Establish umbilical connection to parent instance.

        This method initiates the WebSocket connection from child to parent.
        The actual protocol implementation is in UmbilicalProtocol.

        Parameters
        ----------
        instance_id:
            Child instance ID.
        parent_id:
            Parent instance ID (None for root instances).
        config:
            Instance configuration with connection details.
        """
        if not parent_id:
            self._logger.info("Instance '%s' is a root instance, no umbilical needed", instance_id)
            return

        # Umbilical connection will be established by the child instance
        # This method just records the intent
        self._logger.info(
            "Umbilical connection will be established: %s -> %s", instance_id, parent_id
        )

        self._logger.warning(
            "Umbilical WebSocket not yet implemented for instance '%s' → parent '%s'. "
            "Parent-child config sync will not be available.",
            instance_id,
            parent_id,
        )

    async def _start_health_monitor(self, container: Container, instance_id: str) -> None:
        """Start health monitoring for the instance.

        Parameters
        ----------
        container:
            Docker container object.
        instance_id:
            Instance identifier.
        """
        # Health monitoring runs in background
        asyncio.create_task(self._health_check_loop(container, instance_id))
        self._logger.info("Health monitoring started for instance '%s'", instance_id)

    async def _health_check_loop(self, container: Container, instance_id: str) -> None:
        """Background health check loop.

        Parameters
        ----------
        container:
            Docker container to monitor.
        instance_id:
            Instance identifier.
        """
        consecutive_failures = 0
        max_failures = 3

        while True:
            try:
                # Reload container to get fresh status
                container.reload()

                if container.status == "running":
                    health_url = "http://localhost:18080/health/simple"
                    if await self._check_container_health(health_url, instance_id):
                        consecutive_failures = 0
                    else:
                        consecutive_failures += 1
                        self._logger.warning(
                            "Health check failed for '%s' (failures: %d/%d)",
                            instance_id,
                            consecutive_failures,
                            max_failures,
                        )
                else:
                    consecutive_failures += 1
                    self._logger.warning(
                        "Container '%s' not running: %s (failures: %d/%d)",
                        instance_id,
                        container.status,
                        consecutive_failures,
                        max_failures,
                    )

                    if consecutive_failures >= max_failures:
                        self._logger.error(
                            "Instance '%s' unhealthy after %d failures",
                            instance_id,
                            consecutive_failures,
                        )
                        break

            except (OSError, RuntimeError) as exc:
                consecutive_failures += 1
                self._logger.error(
                    "Health check error for '%s': %s (failures: %d/%d)",
                    instance_id,
                    exc,
                    consecutive_failures,
                    max_failures,
                )

            await asyncio.sleep(30)

    async def _check_container_health(self, health_url: str, instance_id: str) -> bool:
        """Perform actual HTTP health check on container."""
        try:
            req = urllib.request.Request(health_url, method="GET")
            resp = await asyncio.to_thread(urllib.request.urlopen, req, timeout=5)
            resp.close()
            return resp.status == 200  # noqa: TRY300
        except (urllib.error.URLError, OSError) as exc:
            self._logger.debug("Health check failed for %s: %s", instance_id, exc)
            return False

    async def _cleanup_resources(self, container_id: str) -> bool:
        """Clean up resources after a failed spawn.

        Parameters
        ----------
        container_id:
            Docker container ID to remove.

        Returns
        -------
        bool
            True if cleanup succeeded, False otherwise.
        """
        try:
            container = self._docker_client.containers.get(container_id)
            container.remove(force=True)
            self._logger.info("Cleaned up container: %s", container_id[:12])
            return True
        except (OSError, RuntimeError) as exc:
            self._logger.warning("Failed to cleanup container %s: %s", container_id, exc)
            return False
