# ---
# domain: bin
# layer: unit
# status: active
# ---
from __future__ import annotations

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
