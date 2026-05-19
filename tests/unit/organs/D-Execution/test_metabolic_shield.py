from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Authority: organs/D-Execution/AGENTS.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Metabolic Shield ≡ Test
# 内涵 ≝ {Test, Metabolic, Shield}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestMetabolicShield)}
# 功能 ⊢ {Test_Metabolic, Metabolic_Shield, Shield_Init}
# =============================================================================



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
