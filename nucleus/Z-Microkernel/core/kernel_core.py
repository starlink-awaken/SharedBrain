"""
---
Type: Core Component
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md
Layer: L0
Constraint: "[!!] MICROKERNEL_CORE_COMPONENT_WITH_MINIMAL_DEPENDENCIES"
Summary: 'KernelCore — The foundational core of the microkernel'
Tags:
- kernel
- core
- foundation
---
"""

# 🧠 KernelCore - The foundational core of the microkernel
# Purpose: Provide the essential kernel services with minimal dependencies

import logging
import os
import sys
from typing import Any

_log = logging.getLogger(__name__)
if "BOS_ROOT" in os.environ:
    pass

# Import Interface
if "BOS_ROOT" in os.environ:
    sys.path.insert(0, os.environ["BOS_ROOT"])
else:
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../../")))

from nucleus.interfaces import IOrgan

_log = logging.getLogger(__name__)


class KernelCore(IOrgan):
    """
    The foundational core of the microkernel.

    Responsibilities:
    - Initialize the microkernel environment
    - Manage core services lifecycle
    - Handle fundamental kernel operations
    - Coordinate with other core components
    """

    def __init__(self, config: dict[str, Any] | None = None):
        """
        Initialize the KernelCore.

        Args:
            config: Optional configuration dictionary
        """
        self.metadata_path = "nucleus/Z-Microkernel/core/kernel_core.py"
        self.organ_name = "KernelCore"
        self.organ_id = f"KC-{id(self):x}"
        self.status = "INITIALIZING"

        # Core configuration
        self.config = config or {}
        self.core_services = {}

        # Initialize
        self.initialize()

    def initialize(self) -> None:
        """Initialize the kernel core services."""
        self.status = "ACTIVE"
        logging.info(f"[KernelCore] {self.organ_id} initialized")

    def shutdown(self) -> None:
        """Shutdown the kernel core services."""
        self.status = "SHUTDOWN"
        logging.info(f"[KernelCore] {self.organ_id} shutdown")

    def register_service(self, name: str, service: Any) -> None:
        """Register a core service."""
        self.core_services[name] = service

    def get_service(self, name: str) -> Any:
        """Get a registered core service."""
        return self.core_services.get(name)

    def health_check(self) -> dict[str, Any]:
        """Perform a health check of the kernel core."""
        return {
            "status": self.status,
            "organ_id": self.organ_id,
            "organ_name": self.organ_name,
            "core_services_count": len(self.core_services),
            "timestamp": __import__("time").time(),
        }


def get_kernel_core(config: dict[str, Any] | None = None) -> KernelCore:
    """Get a KernelCore instance."""
    return KernelCore(config)
