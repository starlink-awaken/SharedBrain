from __future__ import annotations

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
# Test Journey R4 Mega Exception Governance ≡ Test
# 内涵 ≝ {Test, Journey, R4, Mega, Exception, Governance}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestJourneyR4MegaExceptionGovernance)}
# 功能 ⊢ {Test_Journey, Journey_R4, R4_Init}
# =============================================================================

# ---
# domain: tests
# layer: unit
# status: active
# ---

import io
import runpy
import threading
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

import pytest

from nucleus.Z_Spore.interfaces import rbac as rbac_module
from organs.D_Governance.organs import evolution_metrics as evolution_metrics_module
from organs.D_Governance.organs import harvest_scheduler as harvest_scheduler_module

PROJECT_ROOT = Path(__file__).resolve().parents[2]
JOURNEY_PATH = PROJECT_ROOT / "tests/journey_r4_mega.py"


class ExternalJourneyError(RuntimeError):
    """RuntimeError raised by an external dependency during the mega journey."""


def _run_journey_script(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(PROJECT_ROOT)
    with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
        runpy.run_path(str(JOURNEY_PATH), run_name="__main__")


def test_journey_r4_mega_propagates_external_concurrent_rbac_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    original_add_role = rbac_module.RBACManager.add_role

    def patched_add_role(self, principal_id: str, role_name: str) -> None:
        if principal_id == "shared-svc":
            raise ExternalJourneyError("concurrent rbac failed")
        original_add_role(self, principal_id, role_name)

    monkeypatch.setattr(rbac_module.RBACManager, "add_role", patched_add_role)

    with pytest.raises(ExternalJourneyError, match="concurrent rbac failed"):
        _run_journey_script(monkeypatch)


def test_journey_r4_mega_propagates_external_remove_role_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    original_remove_role = rbac_module.RBACManager.remove_role

    def patched_remove_role(self, principal_id: str, role_name: str) -> None:
        if role_name == "role-that-never-existed":
            raise ExternalJourneyError("remove_role failed")
        original_remove_role(self, principal_id, role_name)

    monkeypatch.setattr(rbac_module.RBACManager, "remove_role", patched_remove_role)

    with pytest.raises(ExternalJourneyError, match="remove_role failed"):
        _run_journey_script(monkeypatch)


def test_journey_r4_mega_propagates_external_concurrent_schedule_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    original_schedule = harvest_scheduler_module.HarvestScheduler.schedule

    def patched_schedule(self, name: str, target: str, interval_hours: float) -> dict:
        if name.startswith("concurrent-c"):
            raise ExternalJourneyError("concurrent schedule failed")
        return original_schedule(self, name, target, interval_hours)

    monkeypatch.setattr(harvest_scheduler_module.HarvestScheduler, "schedule", patched_schedule)

    with pytest.raises(ExternalJourneyError, match="concurrent schedule failed"):
        _run_journey_script(monkeypatch)


def test_journey_r4_mega_propagates_external_zero_interval_schedule_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    original_schedule = harvest_scheduler_module.HarvestScheduler.schedule

    def patched_schedule(self, name: str, target: str, interval_hours: float) -> dict:
        if interval_hours == 0.0:
            raise ExternalJourneyError("zero interval failed")
        return original_schedule(self, name, target, interval_hours)

    monkeypatch.setattr(harvest_scheduler_module.HarvestScheduler, "schedule", patched_schedule)

    with pytest.raises(ExternalJourneyError, match="zero interval failed"):
        _run_journey_script(monkeypatch)


def test_journey_r4_mega_propagates_external_concurrent_snapshot_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    original_take_snapshot = evolution_metrics_module.EvolutionMetrics.take_snapshot

    def patched_take_snapshot(self):
        if threading.current_thread() is not threading.main_thread():
            raise ExternalJourneyError("concurrent snapshot failed")
        return original_take_snapshot(self)

    monkeypatch.setattr(
        evolution_metrics_module.EvolutionMetrics,
        "take_snapshot",
        patched_take_snapshot,
    )

    with pytest.raises(ExternalJourneyError, match="concurrent snapshot failed"):
        _run_journey_script(monkeypatch)
