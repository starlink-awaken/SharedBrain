"""Facade: Re-export from Z-Spore interfaces (TD-023 migration)."""
from nucleus.Z_Spore.interfaces.swarm import (  # noqa: F401
    WorkerState,
    WorkerHandle,
    TaskResult,
    WorkerBundle,
    CrystalProposal,
    MetabolicReport,
    ISwarmLifecycle,
    IMetabolicMonitor,
    ICrystallizationEngine,
    INectarEngine,
)

