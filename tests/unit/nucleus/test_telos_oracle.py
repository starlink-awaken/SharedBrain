"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
import pytest
import os
from nucleus.Z_Core.L0_Genome.telos_oracle import TelosOracle

@pytest.fixture
def oracle(tmp_path):
    # Setup a dummy TELOS directory
    telos_dir = tmp_path / ".system" / "TELOS"
    telos_dir.mkdir(parents=True)
    (telos_dir / "MISSION.md").write_text("# Mission\nTest Mission")
    (telos_dir / "GOALS.md").write_text("# Goals\n1. Goal A\n2. Goal B")
    (telos_dir / "LIMITS.md").write_text("# Limits\n- Limit X")
    
    # Mock BOS_ROOT to use tmp_path
    os.environ["BOS_ROOT"] = str(tmp_path)
    return TelosOracle()

def test_telos_loading(oracle):
    """Verify that TelosOracle loads files correctly."""
    context = oracle.get_context()
    assert "Mission" in context
    assert "Test Mission" in context
    assert "Goal A" in context
    assert "Limit X" in context

def test_is_aligned_basic(oracle):
    """Verify basic alignment check."""
    # This is a simplified heuristic for Phase 1
    assert oracle.is_aligned("Implement Goal A") is True
    assert oracle.is_aligned("Violate Limit X") is False
