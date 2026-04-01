# ---
# domain: Z-Microkernel
# layer: microkernel
# status: active
# ---
from __future__ import annotations

import logging
import time
from dataclasses import dataclass, field

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError:

    class BaseMembrane:
        metadata_path = ""

        def __init__(self, **kw: object) -> None:
            pass

        def get_status(self) -> dict:
            return {"status": "active"}

        def health_check(self) -> bool:
            return True


logger = logging.getLogger(__name__)


@dataclass
class ServiceEndpoint:
    service_id: str
    name: str
    address: str
    port: int
    protocol: str = "http"
    metadata: dict = field(default_factory=dict)
    health: str = "healthy"
    registered_at: float = field(default_factory=time.time)
    last_seen: float = field(default_factory=time.time)


class ServiceDiscoveryRegistry(BaseMembrane):
    """Registry for discovering and managing service endpoints."""

    def __init__(self, metadata_path: str = "service_discovery_registry") -> None:
        super().__init__(metadata_path=metadata_path)
        self._services: dict[str, ServiceEndpoint] = {}

    def register(self, endpoint: ServiceEndpoint) -> None:
        endpoint.registered_at = time.time()
        endpoint.last_seen = endpoint.registered_at
        self._services[endpoint.service_id] = endpoint
        logger.info("Registered service %s (%s)", endpoint.service_id, endpoint.name)

    def deregister(self, service_id: str) -> None:
        if service_id not in self._services:
            raise KeyError(f"Service {service_id!r} not found")
        del self._services[service_id]
        logger.info("Deregistered service %s", service_id)

    def discover(self, name: str) -> list[ServiceEndpoint]:
        return [ep for ep in self._services.values() if ep.name == name]

    def discover_healthy(self, name: str) -> list[ServiceEndpoint]:
        return [
            ep
            for ep in self._services.values()
            if ep.name == name and ep.health == "healthy"
        ]

    def heartbeat(self, service_id: str) -> None:
        if service_id not in self._services:
            raise KeyError(f"Service {service_id!r} not found")
        self._services[service_id].last_seen = time.time()

    def get_stale(self, max_age_seconds: float = 60.0) -> list[str]:
        cutoff = time.time() - max_age_seconds
        return [
            sid
            for sid, ep in self._services.items()
            if ep.last_seen < cutoff
        ]

    def list_all(self) -> list[ServiceEndpoint]:
        return list(self._services.values())

    def get_by_protocol(self, protocol: str) -> list[ServiceEndpoint]:
        return [ep for ep in self._services.values() if ep.protocol == protocol]
