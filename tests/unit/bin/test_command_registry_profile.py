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
# Test Command Registry Profile ≡ Test
# 内涵 ≝ {Test, Command, Registry, Profile}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestCommandRegistryProfile)}
# 功能 ⊢ {Test_Command, Command_Registry, Registry_Init}
# =============================================================================

# ---
# domain: bin
# layer: unit
# status: active
# ---

import argparse

from bin.bos_cli import command_registry


def test_register_all_commands_skips_eager_parsers_in_minimal_profile(monkeypatch) -> None:
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command")
    monkeypatch.setenv("BOS_CLI_PROFILE", "minimal")

    calls = {"eager": 0}

    def _marker(_subparsers) -> None:
        calls["eager"] += 1

    monkeypatch.setattr(command_registry, "_register_eager_module_parsers", _marker)

    command_registry.register_all_commands(subparsers)

    assert calls["eager"] == 0


def test_register_all_commands_runs_eager_parsers_by_default(monkeypatch) -> None:
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command")
    monkeypatch.delenv("BOS_CLI_PROFILE", raising=False)

    calls = {"eager": 0}

    def _marker(_subparsers) -> None:
        calls["eager"] += 1

    monkeypatch.setattr(command_registry, "_register_eager_module_parsers", _marker)

    command_registry.register_all_commands(subparsers)

    assert calls["eager"] == 1
