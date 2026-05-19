from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Layer: L3
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Swarm Radar Governance ≡ Test
# 内涵 ≝ {Test, Swarm, Radar, Governance}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestSwarmRadarGovernance)}
# 功能 ⊢ {Test_Swarm, Swarm_Radar, Radar_Init}
# =============================================================================



from types import SimpleNamespace

from bin.bos_cli import main as cli_main


class _FakeTable:
    def __init__(self) -> None:
        self.rows: list[tuple[str, ...]] = []

    def add_row(self, *cells: str) -> None:
        self.rows.append(cells)


def test_handle_swarm_radar_renders_governance_and_control_plane(monkeypatch) -> None:
    tables: list[_FakeTable] = []
    printed: list[object] = []

    def _fake_create_table(*_args, **_kwargs) -> _FakeTable:
        table = _FakeTable()
        tables.append(table)
        return table

    monkeypatch.setattr(
        cli_main,
        "bos_call",
        lambda _uri: {
            "status": "success",
            "data": [
                {
                    "worker_id": "worker-radar-1",
                    "state": "STARVING",
                    "governance_status": "DEGRADED",
                    "last_governance_action": "DOWNGRADE",
                    "last_governance_reason": "safe mode",
                    "eu_budget": 0.5,
                    "eu_consumed": 0.25,
                    "control_plane": "cockpit",
                    "controller_node_id": "cockpit-root",
                    "capabilities": ["review", "audit"],
                }
            ],
        },
    )
    monkeypatch.setattr(cli_main, "create_table", _fake_create_table)
    monkeypatch.setattr(cli_main.console, "print", lambda obj: printed.append(obj))

    cli_main.handle_swarm_radar(SimpleNamespace(worker_id=None))

    assert len(tables) == 1
    assert tables[0].rows == [
        (
            "worker-radar-1",
            "STARVING",
            "[yellow]DEGRADED[/]",
            "DOWNGRADE (safe mode)",
            "0.5",
            "0.2 (50.0%)",
            "cockpit:cockpit-root",
            "review, audit",
        )
    ]
    assert tables[0] in printed


def test_handle_swarm_radar_filters_by_worker_id(monkeypatch) -> None:
    tables: list[_FakeTable] = []

    def _fake_create_table(*_args, **_kwargs) -> _FakeTable:
        table = _FakeTable()
        tables.append(table)
        return table

    monkeypatch.setattr(
        cli_main,
        "bos_call",
        lambda _uri: {
            "status": "success",
            "data": [
                {
                    "worker_id": "worker-radar-1",
                    "state": "ACTIVE",
                    "governance_status": "ACTIVE",
                    "eu_budget": 2.0,
                    "eu_consumed": 0.25,
                    "control_plane": "",
                    "controller_node_id": "",
                    "capabilities": ["review"],
                },
                {
                    "worker_id": "worker-radar-2",
                    "state": "STARVING",
                    "governance_status": "DEGRADED",
                    "last_governance_action": "DOWNGRADE",
                    "last_governance_reason": "safe mode",
                    "eu_budget": 0.5,
                    "eu_consumed": 0.25,
                    "control_plane": "cockpit",
                    "controller_node_id": "cockpit-root",
                    "capabilities": ["audit"],
                },
            ],
        },
    )
    monkeypatch.setattr(cli_main, "create_table", _fake_create_table)
    monkeypatch.setattr(cli_main.console, "print", lambda _obj: None)

    cli_main.handle_swarm_radar(SimpleNamespace(worker_id="worker-radar-2"))

    assert len(tables) == 1
    assert tables[0].rows == [
        (
            "worker-radar-2",
            "STARVING",
            "[yellow]DEGRADED[/]",
            "DOWNGRADE (safe mode)",
            "0.5",
            "0.2 (50.0%)",
            "cockpit:cockpit-root",
            "audit",
        )
    ]


def test_swarm_radar_parser_supports_worker_filter() -> None:
    import argparse

    from bin.bos_cli.command_registry import register_all_commands

    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command")
    register_all_commands(subparsers)

    args = parser.parse_args(["swarm", "radar", "--worker-id", "worker-radar-2"])

    assert args.command == "swarm"
    assert args.swarm_cmd == "radar"
    assert args.worker_id == "worker-radar-2"
