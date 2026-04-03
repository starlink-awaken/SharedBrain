from __future__ import annotations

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
