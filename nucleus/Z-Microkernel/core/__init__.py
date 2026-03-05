"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md
Layer: L0
Constraint: "[!!] CORE_MODULE_INITIALIZER"
Summary: 'Initialize the core modules of the microkernel'
Tags:
- initialization
- core
- modules
---
"""
import logging

# 🚀 Core Module Initializer
# Purpose: Initialize and expose all core modules of the microkernel

from .config_loader import ConfigLoader, get_config_loader
from .domain_bus_client import DomainBusClient, get_domain_bus_client
from .health_monitor import HealthMonitor, get_health_monitor
from .kernel_core import KernelCore, get_kernel_core
from .metabolic_monitor import MetabolicMonitor, get_metabolic_monitor
from .metrics_collector import MetricsCollector, get_metrics_collector
from .output_reshaper import OutputReshaper, get_output_reshaper
from .security_manager import SecurityManager, get_security_manager
from .snapshot_manager import SnapshotManager, get_snapshot_manager
from .sovereign_shield import SovereignShield, get_sovereign_shield
from .system_logger import SystemLogger, get_system_logger
from .uri_router import URIRouter, get_uri_router

_log = logging.getLogger(__name__)
    # Core modules

__all__ = [
    # Core modules
    "KernelCore",
    "get_kernel_core",
    # Communication modules
    "URIRouter",
    "get_uri_router",
    "DomainBusClient",
    "get_domain_bus_client",
    # Security modules
    "SovereignShield",
    "get_sovereign_shield",
    "SecurityManager",
    "get_security_manager",
    # Monitoring modules
    "MetabolicMonitor",
    "get_metabolic_monitor",
    "HealthMonitor",
    "get_health_monitor",
    # Utility modules
    "OutputReshaper",
    "get_output_reshaper",
    "SnapshotManager",
    "get_snapshot_manager",
    # Infrastructure modules
    "SystemLogger",
    "get_system_logger",
    "MetricsCollector",
    "get_metrics_collector",
    "ConfigLoader",
    "get_config_loader",
]
