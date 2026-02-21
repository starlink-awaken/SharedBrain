"""Sprint 0 Calibration Integration Tests.

Validates all ECU accounting scenarios (issuance, earning, spending, recovery,
risk controls), auto-approval workflow routing, and Separation of Duties invariants.

Uses SOFT_MODE switch and freezegun time simulation.
"""

import os
import sys
import json
import math
import pytest

# Import EventLogManager from the memory module
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "..", "memory"))
from event_log import EventLogManager


# ============================================================================
# Shared Constants — Sprint 0 Calibration Catalog
# ============================================================================

# Issuance parameters
BASE_CAP = 1000  # Base ECU cap

TEAM_SIZE_MULTIPLIERS = {
    "small": 1.0,  # 1-3 agents
    "medium": 1.5,  # 4-6 agents
    "large": 2.0,  # 7+ agents
}

SPRINT_DURATION_FACTORS = {
    "1week": 1.0,
    "2week": 1.8,
}

# Complexity weights (ECU)
COMPLEXITY_WEIGHTS = {
    "low": 10,
    "medium": 25,
    "high": 50,
}

# Quality multipliers
QUALITY_MULTIPLIERS = {
    "accepted": 0.8,
    "standard": 1.0,
    "exceptional": 1.2,
}

# Time bonus
TIME_BONUS = {
    "late": 0.9,
    "on_time": 1.0,
    "early": 1.1,
}

# Spending catalog (milli-ECU)
SPEND_CATALOG = {
    "agent_instantiation": 5000,  # 5 ECU
    "tool_simple": 1000,  # 1 ECU
    "tool_complex": 3000,  # 3 ECU
    "file_create": 2000,  # 2 ECU
    "file_modify": 1000,  # 1 ECU
    "review": 10000,  # 10 ECU
    "sprint_planning": 15000,  # 15 ECU
}


# ============================================================================
# Fixtures
# ============================================================================


@pytest.fixture
def ecu_manager(tmp_path):
    """Create isolated EventLogManager with temp DB."""
    db_path = str(tmp_path / "test_calibration.db")
    return EventLogManager(db_path=db_path)


@pytest.fixture
def interrupt_queue(tmp_path):
    """Create empty interrupt queue file."""
    queue_path = str(tmp_path / "interrupt_queue.json")
    with open(queue_path, "w") as f:
        json.dump([], f)
    return queue_path


# ============================================================================
# Helper Functions
# ============================================================================


def compute_sprint_cap(team_size: str, duration: str) -> int:
    """Compute SprintCap in ECU (not milli-ECU).

    Formula: SprintCap = BaseCap × TeamSizeMultiplier × SprintDurationFactor
    """
    multiplier = TEAM_SIZE_MULTIPLIERS[team_size]
    factor = SPRINT_DURATION_FACTORS[duration]
    return int(BASE_CAP * multiplier * factor)


def compute_earned_ecu(complexity: str, quality: str, timing: str) -> int:
    """Compute EarnedECU using floor.

    Formula: EarnedECU = ComplexityWeight × QualityMultiplier × TimeBonus (floor)
    """
    weight = COMPLEXITY_WEIGHTS[complexity]
    mult = QUALITY_MULTIPLIERS[quality]
    bonus = TIME_BONUS[timing]
    return math.floor(weight * mult * bonus)


# ============================================================================
# Test Class: ECU Issuance Scenarios (ECU-ISS-001/002/003)
# ============================================================================


class TestECUIssuance:
    """Validate SprintCap = BaseCap × TeamSizeMultiplier × SprintDurationFactor."""

    def test_iss_001_small_team_1week(self):
        """ECU-ISS-001: 1-3 agents, 1-week sprint → 1000 ECU."""
        cap = compute_sprint_cap("small", "1week")
        assert cap == 1000, f"Expected 1000, got {cap}"

    def test_iss_002_medium_team_1week(self):
        """ECU-ISS-002: 4-6 agents, 1-week sprint → 1500 ECU."""
        cap = compute_sprint_cap("medium", "1week")
        assert cap == 1500, f"Expected 1500, got {cap}"

    def test_iss_003_large_team_2week(self):
        """ECU-ISS-003: 7+ agents, 2-week sprint → 3600 ECU."""
        cap = compute_sprint_cap("large", "2week")
        assert cap == 3600, f"Expected 3600, got {cap}"


# ============================================================================
# Test Class: ECU Earning Scenarios (ECU-EARN-001/002/003)
# ============================================================================


class TestECUEarning:
    """Validate EarnedECU = ComplexityWeight × QualityMultiplier × TimeBonus."""

    def test_earn_001_medium_standard_ontime(self, ecu_manager):
        """ECU-EARN-001: Medium complexity, standard quality, on-time → 25 ECU."""
        earned = compute_earned_ecu("medium", "standard", "on_time")
        assert earned == 25, f"Expected 25, got {earned}"
        # Also record in ledger to verify flow
        result = ecu_manager.record_earn("sprint-0", "agent-a", "earn-001", earned * 1000)
        assert result is not None

    def test_earn_002_high_exceptional_early(self, ecu_manager):
        """ECU-EARN-002: High complexity, exceptional quality, early → 66 ECU."""
        earned = compute_earned_ecu("high", "exceptional", "early")
        assert earned == 66, f"Expected 66, got {earned}"
        result = ecu_manager.record_earn("sprint-0", "agent-b", "earn-002", earned * 1000)
        assert result is not None

    def test_earn_003_low_accepted_late(self, ecu_manager):
        """ECU-EARN-003: Low complexity, accepted quality, late → 7 ECU (floor)."""
        earned = compute_earned_ecu("low", "accepted", "late")
        assert earned == 7, f"Expected 7, got {earned}"
        result = ecu_manager.record_earn("sprint-0", "agent-c", "earn-003", earned * 1000)
        assert result is not None
