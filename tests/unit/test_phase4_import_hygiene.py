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
# Test Phase4 Import Hygiene ≡ Test
# 内涵 ≝ {Test, Phase4, Import, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestPhase4ImportHygiene)}
# 功能 ⊢ {Test_Phase4, Phase4_Import, Import_Init}
# =============================================================================


from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

TARGETS = (
    "organs/D_Governance/organs/xai/xai_framework.py",
    "organs/D_Governance/organs/governance/federation/federated_learning.py",
    "organs/D-Immunity/organs/quantum_safe_crypto.py",
    "organs/D-Immunity/organs/crypto_integration.py",
    "organs/D-Gateway/organs/edge_computing.py",
    "organs/D-Genesis/organs/self_healing_engine.py",
    "organs/D-Monitoring/organs/xai_integration.py",
    "organs/D-Logos/organs/llm_intelligent_assistant.py",
)


def test_phase4_runtime_modules_do_not_mutate_sys_path() -> None:
    for relative_path in TARGETS:
        source = (ROOT / relative_path).read_text(encoding="utf-8")
        assert "sys.path.insert" not in source, relative_path
        assert "sys.path.append" not in source, relative_path
