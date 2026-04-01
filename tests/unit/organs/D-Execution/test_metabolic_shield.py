"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Authority: organs/D-Execution/AGENTS.md
Layer: L3
---
"""

from __future__ import annotations

import subprocess
from unittest.mock import MagicMock

import psutil
import pytest

from organs.D_Execution.organs.intent_particle import IntentParticle
from organs.D_Execution.organs.metabolic_monitor import MetabolicMonitor


def test_metabolic_shield_limits_process_priority() -> None:
    """Resource shield should lower the target process priority when possible."""
    monitor = MetabolicMonitor(MagicMock())
    particle = IntentParticle(intent="High CPU Task")
    proc = subprocess.Popen(["sleep", "10"])
    particle.pid = proc.pid

    try:
        success = monitor.apply_shield(particle, cpu_limit=0.5)

        assert success is True
        assert psutil.Process(proc.pid).nice() > 0
    finally:
        proc.terminate()
        proc.wait(timeout=5)


@pytest.mark.skip(reason="MetabolicLock enforcement path is not implemented yet.")
def test_metabolic_shield_enforcement() -> None:
    """Placeholder for future hard-limit enforcement coverage."""
