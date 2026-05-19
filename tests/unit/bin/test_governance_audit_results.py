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
# Test Governance Audit Results ≡ Test
# 内涵 ≝ {Test, Governance, Audit, Results}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestGovernanceAuditResults)}
# 功能 ⊢ {Test_Governance, Governance_Audit, Audit_Init}
# =============================================================================


import argparse
import json
import sys
import types
from types import SimpleNamespace

import pytest

from bin.bos_cli import governance as cli_governance
from bin.bos_cli.api_client import DaemonConnectionError


class _FakeTable:
    def __init__(self) -> None:
        self.rows: list[tuple[str, ...]] = []

    def add_row(self, *cells: str) -> None:
        self.rows.append(cells)


def _install_result_bus(monkeypatch: pytest.MonkeyPatch, results: list[dict]) -> None:
    result_bus_module = types.ModuleType("result_bus")

    class ResultBus:
        def list_results(self) -> list[dict]:
            return results

    result_bus_module.ResultBus = ResultBus
    monkeypatch.setitem(
        sys.modules,
        "organs.D_Execution.organs.engine.result_bus",
        result_bus_module,
    )


def _raise_daemon_error(*_args, **_kwargs):
    raise DaemonConnectionError("daemon offline")


@pytest.fixture(autouse=True)
def _isolate_governance_session_file(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path,
) -> None:
    """Keep cockpit tests hermetic by defaulting to an empty session file path."""
    monkeypatch.setattr(cli_governance, "SESSION_FILE", tmp_path / ".bos_session")


def test_governance_audit_results_renders_table(monkeypatch: pytest.MonkeyPatch) -> None:
    printed: list[object] = []
    tables: list[_FakeTable] = []
    _install_result_bus(
        monkeypatch,
        [
            {
                "task_id": "task-11",
                "worker_id": "worker-x",
                "orchestration_id": "orch-11",
                "orchestration_target": "agent_cli:review",
                "control_plane": "cockpit",
                "controller_session_id": "sess-11",
                "controller_node_id": "node-11",
                "governance_status": "FROZEN",
                "governance_history": [
                    {
                        "action": "FREEZE",
                        "actor_id": "governance-core",
                        "reason": "manual freeze",
                    }
                ],
            }
        ],
    )
    monkeypatch.setattr(cli_governance, "bos_call", _raise_daemon_error)
    monkeypatch.setattr(cli_governance.console, "print", lambda obj: printed.append(obj))

    def _fake_create_table(*_args, **_kwargs) -> _FakeTable:
        table = _FakeTable()
        tables.append(table)
        return table

    monkeypatch.setattr(cli_governance, "create_table", _fake_create_table)

    cli_governance.handle_governance_audit_results(
        SimpleNamespace(task_id=None, json=False)
    )

    assert len(tables) == 1
    assert tables[0].rows == [
        (
            "task-11",
            "worker-x",
            "orch-11",
            "agent_cli:review",
            "cockpit",
            "FROZEN",
            "FREEZE",
            "manual freeze",
            "node-11 → worker-x",
            "sess-11",
            "node-11",
        )
    ]
    assert tables[0] in printed


def test_governance_audit_results_filters_by_task_id(monkeypatch: pytest.MonkeyPatch) -> None:
    tables: list[_FakeTable] = []
    printed_info: list[str] = []
    _install_result_bus(
        monkeypatch,
        [
            {
                "task_id": "task-12",
                "worker_id": "worker-a",
                "orchestration_id": "orch-a",
                "orchestration_target": "agent_cli:writer",
                "control_plane": "cockpit",
            },
            {
                "task_id": "task-13",
                "worker_id": "worker-b",
                "orchestration_id": "orch-b",
                "orchestration_target": "agent_cli:review",
                "control_plane": "cockpit",
            },
        ],
    )
    monkeypatch.setattr(cli_governance, "bos_call", _raise_daemon_error)
    monkeypatch.setattr(cli_governance.console, "print", lambda _obj: None)
    monkeypatch.setattr(cli_governance, "print_info", lambda msg: printed_info.append(msg))

    def _fake_create_table(*_args, **_kwargs) -> _FakeTable:
        table = _FakeTable()
        tables.append(table)
        return table

    monkeypatch.setattr(cli_governance, "create_table", _fake_create_table)

    cli_governance.handle_governance_audit_results(
        SimpleNamespace(task_id="task-13", json=False)
    )

    assert len(tables) == 1
    assert tables[0].rows == [
        (
            "task-13",
            "worker-b",
            "orch-b",
            "agent_cli:review",
            "cockpit",
            "ACTIVE",
            "—",
            "—",
            "worker-b",
            "—",
            "—",
        )
    ]
    assert printed_info == [
        "Summary: ACTIVE=1",
        "Next: bos swarm radar --worker-id worker-b",
    ]


def test_governance_audit_results_task_summary_groups_statuses(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    tables: list[_FakeTable] = []
    printed_info: list[str] = []
    _install_result_bus(
        monkeypatch,
        [
            {
                "task_id": "task-17",
                "worker_id": "worker-a",
                "orchestration_id": "orch-a",
                "orchestration_target": "agent_cli:writer",
                "control_plane": "cockpit",
            },
            {
                "task_id": "task-17",
                "worker_id": "worker-b",
                "orchestration_id": "orch-b",
                "orchestration_target": "agent_cli:review",
                "control_plane": "cockpit",
                "governance_status": "DEGRADED",
                "governance_history": [
                    {
                        "action": "DOWNGRADE",
                        "actor_id": "governance-core",
                        "reason": "safe mode",
                    }
                ],
            },
            {
                "task_id": "task-17",
                "worker_id": "worker-c",
                "orchestration_id": "orch-c",
                "orchestration_target": "agent_cli:review",
                "control_plane": "cockpit",
                "governance_status": "FROZEN",
                "governance_history": [
                    {
                        "action": "FREEZE",
                        "actor_id": "governance-core",
                        "reason": "manual freeze",
                    }
                ],
            },
            {
                "task_id": "task-17",
                "worker_id": "worker-d",
                "orchestration_id": "orch-d",
                "orchestration_target": "agent_cli:review",
                "control_plane": "cockpit",
                "governance_status": "RECLAIMED",
                "governance_history": [
                    {
                        "action": "RECLAIM",
                        "actor_id": "governance-core",
                        "reason": "recycle",
                    }
                ],
            },
        ],
    )
    monkeypatch.setattr(cli_governance, "bos_call", _raise_daemon_error)
    monkeypatch.setattr(cli_governance.console, "print", lambda _obj: None)
    monkeypatch.setattr(cli_governance, "print_info", lambda msg: printed_info.append(msg))

    def _fake_create_table(*_args, **_kwargs) -> _FakeTable:
        table = _FakeTable()
        tables.append(table)
        return table

    monkeypatch.setattr(cli_governance, "create_table", _fake_create_table)

    cli_governance.handle_governance_audit_results(
        SimpleNamespace(task_id="task-17", worker_id=None, json=False)
    )

    assert len(tables) == 1
    assert printed_info == [
        "Summary: ACTIVE=1, DEGRADED=1, FROZEN=1, RECLAIMED=1",
        "Next: inspect impacted workers via bos swarm radar --worker-id worker-b / worker-c",
        "Next: bos governance apply-action --task-id task-17 --action restore --actor-id <actor> --reason \"resume after review\"",
    ]


def test_governance_audit_results_filters_by_worker_id(monkeypatch: pytest.MonkeyPatch) -> None:
    tables: list[_FakeTable] = []
    printed_info: list[str] = []
    _install_result_bus(
        monkeypatch,
        [
            {
                "task_id": "task-16",
                "worker_id": "worker-a",
                "orchestration_id": "orch-a",
                "orchestration_target": "agent_cli:writer",
                "control_plane": "cockpit",
            },
            {
                "task_id": "task-16",
                "worker_id": "worker-b",
                "orchestration_id": "orch-b",
                "orchestration_target": "agent_cli:review",
                "control_plane": "cockpit",
                "governance_status": "DEGRADED",
                "governance_history": [
                    {
                        "action": "DOWNGRADE",
                        "actor_id": "governance-core",
                        "reason": "safe mode",
                    }
                ],
            },
        ],
    )
    monkeypatch.setattr(cli_governance, "bos_call", _raise_daemon_error)
    monkeypatch.setattr(cli_governance.console, "print", lambda _obj: None)
    monkeypatch.setattr(cli_governance, "print_info", lambda msg: printed_info.append(msg))

    def _fake_create_table(*_args, **_kwargs) -> _FakeTable:
        table = _FakeTable()
        tables.append(table)
        return table

    monkeypatch.setattr(cli_governance, "create_table", _fake_create_table)

    cli_governance.handle_governance_audit_results(
        SimpleNamespace(task_id=None, worker_id="worker-b", json=False)
    )

    assert len(tables) == 1
    assert tables[0].rows == [
        (
            "task-16",
            "worker-b",
            "orch-b",
            "agent_cli:review",
            "cockpit",
            "DEGRADED",
            "DOWNGRADE",
            "safe mode",
            "worker-b",
            "—",
            "—",
        )
    ]
    assert printed_info == [
        "Next: bos swarm radar --worker-id worker-b",
        "Next: bos governance apply-action --task-id task-16 --worker-id worker-b --action restore --actor-id <actor> --reason \"resume after review\"",
    ]


def test_governance_audit_results_json_output(monkeypatch: pytest.MonkeyPatch) -> None:
    captured: list[str] = []
    _install_result_bus(
        monkeypatch,
        [
            {
                "task_id": "task-14",
                "worker_id": "worker-json",
                "orchestration_id": "orch-json",
                "orchestration_target": "agent_cli:audit",
                "control_plane": "cockpit",
                "governance_status": "DEGRADED",
                "governance_history": [
                    {
                        "action": "DOWNGRADE",
                        "actor_id": "governance-core",
                        "reason": "safe mode",
                    }
                ],
            }
        ],
    )
    monkeypatch.setattr(cli_governance, "bos_call", _raise_daemon_error)
    monkeypatch.setattr(cli_governance.click, "echo", lambda data: captured.append(data))

    cli_governance.handle_governance_audit_results(
        SimpleNamespace(task_id=None, json=True)
    )

    payload = json.loads(captured[0])
    assert payload == [
        {
            "task_id": "task-14",
            "worker_id": "worker-json",
            "orchestration_id": "orch-json",
            "orchestration_target": "agent_cli:audit",
            "control_plane": "cockpit",
            "governance_status": "DEGRADED",
            "last_action": "DOWNGRADE",
            "last_reason": "safe mode",
            "lineage_path": ["worker-json"],
            "lineage_display": "worker-json",
            "controller_session_id": "",
            "controller_node_id": "",
        }
    ]


def test_governance_audit_results_reports_empty_state(monkeypatch: pytest.MonkeyPatch) -> None:
    infos: list[str] = []
    _install_result_bus(monkeypatch, [])
    monkeypatch.setattr(cli_governance, "bos_call", _raise_daemon_error)
    monkeypatch.setattr(cli_governance, "print_info", lambda msg: infos.append(msg))

    cli_governance.handle_governance_audit_results(
        SimpleNamespace(task_id=None, json=False)
    )

    assert infos == ["No orchestration audit results found"]


def test_governance_task_summary_renders_compact_summary(monkeypatch: pytest.MonkeyPatch) -> None:
    tables: list[_FakeTable] = []
    printed_info: list[str] = []
    _install_result_bus(
        monkeypatch,
        [
            {
                "task_id": "task-summary-1",
                "worker_id": "worker-a",
                "orchestration_id": "orch-a",
                "orchestration_target": "agent_cli:writer",
                "control_plane": "cockpit",
            },
            {
                "task_id": "task-summary-1",
                "worker_id": "worker-b",
                "orchestration_id": "orch-b",
                "orchestration_target": "agent_cli:review",
                "control_plane": "cockpit",
                "governance_status": "DEGRADED",
                "governance_history": [
                    {
                        "action": "DOWNGRADE",
                        "actor_id": "governance-core",
                        "reason": "safe mode",
                    }
                ],
            },
            {
                "task_id": "task-summary-1",
                "worker_id": "worker-c",
                "orchestration_id": "orch-c",
                "orchestration_target": "agent_cli:review",
                "control_plane": "cockpit",
                "governance_status": "FROZEN",
                "governance_history": [
                    {
                        "action": "FREEZE",
                        "actor_id": "governance-core",
                        "reason": "manual freeze",
                    }
                ],
            },
        ],
    )
    monkeypatch.setattr(cli_governance, "bos_call", _raise_daemon_error)
    monkeypatch.setattr(cli_governance.console, "print", lambda _obj: None)
    monkeypatch.setattr(cli_governance, "print_info", lambda msg: printed_info.append(msg))

    def _fake_create_table(*_args, **_kwargs) -> _FakeTable:
        table = _FakeTable()
        tables.append(table)
        return table

    monkeypatch.setattr(cli_governance, "create_table", _fake_create_table)

    cli_governance.handle_governance_task_summary(
        SimpleNamespace(task_id="task-summary-1", json=False)
    )

    assert len(tables) == 1
    assert tables[0].rows == [
        (
            "task-summary-1",
            "3",
            "1",
            "1",
            "1",
            "0",
            "worker-b / worker-c",
            "worker-b / worker-c",
        )
    ]
    assert printed_info == [
        "Counts: impacted=2 | live=0 | restorable=2",
        "Risk: low | Priority: —",
        "Severity: neutral | Badge: contained",
        "Stability: contained | Needs Attention: no",
        "Concern: historical_impact_only | Only historical impacted workers remain; no live runtime action needed.",
        "Next: bos governance audit-results --task-id task-summary-1",
        "Next: bos swarm radar --worker-id worker-b / worker-c",
    ]


def test_governance_task_summary_json_output(monkeypatch: pytest.MonkeyPatch) -> None:
    captured: list[str] = []
    _install_result_bus(
        monkeypatch,
        [
            {
                "task_id": "task-summary-2",
                "worker_id": "worker-a",
                "orchestration_id": "orch-a",
                "orchestration_target": "agent_cli:writer",
                "control_plane": "cockpit",
            },
            {
                "task_id": "task-summary-2",
                "worker_id": "worker-b",
                "orchestration_id": "orch-b",
                "orchestration_target": "agent_cli:review",
                "control_plane": "cockpit",
                "governance_status": "RECLAIMED",
                "governance_history": [
                    {
                        "action": "RECLAIM",
                        "actor_id": "governance-core",
                        "reason": "recycle",
                    }
                ],
            },
        ],
    )
    monkeypatch.setattr(cli_governance, "bos_call", _raise_daemon_error)
    monkeypatch.setattr(cli_governance.click, "echo", lambda data: captured.append(data))

    cli_governance.handle_governance_task_summary(
        SimpleNamespace(task_id="task-summary-2", json=True)
    )

    payload = json.loads(captured[0])
    assert payload == {
        "task_id": "task-summary-2",
        "total_workers": 2,
        "status_counts": {
            "ACTIVE": 1,
            "DEGRADED": 0,
            "FROZEN": 0,
            "RECLAIMED": 1,
        },
        "impacted_workers": ["worker-b"],
        "restorable_workers": [],
        "impacted_count": 1,
        "live_impacted_count": 0,
        "restorable_count": 0,
        "active_runtime_workers": [],
        "active_runtime_impacted_workers": [],
        "risk_level": "low",
        "recommended_priority": "",
        "severity": "neutral",
        "badge": "contained",
        "stability": "contained",
        "needs_attention": False,
        "primary_concern": "historical_impact_only",
        "attention_reason": "Only historical impacted workers remain; no live runtime action needed.",
        "recommended_actions": [],
        "recommended_commands": [
            {
                "kind": "audit",
                "title": "Review Audit",
                "intent": "inspect",
                "severity": "info",
                "badge": "audit",
                "args": {"task_id": "task-summary-2"},
                "command": "bos governance audit-results --task-id task-summary-2",
            },
            {
                "kind": "observe",
                "title": "Review Workers",
                "intent": "observe",
                "severity": "neutral",
                "badge": "workers",
                "args": {"worker_ids": ["worker-b"]},
                "command": "bos swarm radar --worker-id worker-b",
            },
        ],
        "hero_action": {
            "kind": "audit",
            "title": "Review Audit",
            "intent": "inspect",
            "severity": "info",
            "badge": "audit",
            "confirmation_required": False,
            "confirmation_prompt": "",
            "safety_level": "low",
            "button_style": "secondary",
            "emphasis": "low",
            "args": {"task_id": "task-summary-2"},
            "command": "bos governance audit-results --task-id task-summary-2",
        },
    }


def test_governance_task_summary_surfaces_active_runtime_impacted_workers(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    tables: list[_FakeTable] = []
    printed_info: list[str] = []
    _install_result_bus(
        monkeypatch,
        [
            {
                "task_id": "task-summary-3",
                "worker_id": "worker-a",
                "orchestration_id": "orch-a",
                "orchestration_target": "agent_cli:writer",
                "control_plane": "cockpit",
            },
            {
                "task_id": "task-summary-3",
                "worker_id": "worker-b",
                "orchestration_id": "orch-b",
                "orchestration_target": "agent_cli:review",
                "control_plane": "cockpit",
                "governance_status": "DEGRADED",
                "governance_history": [
                    {
                        "action": "DOWNGRADE",
                        "actor_id": "governance-core",
                        "reason": "safe mode",
                    }
                ],
            },
            {
                "task_id": "task-summary-3",
                "worker_id": "worker-c",
                "orchestration_id": "orch-c",
                "orchestration_target": "agent_cli:review",
                "control_plane": "cockpit",
                "governance_status": "FROZEN",
                "governance_history": [
                    {
                        "action": "FREEZE",
                        "actor_id": "governance-core",
                        "reason": "manual freeze",
                    }
                ],
            },
        ],
    )
    monkeypatch.setattr(
        cli_governance,
        "bos_call",
        lambda uri: {
            "status": "success",
            "data": [
                {
                    "worker_id": "worker-b",
                    "state": "STARVING",
                    "governance_status": "DEGRADED",
                },
                {
                    "worker_id": "worker-z",
                    "state": "ACTIVE",
                    "governance_status": "ACTIVE",
                },
            ],
        }
        if uri == "bos://execution/swarm/radar"
        else _raise_daemon_error(),
    )
    monkeypatch.setattr(cli_governance.console, "print", lambda _obj: None)
    monkeypatch.setattr(cli_governance, "print_info", lambda msg: printed_info.append(msg))

    def _fake_create_table(*_args, **_kwargs) -> _FakeTable:
        table = _FakeTable()
        tables.append(table)
        return table

    monkeypatch.setattr(cli_governance, "create_table", _fake_create_table)

    cli_governance.handle_governance_task_summary(
        SimpleNamespace(task_id="task-summary-3", json=False)
    )

    assert len(tables) == 1
    assert printed_info == [
        "Counts: impacted=2 | live=1 | restorable=2",
        "Risk: medium | Priority: downgrade",
        "Severity: warning | Badge: degraded",
        "Stability: degraded | Needs Attention: yes",
        "Concern: live_degraded_workers | Live degraded workers are still running in safe mode.",
        "Next: bos governance audit-results --task-id task-summary-3",
        "Runtime active impacted workers: worker-b",
        "Next: bos swarm radar --worker-id worker-b / worker-c",
        'Next: bos governance apply-action --task-id task-summary-3 --action downgrade --actor-id <actor> --reason "enter safe mode"',
        'Next: bos governance apply-action --task-id task-summary-3 --action restore --actor-id <actor> --reason "resume after review"',
    ]


def test_governance_task_summary_json_includes_runtime_activity(monkeypatch: pytest.MonkeyPatch) -> None:
    captured: list[str] = []
    _install_result_bus(
        monkeypatch,
        [
            {
                "task_id": "task-summary-4",
                "worker_id": "worker-a",
                "orchestration_id": "orch-a",
                "orchestration_target": "agent_cli:writer",
                "control_plane": "cockpit",
                "governance_status": "DEGRADED",
                "governance_history": [
                    {
                        "action": "DOWNGRADE",
                        "actor_id": "governance-core",
                        "reason": "safe mode",
                    }
                ],
            },
            {
                "task_id": "task-summary-4",
                "worker_id": "worker-b",
                "orchestration_id": "orch-b",
                "orchestration_target": "agent_cli:review",
                "control_plane": "cockpit",
                "governance_status": "FROZEN",
                "governance_history": [
                    {
                        "action": "FREEZE",
                        "actor_id": "governance-core",
                        "reason": "manual freeze",
                    }
                ],
            },
        ],
    )
    monkeypatch.setattr(
        cli_governance,
        "bos_call",
        lambda uri: {
            "status": "success",
            "data": [
                {"worker_id": "worker-b", "state": "ACTIVE", "governance_status": "FROZEN"},
            ],
        }
        if uri == "bos://execution/swarm/radar"
        else _raise_daemon_error(),
    )
    monkeypatch.setattr(cli_governance.click, "echo", lambda data: captured.append(data))

    cli_governance.handle_governance_task_summary(
        SimpleNamespace(task_id="task-summary-4", json=True)
    )

    payload = json.loads(captured[0])
    assert payload["impacted_count"] == 2
    assert payload["live_impacted_count"] == 1
    assert payload["restorable_count"] == 2
    assert payload["active_runtime_workers"] == ["worker-b"]
    assert payload["active_runtime_impacted_workers"] == ["worker-b"]
    assert payload["risk_level"] == "high"
    assert payload["recommended_priority"] == "freeze"
    assert payload["severity"] == "danger"
    assert payload["badge"] == "frozen"
    assert payload["stability"] == "critical"
    assert payload["needs_attention"] is True
    assert payload["primary_concern"] == "live_frozen_workers"
    assert payload["attention_reason"] == "Live frozen workers still require containment."
    assert payload["recommended_actions"] == [
        {
            "action": "freeze",
            "scope": "task",
            "task_id": "task-summary-4",
            "reason": "contain runtime risk",
            "severity": "danger",
            "badge": "containment",
        },
        {
            "action": "restore",
            "scope": "task",
            "task_id": "task-summary-4",
            "reason": "resume after review",
            "severity": "success",
            "badge": "restore",
        },
    ]


def test_governance_task_summary_json_recommends_degraded_runtime_actions(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    captured: list[str] = []
    _install_result_bus(
        monkeypatch,
        [
            {
                "task_id": "task-summary-8",
                "worker_id": "worker-d",
                "orchestration_id": "orch-d",
                "orchestration_target": "agent_cli:review",
                "control_plane": "cockpit",
                "governance_status": "DEGRADED",
                "governance_history": [
                    {
                        "action": "DOWNGRADE",
                        "actor_id": "governance-core",
                        "reason": "safe mode",
                    }
                ],
            },
        ],
    )
    monkeypatch.setattr(
        cli_governance,
        "bos_call",
        lambda uri: {
            "status": "success",
            "data": [
                {"worker_id": "worker-d", "state": "STARVING", "governance_status": "DEGRADED"},
            ],
        }
        if uri == "bos://execution/swarm/radar"
        else _raise_daemon_error(),
    )
    monkeypatch.setattr(cli_governance.click, "echo", lambda data: captured.append(data))

    cli_governance.handle_governance_task_summary(
        SimpleNamespace(task_id="task-summary-8", json=True)
    )

    payload = json.loads(captured[0])
    assert payload["risk_level"] == "medium"
    assert payload["recommended_priority"] == "downgrade"
    assert payload["severity"] == "warning"
    assert payload["badge"] == "degraded"
    assert payload["impacted_count"] == 1
    assert payload["live_impacted_count"] == 1
    assert payload["restorable_count"] == 1
    assert payload["stability"] == "degraded"
    assert payload["needs_attention"] is True
    assert payload["primary_concern"] == "live_degraded_workers"
    assert payload["attention_reason"] == "Live degraded workers are still running in safe mode."
    assert payload["recommended_actions"] == [
        {
            "action": "downgrade",
            "scope": "task",
            "task_id": "task-summary-8",
            "reason": "enter safe mode",
            "severity": "warning",
            "badge": "safe-mode",
        },
        {
            "action": "restore",
            "scope": "task",
            "task_id": "task-summary-8",
            "reason": "resume after review",
            "severity": "success",
            "badge": "restore",
        },
    ]
    assert payload["recommended_commands"] == [
        {
            "kind": "audit",
            "title": "Review Audit",
            "intent": "inspect",
            "severity": "info",
            "badge": "audit",
            "args": {"task_id": "task-summary-8"},
            "command": "bos governance audit-results --task-id task-summary-8",
        },
        {
            "kind": "observe",
            "title": "Review Workers",
            "intent": "observe",
            "severity": "neutral",
            "badge": "workers",
            "args": {"worker_ids": ["worker-d"]},
            "command": "bos swarm radar --worker-id worker-d",
        },
        {
            "kind": "observe_live",
            "title": "Inspect Live Workers",
            "intent": "observe-live",
            "severity": "warning",
            "badge": "live",
            "args": {"worker_ids": ["worker-d"]},
            "command": "bos swarm radar --worker-id worker-d",
        },
        {
            "kind": "governance_action",
            "title": "Enter Safe Mode",
            "intent": "mitigate",
            "severity": "warning",
            "badge": "safe-mode",
            "args": {
                "task_id": "task-summary-8",
                "action": "downgrade",
                "reason": "enter safe mode",
            },
            "command": 'bos governance apply-action --task-id task-summary-8 --action downgrade --actor-id <actor> --reason "enter safe mode"',
        },
        {
            "kind": "governance_action",
            "title": "Restore Workers",
            "intent": "recover",
            "severity": "success",
            "badge": "restore",
            "args": {
                "task_id": "task-summary-8",
                "action": "restore",
                "reason": "resume after review",
            },
            "command": 'bos governance apply-action --task-id task-summary-8 --action restore --actor-id <actor> --reason "resume after review"',
        },
    ]
    assert payload["hero_action"] == {
        "kind": "governance_action",
        "title": "Enter Safe Mode",
        "intent": "mitigate",
        "severity": "warning",
        "badge": "safe-mode",
        "confirmation_required": True,
        "confirmation_prompt": "Enter safe mode for impacted workers in task task-summary-8?",
        "safety_level": "medium",
        "button_style": "warning",
        "emphasis": "high",
        "args": {
            "task_id": "task-summary-8",
            "action": "downgrade",
            "reason": "enter safe mode",
        },
        "command": 'bos governance apply-action --task-id task-summary-8 --action downgrade --actor-id <actor> --reason "enter safe mode"',
    }


def test_governance_task_summary_json_without_live_runtime_risk_defaults_low_priority(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    captured: list[str] = []
    _install_result_bus(
        monkeypatch,
        [
            {
                "task_id": "task-summary-9",
                "worker_id": "worker-a",
                "orchestration_id": "orch-a",
                "orchestration_target": "agent_cli:writer",
                "control_plane": "cockpit",
            },
            {
                "task_id": "task-summary-9",
                "worker_id": "worker-b",
                "orchestration_id": "orch-b",
                "orchestration_target": "agent_cli:review",
                "control_plane": "cockpit",
                "governance_status": "RECLAIMED",
                "governance_history": [
                    {
                        "action": "RECLAIM",
                        "actor_id": "governance-core",
                        "reason": "retired",
                    }
                ],
            },
        ],
    )
    monkeypatch.setattr(cli_governance, "bos_call", _raise_daemon_error)
    monkeypatch.setattr(cli_governance.click, "echo", lambda data: captured.append(data))

    cli_governance.handle_governance_task_summary(
        SimpleNamespace(task_id="task-summary-9", json=True)
    )

    payload = json.loads(captured[0])
    assert payload["risk_level"] == "low"
    assert payload["recommended_priority"] == ""
    assert payload["severity"] == "neutral"
    assert payload["badge"] == "contained"
    assert payload["impacted_count"] == 1
    assert payload["live_impacted_count"] == 0
    assert payload["restorable_count"] == 0
    assert payload["stability"] == "contained"
    assert payload["needs_attention"] is False
    assert payload["primary_concern"] == "historical_impact_only"
    assert payload["attention_reason"] == "Only historical impacted workers remain; no live runtime action needed."
    assert payload["recommended_actions"] == []
    assert payload["hero_action"] == {
        "kind": "audit",
        "title": "Review Audit",
        "intent": "inspect",
        "severity": "info",
        "badge": "audit",
        "confirmation_required": False,
        "confirmation_prompt": "",
        "safety_level": "low",
        "button_style": "secondary",
        "emphasis": "low",
        "args": {"task_id": "task-summary-9"},
        "command": "bos governance audit-results --task-id task-summary-9",
    }


def test_governance_task_summary_runtime_reclaimed_workers_do_not_suggest_restore(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    tables: list[_FakeTable] = []
    printed_info: list[str] = []
    _install_result_bus(
        monkeypatch,
        [
            {
                "task_id": "task-summary-5",
                "worker_id": "worker-r",
                "orchestration_id": "orch-r",
                "orchestration_target": "agent_cli:review",
                "control_plane": "cockpit",
                "governance_status": "RECLAIMED",
                "governance_history": [
                    {
                        "action": "RECLAIM",
                        "actor_id": "governance-core",
                        "reason": "retired",
                    }
                ],
            },
        ],
    )
    monkeypatch.setattr(
        cli_governance,
        "bos_call",
        lambda uri: {
            "status": "success",
            "data": [
                {
                    "worker_id": "worker-r",
                    "state": "TERMINATED",
                    "governance_status": "RECLAIMED",
                }
            ],
        }
        if uri == "bos://execution/swarm/radar"
        else _raise_daemon_error(),
    )
    monkeypatch.setattr(cli_governance.console, "print", lambda _obj: None)
    monkeypatch.setattr(cli_governance, "print_info", lambda msg: printed_info.append(msg))

    def _fake_create_table(*_args, **_kwargs) -> _FakeTable:
        table = _FakeTable()
        tables.append(table)
        return table

    monkeypatch.setattr(cli_governance, "create_table", _fake_create_table)

    cli_governance.handle_governance_task_summary(
        SimpleNamespace(task_id="task-summary-5", json=False)
    )

    assert len(tables) == 1
    assert printed_info == [
        "Counts: impacted=1 | live=0 | restorable=0",
        "Risk: low | Priority: —",
        "Severity: neutral | Badge: contained",
        "Stability: contained | Needs Attention: no",
        "Concern: historical_impact_only | Only historical impacted workers remain; no live runtime action needed.",
        "Next: bos governance audit-results --task-id task-summary-5",
        "Next: bos swarm radar --worker-id worker-r",
    ]


def test_governance_task_summary_frozen_runtime_risk_orders_restore_last(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    tables: list[_FakeTable] = []
    printed_info: list[str] = []
    _install_result_bus(
        monkeypatch,
        [
            {
                "task_id": "task-summary-6",
                "worker_id": "worker-f",
                "orchestration_id": "orch-f",
                "orchestration_target": "agent_cli:review",
                "control_plane": "cockpit",
                "governance_status": "FROZEN",
                "governance_history": [
                    {
                        "action": "FREEZE",
                        "actor_id": "governance-core",
                        "reason": "manual freeze",
                    }
                ],
            },
        ],
    )
    monkeypatch.setattr(
        cli_governance,
        "bos_call",
        lambda uri: {
            "status": "success",
            "data": [
                {
                    "worker_id": "worker-f",
                    "state": "STARVING",
                    "governance_status": "FROZEN",
                }
            ],
        }
        if uri == "bos://execution/swarm/radar"
        else _raise_daemon_error(),
    )
    monkeypatch.setattr(cli_governance.console, "print", lambda _obj: None)
    monkeypatch.setattr(cli_governance, "print_info", lambda msg: printed_info.append(msg))

    def _fake_create_table(*_args, **_kwargs) -> _FakeTable:
        table = _FakeTable()
        tables.append(table)
        return table

    monkeypatch.setattr(cli_governance, "create_table", _fake_create_table)

    cli_governance.handle_governance_task_summary(
        SimpleNamespace(task_id="task-summary-6", json=False)
    )

    assert len(tables) == 1
    assert printed_info == [
        "Counts: impacted=1 | live=1 | restorable=1",
        "Risk: high | Priority: freeze",
        "Severity: danger | Badge: frozen",
        "Stability: critical | Needs Attention: yes",
        "Concern: live_frozen_workers | Live frozen workers still require containment.",
        "Next: bos governance audit-results --task-id task-summary-6",
        "Runtime active impacted workers: worker-f",
        "Next: bos swarm radar --worker-id worker-f",
        'Next: bos governance apply-action --task-id task-summary-6 --action freeze --actor-id <actor> --reason "contain runtime risk"',
        'Next: bos governance apply-action --task-id task-summary-6 --action restore --actor-id <actor> --reason "resume after review"',
    ]


def test_governance_task_summary_degraded_runtime_risk_skips_freeze_recommendation(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    tables: list[_FakeTable] = []
    printed_info: list[str] = []
    _install_result_bus(
        monkeypatch,
        [
            {
                "task_id": "task-summary-7",
                "worker_id": "worker-d",
                "orchestration_id": "orch-d",
                "orchestration_target": "agent_cli:review",
                "control_plane": "cockpit",
                "governance_status": "DEGRADED",
                "governance_history": [
                    {
                        "action": "DOWNGRADE",
                        "actor_id": "governance-core",
                        "reason": "safe mode",
                    }
                ],
            },
        ],
    )
    monkeypatch.setattr(
        cli_governance,
        "bos_call",
        lambda uri: {
            "status": "success",
            "data": [
                {
                    "worker_id": "worker-d",
                    "state": "STARVING",
                    "governance_status": "DEGRADED",
                }
            ],
        }
        if uri == "bos://execution/swarm/radar"
        else _raise_daemon_error(),
    )
    monkeypatch.setattr(cli_governance.console, "print", lambda _obj: None)
    monkeypatch.setattr(cli_governance, "print_info", lambda msg: printed_info.append(msg))

    def _fake_create_table(*_args, **_kwargs) -> _FakeTable:
        table = _FakeTable()
        tables.append(table)
        return table

    monkeypatch.setattr(cli_governance, "create_table", _fake_create_table)

    cli_governance.handle_governance_task_summary(
        SimpleNamespace(task_id="task-summary-7", json=False)
    )

    assert len(tables) == 1
    assert printed_info == [
        "Counts: impacted=1 | live=1 | restorable=1",
        "Risk: medium | Priority: downgrade",
        "Severity: warning | Badge: degraded",
        "Stability: degraded | Needs Attention: yes",
        "Concern: live_degraded_workers | Live degraded workers are still running in safe mode.",
        "Next: bos governance audit-results --task-id task-summary-7",
        "Runtime active impacted workers: worker-d",
        "Next: bos swarm radar --worker-id worker-d",
        'Next: bos governance apply-action --task-id task-summary-7 --action downgrade --actor-id <actor> --reason "enter safe mode"',
        'Next: bos governance apply-action --task-id task-summary-7 --action restore --actor-id <actor> --reason "resume after review"',
    ]


def test_load_execution_results_merges_daemon_and_local_preferring_richer_records(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _install_result_bus(
        monkeypatch,
        [
            {
                "task_id": "task-15",
                "worker_id": "worker-merge",
                "orchestration_id": "orch-merge",
                "orchestration_target": "agent_cli:review",
                "control_plane": "cockpit",
                "controller_session_id": "sess-merge",
                "controller_node_id": "node-merge",
                "governance_status": "FROZEN",
                "governance_history": [
                    {
                        "action": "FREEZE",
                        "actor_id": "governance-core",
                        "reason": "merge winner",
                    }
                ],
            }
        ],
    )
    monkeypatch.setattr(
        cli_governance,
        "bos_call",
        lambda uri: {
            "status": "success",
            "data": [
                {
                    "task_id": "task-15",
                    "worker_id": "worker-merge",
                }
            ],
        },
    )

    records = cli_governance._load_execution_results()

    assert records == [
        {
            "task_id": "task-15",
            "worker_id": "worker-merge",
            "orchestration_id": "orch-merge",
            "orchestration_target": "agent_cli:review",
            "control_plane": "cockpit",
            "controller_session_id": "sess-merge",
            "controller_node_id": "node-merge",
            "governance_status": "FROZEN",
            "governance_history": [
                {
                    "action": "FREEZE",
                    "actor_id": "governance-core",
                    "reason": "merge winner",
                }
            ],
        }
    ]


def test_governance_parser_registers_audit_results_command() -> None:
    import argparse

    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command")
    cli_governance.register_governance_parser(subparsers)

    governance_parser = subparsers.choices["governance"]
    governance_subparsers = next(
        action for action in governance_parser._actions if getattr(action, "dest", None) == "governance_cmd"
    )

    assert "audit-results" in governance_subparsers.choices


def test_governance_parser_registers_audit_results_worker_filter() -> None:
    import argparse

    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command")
    cli_governance.register_governance_parser(subparsers)

    args = parser.parse_args(
        ["governance", "audit-results", "--worker-id", "worker-b"]
    )

    assert args.command == "governance"
    assert args.governance_cmd == "audit-results"
    assert args.worker_id == "worker-b"


def test_governance_parser_registers_task_summary_command() -> None:
    import argparse

    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command")
    cli_governance.register_governance_parser(subparsers)

    args = parser.parse_args(
        ["governance", "task-summary", "--task-id", "task-summary-1"]
    )

    assert args.command == "governance"
    assert args.governance_cmd == "task-summary"
    assert args.task_id == "task-summary-1"


def test_governance_parser_registers_cockpit_command() -> None:
    import argparse

    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command")
    cli_governance.register_governance_parser(subparsers)

    args = parser.parse_args(
        ["governance", "cockpit", "--task-id", "task-summary-8"]
    )

    assert args.command == "governance"
    assert args.governance_cmd == "cockpit"
    assert args.task_id == "task-summary-8"


def test_governance_parser_registers_cockpit_hero_only_flag() -> None:
    import argparse

    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command")
    cli_governance.register_governance_parser(subparsers)

    args = parser.parse_args(
        ["governance", "cockpit", "--task-id", "task-summary-8", "--hero-only"]
    )

    assert args.command == "governance"
    assert args.governance_cmd == "cockpit"
    assert args.task_id == "task-summary-8"
    assert args.hero_only is True


def test_governance_parser_registers_cockpit_compact_flag() -> None:
    import argparse

    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command")
    cli_governance.register_governance_parser(subparsers)

    args = parser.parse_args(
        ["governance", "cockpit", "--task-id", "task-summary-8", "--compact"]
    )

    assert args.command == "governance"
    assert args.governance_cmd == "cockpit"
    assert args.task_id == "task-summary-8"
    assert args.compact is True


def test_governance_parser_registers_cockpit_copy_command_flag() -> None:
    import argparse

    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command")
    cli_governance.register_governance_parser(subparsers)

    args = parser.parse_args(
        ["governance", "cockpit", "--task-id", "task-summary-8", "--copy-command"]
    )

    assert args.command == "governance"
    assert args.governance_cmd == "cockpit"
    assert args.task_id == "task-summary-8"
    assert args.copy_command is True


def test_governance_parser_registers_cockpit_card_flag() -> None:
    import argparse

    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command")
    cli_governance.register_governance_parser(subparsers)

    args = parser.parse_args(
        ["governance", "cockpit", "--task-id", "task-summary-8", "--card"]
    )

    assert args.command == "governance"
    assert args.governance_cmd == "cockpit"
    assert args.task_id == "task-summary-8"
    assert args.card is True


def test_governance_parser_registers_cockpit_snapshot_flag() -> None:
    parser = argparse.ArgumentParser()
    cli_governance.register_governance_parser(parser.add_subparsers(dest="cmd"))

    args = parser.parse_args(
        ["governance", "cockpit", "--task-id", "task-summary-8", "--snapshot"]
    )

    assert args.governance_cmd == "cockpit"
    assert args.task_id == "task-summary-8"
    assert args.snapshot is True


def test_governance_parser_registers_cockpit_html_flag() -> None:
    parser = argparse.ArgumentParser()
    cli_governance.register_governance_parser(parser.add_subparsers(dest="cmd"))

    args = parser.parse_args(
        ["governance", "cockpit", "--task-id", "task-summary-8", "--snapshot", "--html"]
    )

    assert args.governance_cmd == "cockpit"
    assert args.task_id == "task-summary-8"
    assert args.snapshot is True
    assert args.html is True


def test_governance_parser_registers_cockpit_output_flag() -> None:
    parser = argparse.ArgumentParser()
    cli_governance.register_governance_parser(parser.add_subparsers(dest="cmd"))

    args = parser.parse_args(
        [
            "governance",
            "cockpit",
            "--task-id",
            "task-summary-8",
            "--snapshot",
            "--html",
            "--output",
            "/tmp/task-summary-8.html",
        ]
    )

    assert args.governance_cmd == "cockpit"
    assert args.task_id == "task-summary-8"
    assert args.snapshot is True
    assert args.html is True
    assert args.output == "/tmp/task-summary-8.html"


def test_governance_parser_registers_cockpit_bundle_dir_flag() -> None:
    parser = argparse.ArgumentParser()
    cli_governance.register_governance_parser(parser.add_subparsers(dest="cmd"))

    args = parser.parse_args(
        [
            "governance",
            "cockpit",
            "--task-id",
            "task-summary-8",
            "--snapshot",
            "--html",
            "--bundle-dir",
            "/tmp/cockpit-bundle",
        ]
    )

    assert args.governance_cmd == "cockpit"
    assert args.task_id == "task-summary-8"
    assert args.snapshot is True
    assert args.html is True
    assert args.bundle_dir == "/tmp/cockpit-bundle"


def test_governance_parser_registers_cockpit_bundle_tasks_flag() -> None:
    parser = argparse.ArgumentParser()
    cli_governance.register_governance_parser(parser.add_subparsers(dest="cmd"))

    args = parser.parse_args(
        [
            "governance",
            "cockpit",
            "--task-id",
            "task-summary-8",
            "--snapshot",
            "--html",
            "--bundle-dir",
            "/tmp/cockpit-bundle",
            "--bundle-tasks",
            "task-summary-9,task-summary-10",
        ]
    )

    assert args.governance_cmd == "cockpit"
    assert args.task_id == "task-summary-8"
    assert args.bundle_dir == "/tmp/cockpit-bundle"
    assert args.bundle_tasks == "task-summary-9,task-summary-10"


def test_governance_cockpit_surfaces_hero_action(monkeypatch: pytest.MonkeyPatch) -> None:
    tables: list[_FakeTable] = []
    printed_info: list[str] = []
    _install_result_bus(
        monkeypatch,
        [
            {
                "task_id": "task-cockpit-1",
                "worker_id": "worker-z",
                "orchestration_id": "orch-z",
                "orchestration_target": "agent_cli:review",
                "control_plane": "cockpit",
                "governance_status": "DEGRADED",
                "governance_history": [
                    {
                        "action": "DOWNGRADE",
                        "actor_id": "governance-core",
                        "reason": "safe mode",
                    }
                ],
            },
        ],
    )
    monkeypatch.setattr(
        cli_governance,
        "bos_call",
        lambda uri: {
            "status": "success",
            "data": [
                {"worker_id": "worker-z", "state": "STARVING", "governance_status": "DEGRADED"},
            ],
        }
        if uri == "bos://execution/swarm/radar"
        else _raise_daemon_error(),
    )
    monkeypatch.setattr(cli_governance.console, "print", lambda _obj: None)
    monkeypatch.setattr(cli_governance, "print_info", lambda msg: printed_info.append(msg))

    def _fake_create_table(*_args, **_kwargs) -> _FakeTable:
        table = _FakeTable()
        tables.append(table)
        return table

    monkeypatch.setattr(cli_governance, "create_table", _fake_create_table)

    cli_governance.handle_governance_cockpit(
        SimpleNamespace(task_id="task-cockpit-1", json=False)
    )

    assert len(tables) == 1
    assert printed_info == [
        "Hero: Enter Safe Mode | style=warning | emphasis=high",
        "Hero Risk: safety=medium | confirmation=yes",
        "Hero Prompt: Enter safe mode for impacted workers in task task-cockpit-1?",
        'Hero Command: bos governance apply-action --task-id task-cockpit-1 --action downgrade --actor-id <actor> --reason "enter safe mode"',
    ]


def test_governance_cockpit_card_renders_focus_card(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    tables: list[_FakeTable] = []
    printed_info: list[str] = []
    _install_result_bus(
        monkeypatch,
        [
            {
                "task_id": "task-cockpit-card",
                "worker_id": "worker-z",
                "orchestration_id": "orch-z",
                "orchestration_target": "agent_cli:review",
                "control_plane": "cockpit",
                "governance_status": "DEGRADED",
                "governance_history": [
                    {
                        "action": "DOWNGRADE",
                        "actor_id": "governance-core",
                        "reason": "safe mode",
                    }
                ],
            },
        ],
    )
    monkeypatch.setattr(
        cli_governance,
        "bos_call",
        lambda uri: {
            "status": "success",
            "data": [
                {"worker_id": "worker-z", "state": "STARVING", "governance_status": "DEGRADED"},
            ],
        }
        if uri == "bos://execution/swarm/radar"
        else _raise_daemon_error(),
    )
    monkeypatch.setattr(cli_governance.console, "print", lambda _obj: None)
    monkeypatch.setattr(cli_governance, "print_info", lambda msg: printed_info.append(msg))

    def _fake_create_table(*_args, **_kwargs) -> _FakeTable:
        table = _FakeTable()
        tables.append(table)
        return table

    monkeypatch.setattr(cli_governance, "create_table", _fake_create_table)

    cli_governance.handle_governance_cockpit(
        SimpleNamespace(task_id="task-cockpit-card", json=False, card=True)
    )

    assert len(tables) == 1
    assert tables[0].rows == [
        ("Task ID", "task-cockpit-card"),
        ("Risk", "medium"),
        ("Runtime State", "DEGRADED (1 live)"),
        ("Priority", "downgrade"),
        ("Severity", "warning"),
        ("Hero", "Enter Safe Mode"),
        ("Hero Status", "warning | safety=medium | confirm=yes"),
        ("Next Step", "Enter Safe Mode"),
        ("Concern", "live_degraded_workers"),
    ]
    assert printed_info == [
        "Hero: Enter Safe Mode | style=warning | emphasis=high",
        "Hero Risk: safety=medium | confirmation=yes",
        "Hero Prompt: Enter safe mode for impacted workers in task task-cockpit-card?",
        'Hero Command: bos governance apply-action --task-id task-cockpit-card --action downgrade --actor-id <actor> --reason "enter safe mode"',
    ]


def test_governance_cockpit_card_with_copy_command_embeds_next_command_row(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    tables: list[_FakeTable] = []
    printed_info: list[str] = []
    _install_result_bus(
        monkeypatch,
        [
            {
                "task_id": "task-cockpit-card-copy",
                "worker_id": "worker-z",
                "orchestration_id": "orch-z",
                "orchestration_target": "agent_cli:review",
                "control_plane": "cockpit",
                "governance_status": "DEGRADED",
                "governance_history": [
                    {
                        "action": "DOWNGRADE",
                        "actor_id": "governance-core",
                        "reason": "safe mode",
                    }
                ],
            },
        ],
    )
    monkeypatch.setattr(
        cli_governance,
        "bos_call",
        lambda uri: {
            "status": "success",
            "data": [
                {"worker_id": "worker-z", "state": "STARVING", "governance_status": "DEGRADED"},
            ],
        }
        if uri == "bos://execution/swarm/radar"
        else _raise_daemon_error(),
    )
    monkeypatch.setattr(cli_governance.console, "print", lambda _obj: None)
    monkeypatch.setattr(cli_governance, "print_info", lambda msg: printed_info.append(msg))

    def _fake_create_table(*_args, **_kwargs) -> _FakeTable:
        table = _FakeTable()
        tables.append(table)
        return table

    monkeypatch.setattr(cli_governance, "create_table", _fake_create_table)

    cli_governance.handle_governance_cockpit(
        SimpleNamespace(
            task_id="task-cockpit-card-copy",
            json=False,
            card=True,
            copy_command=True,
        )
    )

    assert len(tables) == 1
    assert tables[0].rows == [
        ("Task ID", "task-cockpit-card-copy"),
        ("Risk", "medium"),
        ("Runtime State", "DEGRADED (1 live)"),
        ("Priority", "downgrade"),
        ("Severity", "warning"),
        ("Hero", "Enter Safe Mode"),
        ("Hero Status", "warning | safety=medium | confirm=yes"),
        ("Next Step", "Enter Safe Mode"),
        ("Concern", "live_degraded_workers"),
        (
            "Next Command",
            'bos governance apply-action --task-id task-cockpit-card-copy --action downgrade --actor-id <actor> --reason "enter safe mode"',
        ),
    ]
    assert printed_info == [
        "Hero: Enter Safe Mode | style=warning | emphasis=high",
        "Hero Risk: safety=medium | confirmation=yes",
        "Hero Prompt: Enter safe mode for impacted workers in task task-cockpit-card-copy?",
        'Hero Command: bos governance apply-action --task-id task-cockpit-card-copy --action downgrade --actor-id <actor> --reason "enter safe mode"',
    ]


def test_governance_cockpit_hero_only_skips_summary_table(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    tables: list[_FakeTable] = []
    printed_info: list[str] = []
    _install_result_bus(
        monkeypatch,
        [
            {
                "task_id": "task-cockpit-hero",
                "worker_id": "worker-z",
                "orchestration_id": "orch-z",
                "orchestration_target": "agent_cli:review",
                "control_plane": "cockpit",
                "governance_status": "DEGRADED",
                "governance_history": [
                    {
                        "action": "DOWNGRADE",
                        "actor_id": "governance-core",
                        "reason": "safe mode",
                    }
                ],
            },
        ],
    )
    monkeypatch.setattr(
        cli_governance,
        "bos_call",
        lambda uri: {
            "status": "success",
            "data": [
                {"worker_id": "worker-z", "state": "STARVING", "governance_status": "DEGRADED"},
            ],
        }
        if uri == "bos://execution/swarm/radar"
        else _raise_daemon_error(),
    )
    monkeypatch.setattr(cli_governance.console, "print", lambda _obj: None)
    monkeypatch.setattr(cli_governance, "print_info", lambda msg: printed_info.append(msg))

    def _fake_create_table(*_args, **_kwargs) -> _FakeTable:
        table = _FakeTable()
        tables.append(table)
        return table

    monkeypatch.setattr(cli_governance, "create_table", _fake_create_table)

    cli_governance.handle_governance_cockpit(
        SimpleNamespace(task_id="task-cockpit-hero", json=False, hero_only=True)
    )

    assert tables == []
    assert printed_info == [
        "Hero: Enter Safe Mode | style=warning | emphasis=high",
        "Hero Risk: safety=medium | confirmation=yes",
        "Hero Prompt: Enter safe mode for impacted workers in task task-cockpit-hero?",
        'Hero Command: bos governance apply-action --task-id task-cockpit-hero --action downgrade --actor-id <actor> --reason "enter safe mode"',
    ]


def test_governance_cockpit_compact_matches_hero_only(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    tables: list[_FakeTable] = []
    printed_info: list[str] = []
    _install_result_bus(
        monkeypatch,
        [
            {
                "task_id": "task-cockpit-compact",
                "worker_id": "worker-z",
                "orchestration_id": "orch-z",
                "orchestration_target": "agent_cli:review",
                "control_plane": "cockpit",
                "governance_status": "DEGRADED",
                "governance_history": [
                    {
                        "action": "DOWNGRADE",
                        "actor_id": "governance-core",
                        "reason": "safe mode",
                    }
                ],
            },
        ],
    )
    monkeypatch.setattr(
        cli_governance,
        "bos_call",
        lambda uri: {
            "status": "success",
            "data": [
                {"worker_id": "worker-z", "state": "STARVING", "governance_status": "DEGRADED"},
            ],
        }
        if uri == "bos://execution/swarm/radar"
        else _raise_daemon_error(),
    )
    monkeypatch.setattr(cli_governance.console, "print", lambda _obj: None)
    monkeypatch.setattr(cli_governance, "print_info", lambda msg: printed_info.append(msg))

    def _fake_create_table(*_args, **_kwargs) -> _FakeTable:
        table = _FakeTable()
        tables.append(table)
        return table

    monkeypatch.setattr(cli_governance, "create_table", _fake_create_table)

    cli_governance.handle_governance_cockpit(
        SimpleNamespace(task_id="task-cockpit-compact", json=False, compact=True)
    )

    assert tables == []
    assert printed_info == [
        "Hero: Enter Safe Mode | style=warning | emphasis=high",
        "Hero Risk: safety=medium | confirmation=yes",
        "Hero Prompt: Enter safe mode for impacted workers in task task-cockpit-compact?",
        'Hero Command: bos governance apply-action --task-id task-cockpit-compact --action downgrade --actor-id <actor> --reason "enter safe mode"',
    ]


def test_governance_cockpit_copy_command_prints_copy_friendly_line(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    printed_info: list[str] = []
    _install_result_bus(
        monkeypatch,
        [
            {
                "task_id": "task-cockpit-copy",
                "worker_id": "worker-z",
                "orchestration_id": "orch-z",
                "orchestration_target": "agent_cli:review",
                "control_plane": "cockpit",
                "governance_status": "DEGRADED",
                "governance_history": [
                    {
                        "action": "DOWNGRADE",
                        "actor_id": "governance-core",
                        "reason": "safe mode",
                    }
                ],
            },
        ],
    )
    monkeypatch.setattr(
        cli_governance,
        "bos_call",
        lambda uri: {
            "status": "success",
            "data": [
                {"worker_id": "worker-z", "state": "STARVING", "governance_status": "DEGRADED"},
            ],
        }
        if uri == "bos://execution/swarm/radar"
        else _raise_daemon_error(),
    )
    monkeypatch.setattr(cli_governance.console, "print", lambda _obj: None)
    monkeypatch.setattr(cli_governance, "print_info", lambda msg: printed_info.append(msg))

    cli_governance.handle_governance_cockpit(
        SimpleNamespace(task_id="task-cockpit-copy", json=False, compact=True, copy_command=True)
    )

    assert printed_info == [
        "Hero: Enter Safe Mode | style=warning | emphasis=high",
        "Hero Risk: safety=medium | confirmation=yes",
        "Hero Prompt: Enter safe mode for impacted workers in task task-cockpit-copy?",
        'Hero Command: bos governance apply-action --task-id task-cockpit-copy --action downgrade --actor-id <actor> --reason "enter safe mode"',
        'Next Command: bos governance apply-action --task-id task-cockpit-copy --action downgrade --actor-id <actor> --reason "enter safe mode"',
    ]


def test_governance_cockpit_copy_command_falls_back_to_next_command(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    printed_info: list[str] = []
    monkeypatch.setattr(cli_governance.console, "print", lambda _obj: None)
    monkeypatch.setattr(cli_governance, "print_info", lambda msg: printed_info.append(msg))
    monkeypatch.setattr(
        cli_governance,
        "_build_governance_task_summary",
        lambda task_id: {
            "task_id": task_id,
            "hero_action": {
                "title": "Review Audit",
                "button_style": "secondary",
                "emphasis": "low",
                "safety_level": "low",
                "confirmation_required": False,
                "confirmation_prompt": "",
                "command": "",
            },
            "recommended_commands": [
                {
                    "kind": "audit",
                    "command": "bos governance audit-results --task-id task-cockpit-copy-fallback",
                }
            ],
        },
    )

    cli_governance.handle_governance_cockpit(
        SimpleNamespace(
            task_id="task-cockpit-copy-fallback",
            json=False,
            compact=True,
            copy_command=True,
        )
    )

    assert printed_info == [
        "Hero: Review Audit | style=secondary | emphasis=low",
        "Hero Risk: safety=low | confirmation=no",
        "Next Command: bos governance audit-results --task-id task-cockpit-copy-fallback",
    ]


def test_governance_cockpit_snapshot_renders_dashboard_preview(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path,
) -> None:
    printed_info: list[str] = []
    _install_result_bus(
        monkeypatch,
        [
            {
                "task_id": "task-cockpit-snapshot",
                "worker_id": "worker-z",
                "orchestration_id": "orch-z",
                "orchestration_target": "agent_cli:review",
                "control_plane": "cockpit",
                "governance_status": "DEGRADED",
                "governance_history": [
                    {
                        "action": "DOWNGRADE",
                        "actor_id": "governance-core",
                        "reason": "safe mode",
                    }
                ],
            },
        ],
    )
    monkeypatch.setattr(
        cli_governance,
        "bos_call",
        lambda uri: {
            "status": "success",
            "data": [
                {"worker_id": "worker-z", "state": "STARVING", "governance_status": "DEGRADED"},
            ],
        }
        if uri == "bos://execution/swarm/radar"
        else _raise_daemon_error(),
    )
    session_file = tmp_path / ".bos_session"
    session_file.write_text(
        json.dumps(
            {
                "session_id": "sess-local-snapshot",
                "role_id": "role-local-snapshot",
                "runtime_projection": {
                    "session_id": "sess-local-snapshot",
                    "hive_id": "personal-hive",
                    "sovereignty_level": "root-delegated",
                    "control_plane": "cockpit",
                    "controller_session_id": "sess-local-snapshot",
                    "controller_node_id": "role-local-snapshot",
                    "workers": ["worker-z"],
                    "binding_mode": "exclusive-single-session",
                    "session_kind": "cockpit",
                    "node_identity": {
                        "role_id": "role-local-snapshot",
                        "owner_id": "@Prime",
                        "governance_scope": "cockpit",
                    },
                    "role_context": {
                        "role_id": "role-local-snapshot",
                        "governance_scope": "cockpit",
                        "cockpit_mode": True,
                    },
                },
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(cli_governance, "SESSION_FILE", session_file)
    monkeypatch.setattr(cli_governance.console, "print", lambda _obj: None)
    monkeypatch.setattr(cli_governance, "print_info", lambda msg: printed_info.append(msg))

    cli_governance.handle_governance_cockpit(
        SimpleNamespace(task_id="task-cockpit-snapshot", json=False, snapshot=True)
    )

    assert printed_info == [
        "Snapshot: task-cockpit-snapshot",
        "Signals: risk=medium | severity=warning | stability=degraded",
        "Runtime: DEGRADED (1 live)",
        "Local Possession: role-local-snapshot | scope=cockpit | owner=@Prime | hive=personal-hive | sovereignty=root-delegated | controller=role-local-snapshot | workers=1",
        "Local Next: bos unpossess",
        "Hero: Enter Safe Mode",
        'Primary Command: bos governance apply-action --task-id task-cockpit-snapshot --action downgrade --actor-id <actor> --reason "enter safe mode"',
        "Next: Review Audit",
        "Next Command: bos governance audit-results --task-id task-cockpit-snapshot",
    ]


def test_governance_cockpit_json_wraps_summary_and_hero_action(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path,
) -> None:
    captured: list[str] = []
    _install_result_bus(
        monkeypatch,
        [
            {
                "task_id": "task-cockpit-2",
                "worker_id": "worker-z",
                "orchestration_id": "orch-z",
                "orchestration_target": "agent_cli:review",
                "control_plane": "cockpit",
                "governance_status": "DEGRADED",
                "governance_history": [
                    {
                        "action": "DOWNGRADE",
                        "actor_id": "governance-core",
                        "reason": "safe mode",
                    }
                ],
            },
        ],
    )
    monkeypatch.setattr(
        cli_governance,
        "bos_call",
        lambda uri: {
            "status": "success",
            "data": [
                {"worker_id": "worker-z", "state": "STARVING", "governance_status": "DEGRADED"},
            ],
        }
        if uri == "bos://execution/swarm/radar"
        else _raise_daemon_error(),
    )
    session_file = tmp_path / ".bos_session"
    session_file.write_text(
        json.dumps(
            {
                "session_id": "sess-local-json",
                "role_id": "role-local-json",
                "runtime_projection": {
                    "session_id": "sess-local-json",
                    "hive_id": "personal-hive",
                    "sovereignty_level": "root-delegated",
                    "control_plane": "cockpit",
                    "controller_session_id": "sess-local-json",
                    "controller_node_id": "role-local-json",
                    "workers": ["worker-z"],
                    "binding_mode": "exclusive-single-session",
                    "session_kind": "cockpit",
                    "node_identity": {
                        "role_id": "role-local-json",
                        "owner_id": "@Prime",
                        "governance_scope": "cockpit",
                    },
                    "role_context": {
                        "role_id": "role-local-json",
                        "governance_scope": "cockpit",
                        "cockpit_mode": True,
                    },
                },
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(cli_governance, "SESSION_FILE", session_file)
    monkeypatch.setattr(cli_governance.click, "echo", lambda data: captured.append(data))

    cli_governance.handle_governance_cockpit(
        SimpleNamespace(task_id="task-cockpit-2", json=True)
    )

    payload = json.loads(captured[0])
    assert payload["summary"]["task_id"] == "task-cockpit-2"
    assert payload["local_possession"] == {
        "session_id": "sess-local-json",
        "role_id": "role-local-json",
        "owner_id": "@Prime",
        "parent_node_id": "",
        "hive_id": "personal-hive",
        "governance_scope": "cockpit",
        "sovereignty_level": "root-delegated",
        "cockpit_mode": True,
        "control_plane": "cockpit",
        "controller_session_id": "sess-local-json",
        "controller_node_id": "role-local-json",
        "workers": ["worker-z"],
        "binding_mode": "exclusive-single-session",
        "session_kind": "cockpit",
        "persona": "",
    }
    assert payload["hero_action"] == payload["summary"]["hero_action"]
    assert payload["next_commands"] == payload["summary"]["recommended_commands"]


def test_governance_cockpit_card_renders_local_possession(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path,
) -> None:
    tables: list[_FakeTable] = []
    printed_info: list[str] = []
    _install_result_bus(
        monkeypatch,
        [
            {
                "task_id": "task-cockpit-card-local",
                "worker_id": "worker-z",
                "orchestration_id": "orch-z",
                "orchestration_target": "agent_cli:review",
                "control_plane": "cockpit",
                "governance_status": "DEGRADED",
                "governance_history": [
                    {
                        "action": "DOWNGRADE",
                        "actor_id": "governance-core",
                        "reason": "safe mode",
                    }
                ],
            },
        ],
    )
    monkeypatch.setattr(
        cli_governance,
        "bos_call",
        lambda uri: {
            "status": "success",
            "data": [
                {"worker_id": "worker-z", "state": "STARVING", "governance_status": "DEGRADED"},
            ],
        }
        if uri == "bos://execution/swarm/radar"
        else _raise_daemon_error(),
    )
    session_file = tmp_path / ".bos_session"
    session_file.write_text(
        json.dumps(
            {
                "session_id": "sess-local-card",
                "role_id": "role-local-card",
                "runtime_projection": {
                    "session_id": "sess-local-card",
                    "node_identity": {
                        "role_id": "role-local-card",
                        "owner_id": "@Prime",
                        "governance_scope": "cockpit",
                    },
                    "role_context": {
                        "role_id": "role-local-card",
                        "governance_scope": "cockpit",
                        "cockpit_mode": True,
                    },
                },
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(cli_governance, "SESSION_FILE", session_file)
    monkeypatch.setattr(cli_governance.console, "print", lambda _obj: None)
    monkeypatch.setattr(cli_governance, "print_info", lambda msg: printed_info.append(msg))

    def _fake_create_table(*_args, **_kwargs) -> _FakeTable:
        table = _FakeTable()
        tables.append(table)
        return table

    monkeypatch.setattr(cli_governance, "create_table", _fake_create_table)

    cli_governance.handle_governance_cockpit(
        SimpleNamespace(task_id="task-cockpit-card-local", json=False, card=True)
    )

    assert len(tables) == 1
    assert ("Local Possession", "role-local-card | scope=cockpit | owner=@Prime") in tables[0].rows


def test_governance_cockpit_snapshot_json_wraps_dashboard_payload(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path,
) -> None:
    captured: list[str] = []
    _install_result_bus(
        monkeypatch,
        [
            {
                "task_id": "task-cockpit-snapshot-json",
                "worker_id": "worker-z",
                "orchestration_id": "orch-z",
                "orchestration_target": "agent_cli:review",
                "control_plane": "cockpit",
                "governance_status": "DEGRADED",
                "governance_history": [
                    {
                        "action": "DOWNGRADE",
                        "actor_id": "governance-core",
                        "reason": "safe mode",
                    }
                ],
            },
        ],
    )
    monkeypatch.setattr(
        cli_governance,
        "bos_call",
        lambda uri: {
            "status": "success",
            "data": [
                {"worker_id": "worker-z", "state": "STARVING", "governance_status": "DEGRADED"},
            ],
        }
        if uri == "bos://execution/swarm/radar"
        else _raise_daemon_error(),
    )
    session_file = tmp_path / ".bos_session"
    session_file.write_text(
        json.dumps(
            {
                "session_id": "sess-local-snapshot-json",
                "role_id": "role-local-snapshot-json",
                "runtime_projection": {
                    "session_id": "sess-local-snapshot-json",
                    "node_identity": {
                        "role_id": "role-local-snapshot-json",
                        "owner_id": "@Prime",
                        "governance_scope": "cockpit",
                    },
                    "role_context": {
                        "role_id": "role-local-snapshot-json",
                        "governance_scope": "cockpit",
                        "cockpit_mode": True,
                    },
                },
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(cli_governance, "SESSION_FILE", session_file)
    monkeypatch.setattr(cli_governance.click, "echo", lambda data: captured.append(data))

    cli_governance.handle_governance_cockpit(
        SimpleNamespace(task_id="task-cockpit-snapshot-json", json=True, snapshot=True)
    )

    payload = json.loads(captured[0])
    assert payload["view"] == "snapshot"
    assert payload["task_id"] == "task-cockpit-snapshot-json"
    assert payload["signals"] == {
        "risk": "medium",
        "severity": "warning",
        "stability": "degraded",
        "runtime_state": "DEGRADED (1 live)",
        "concern": "live_degraded_workers",
    }
    assert payload["local_possession"] == {
        "session_id": "sess-local-snapshot-json",
        "role_id": "role-local-snapshot-json",
        "owner_id": "@Prime",
        "parent_node_id": "",
        "hive_id": "",
        "governance_scope": "cockpit",
        "sovereignty_level": "",
        "cockpit_mode": True,
        "control_plane": "passive",
        "controller_session_id": "",
        "controller_node_id": "",
        "workers": [],
        "binding_mode": "",
        "session_kind": "",
        "persona": "",
    }
    assert payload["local_command"] == {
        "kind": "local_possession",
        "title": "Exit Local Possession",
        "intent": "local-control",
        "severity": "neutral",
        "badge": "local-possession",
        "args": {
            "session_id": "sess-local-snapshot-json",
            "role_id": "role-local-snapshot-json",
        },
        "command": "bos unpossess",
        "label": "Exit Local Possession",
        "description": "Exit Local Possession",
        "group": "general",
        "slot": "local",
    }
    assert payload["hero_action"]["title"] == "Enter Safe Mode"
    assert payload["primary_command"]["title"] == "Enter Safe Mode"
    assert payload["next_command"]["title"] == "Review Audit"
    assert payload["commands"]["primary"] == payload["primary_command"]
    assert payload["commands"]["next"]["title"] == "Review Audit"
    assert payload["commands"]["local"] == payload["local_command"]
    assert payload["commands"]["all"][0] == payload["local_command"]
    assert payload["commands"]["all"][1:] == payload["next_commands"]


def test_governance_cockpit_compact_surfaces_local_possession(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path,
) -> None:
    printed_info: list[str] = []
    _install_result_bus(
        monkeypatch,
        [
            {
                "task_id": "task-cockpit-compact-local",
                "worker_id": "worker-z",
                "orchestration_id": "orch-z",
                "orchestration_target": "agent_cli:review",
                "control_plane": "cockpit",
                "governance_status": "DEGRADED",
                "governance_history": [
                    {
                        "action": "DOWNGRADE",
                        "actor_id": "governance-core",
                        "reason": "safe mode",
                    }
                ],
            },
        ],
    )
    monkeypatch.setattr(
        cli_governance,
        "bos_call",
        lambda uri: {
            "status": "success",
            "data": [
                {"worker_id": "worker-z", "state": "STARVING", "governance_status": "DEGRADED"},
            ],
        }
        if uri == "bos://execution/swarm/radar"
        else _raise_daemon_error(),
    )
    session_file = tmp_path / ".bos_session"
    session_file.write_text(
        json.dumps(
            {
                "session_id": "sess-local-compact",
                "role_id": "role-local-compact",
                "runtime_projection": {
                    "session_id": "sess-local-compact",
                    "node_identity": {
                        "role_id": "role-local-compact",
                        "owner_id": "@Prime",
                        "governance_scope": "cockpit",
                    },
                    "role_context": {
                        "role_id": "role-local-compact",
                        "governance_scope": "cockpit",
                        "cockpit_mode": True,
                    },
                },
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(cli_governance, "SESSION_FILE", session_file)
    monkeypatch.setattr(cli_governance.console, "print", lambda _obj: None)
    monkeypatch.setattr(cli_governance, "print_info", lambda msg: printed_info.append(msg))

    cli_governance.handle_governance_cockpit(
        SimpleNamespace(task_id="task-cockpit-compact-local", json=False, compact=True)
    )

    assert printed_info == [
        "Local Possession: role-local-compact | scope=cockpit | owner=@Prime",
        "Local Next: bos unpossess",
        "Hero: Enter Safe Mode | style=warning | emphasis=high",
        "Hero Risk: safety=medium | confirmation=yes",
        "Hero Prompt: Enter safe mode for impacted workers in task task-cockpit-compact-local?",
        'Hero Command: bos governance apply-action --task-id task-cockpit-compact-local --action downgrade --actor-id <actor> --reason "enter safe mode"',
    ]


def test_governance_cockpit_snapshot_html_renders_dashboard_mock(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path,
) -> None:
    captured: list[str] = []
    _install_result_bus(
        monkeypatch,
        [
            {
                "task_id": "task-cockpit-snapshot-html",
                "worker_id": "worker-z",
                "orchestration_id": "orch-z",
                "orchestration_target": "agent_cli:review",
                "control_plane": "cockpit",
                "governance_status": "DEGRADED",
                "governance_history": [
                    {
                        "action": "DOWNGRADE",
                        "actor_id": "governance-core",
                        "reason": "safe mode",
                    }
                ],
            },
        ],
    )
    monkeypatch.setattr(
        cli_governance,
        "bos_call",
        lambda uri: {
            "status": "success",
            "data": [
                {"worker_id": "worker-z", "state": "STARVING", "governance_status": "DEGRADED"},
            ],
        }
        if uri == "bos://execution/swarm/radar"
        else _raise_daemon_error(),
    )
    session_file = tmp_path / ".bos_session"
    session_file.write_text(
        json.dumps(
            {
                "session_id": "sess-local-html",
                "role_id": "role-local-html",
                "runtime_projection": {
                    "session_id": "sess-local-html",
                    "node_identity": {
                        "role_id": "role-local-html",
                        "owner_id": "@Prime",
                        "governance_scope": "cockpit",
                    },
                    "role_context": {
                        "role_id": "role-local-html",
                        "governance_scope": "cockpit",
                        "cockpit_mode": True,
                    },
                },
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(cli_governance, "SESSION_FILE", session_file)
    monkeypatch.setattr(cli_governance.click, "echo", lambda data: captured.append(data))

    cli_governance.handle_governance_cockpit(
        SimpleNamespace(task_id="task-cockpit-snapshot-html", snapshot=True, html=True)
    )

    html = captured[0]
    assert "<!doctype html>" in html.lower()
    assert "<title>Hive Sovereignty Cockpit Snapshot</title>" in html
    assert ".governance-cockpit-snapshot" in html
    assert ".hero-panel" in html
    assert ".signal-card" in html
    assert ".action-card" in html
    assert ".badge" in html
    assert ".intent" in html
    assert ".severity-warning" in html
    assert ".severity-success" in html
    assert '<section class="governance-cockpit-snapshot warning">' in html
    assert "<h1>task-cockpit-snapshot-html</h1>" in html
    assert "<strong>Risk</strong><span>medium</span>" in html
    assert "Local Possession" in html
    assert "role-local-html | scope=cockpit | owner=@Prime" in html
    assert "Local Next" in html
    assert "bos unpossess" in html
    assert "<strong>Hero</strong><span>Enter Safe Mode</span>" in html
    assert "Primary Command" in html
    assert "bos governance apply-action --task-id task-cockpit-snapshot-html" in html
    assert "Review Audit" in html
    assert '<section class="actions">' in html
    assert '<article class="action-card severity-warning">' in html
    assert '<span class="badge">safe-mode</span>' in html
    assert '<span class="intent">mitigate</span>' in html
    assert "Inspect Live Workers" in html
    assert "Restore Workers" in html
    assert '<article class="action-card severity-success">' in html
    assert '<span class="badge">restore</span>' in html
    assert '<span class="intent">recover</span>' in html


def test_governance_cockpit_snapshot_html_output_writes_file(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    infos: list[str] = []
    target = tmp_path / "cockpit-snapshot.html"
    _install_result_bus(
        monkeypatch,
        [
            {
                "task_id": "task-cockpit-snapshot-output",
                "worker_id": "worker-z",
                "orchestration_id": "orch-z",
                "orchestration_target": "agent_cli:review",
                "control_plane": "cockpit",
                "governance_status": "DEGRADED",
                "governance_history": [
                    {
                        "action": "DOWNGRADE",
                        "actor_id": "governance-core",
                        "reason": "safe mode",
                    }
                ],
            },
        ],
    )
    monkeypatch.setattr(
        cli_governance,
        "bos_call",
        lambda uri: {
            "status": "success",
            "data": [
                {"worker_id": "worker-z", "state": "STARVING", "governance_status": "DEGRADED"},
            ],
        }
        if uri == "bos://execution/swarm/radar"
        else _raise_daemon_error(),
    )
    monkeypatch.setattr(cli_governance, "print_success", lambda msg: infos.append(msg))

    cli_governance.handle_governance_cockpit(
        SimpleNamespace(
            task_id="task-cockpit-snapshot-output",
            snapshot=True,
            html=True,
            output=str(target),
        )
    )

    html = target.read_text(encoding="utf-8")
    assert "<!doctype html>" in html.lower()
    assert "<title>Hive Sovereignty Cockpit Snapshot</title>" in html
    assert '<section class="governance-cockpit-snapshot warning">' in html
    assert "<h1>task-cockpit-snapshot-output</h1>" in html
    assert infos == [f"Snapshot HTML written to {target}"]


def test_governance_cockpit_snapshot_html_bundle_writes_demo_files(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    infos: list[str] = []
    bundle_dir = tmp_path / "cockpit-demo"
    _install_result_bus(
        monkeypatch,
        [
            {
                "task_id": "task-cockpit-bundle",
                "worker_id": "worker-z",
                "orchestration_id": "orch-z",
                "orchestration_target": "agent_cli:review",
                "control_plane": "cockpit",
                "governance_status": "DEGRADED",
                "governance_history": [
                    {
                        "action": "DOWNGRADE",
                        "actor_id": "governance-core",
                        "reason": "safe mode",
                    }
                ],
            },
        ],
    )
    monkeypatch.setattr(
        cli_governance,
        "bos_call",
        lambda uri: {
            "status": "success",
            "data": [
                {"worker_id": "worker-z", "state": "STARVING", "governance_status": "DEGRADED"},
            ],
        }
        if uri == "bos://execution/swarm/radar"
        else _raise_daemon_error(),
    )
    session_file = tmp_path / ".bos_session"
    session_file.write_text(
        json.dumps(
            {
                "session_id": "sess-local-bundle",
                "role_id": "role-local-bundle",
                "runtime_projection": {
                    "session_id": "sess-local-bundle",
                    "node_identity": {
                        "role_id": "role-local-bundle",
                        "owner_id": "@Prime",
                        "governance_scope": "cockpit",
                    },
                    "role_context": {
                        "role_id": "role-local-bundle",
                        "governance_scope": "cockpit",
                        "cockpit_mode": True,
                    },
                },
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(cli_governance, "SESSION_FILE", session_file)
    monkeypatch.setattr(cli_governance, "print_success", lambda msg: infos.append(msg))

    cli_governance.handle_governance_cockpit(
        SimpleNamespace(
            task_id="task-cockpit-bundle",
            snapshot=True,
            html=True,
            bundle_dir=str(bundle_dir),
        )
    )

    index_html = (bundle_dir / "index.html").read_text(encoding="utf-8")
    task_html = (bundle_dir / "task-cockpit-bundle.html").read_text(encoding="utf-8")
    manifest = json.loads((bundle_dir / "manifest.json").read_text(encoding="utf-8"))

    assert "<!doctype html>" in index_html.lower()
    assert "Hive Sovereignty Cockpit Demo" in index_html
    assert "task-cockpit-bundle.html" in index_html
    assert "Enter Safe Mode" in index_html
    assert "<!doctype html>" in task_html.lower()
    assert "<h1>task-cockpit-bundle</h1>" in task_html
    assert manifest["view"] == "snapshot-bundle"
    assert manifest["primary_task_id"] == "task-cockpit-bundle"
    assert manifest["total_tasks"] == 1
    assert manifest["index_page"] == "index.html"
    assert manifest["primary_page"] == "task-cockpit-bundle.html"
    assert manifest["generated_at"].endswith("UTC")
    assert manifest["site"] == {
        "title": "Hive Sovereignty Cockpit Demo",
        "kind": "governance-cockpit-demo",
        "generated_at": manifest["generated_at"],
        "primary_task_id": "task-cockpit-bundle",
    }
    assert manifest["pages"] == {
        "index": "index.html",
        "primary": "task-cockpit-bundle.html",
        "tasks": {
            "task-cockpit-bundle": "task-cockpit-bundle.html",
        },
    }
    assert manifest["summary"] == {
        "total_tasks": 1,
        "critical": 0,
        "attention": 1,
        "contained": 0,
        "stable": 0,
    }
    assert len(manifest["tasks"]) == 1
    task_entry = manifest["tasks"][0]
    assert task_entry["task_id"] == "task-cockpit-bundle"
    assert task_entry["page_name"] == "task-cockpit-bundle.html"
    assert task_entry["risk"] == "medium"
    assert task_entry["severity"] == "warning"
    assert task_entry["concern"] == "live_degraded_workers"
    assert task_entry["hero"] == "Enter Safe Mode"
    assert task_entry["local_possession"] == {
        "session_id": "sess-local-bundle",
        "role_id": "role-local-bundle",
        "owner_id": "@Prime",
        "parent_node_id": "",
        "hive_id": "",
        "governance_scope": "cockpit",
        "sovereignty_level": "",
        "cockpit_mode": True,
        "control_plane": "passive",
        "controller_session_id": "",
        "controller_node_id": "",
        "workers": [],
        "binding_mode": "",
        "session_kind": "",
        "persona": "",
    }
    assert task_entry["local_command"] == {
        "kind": "local_possession",
        "title": "Exit Local Possession",
        "intent": "local-control",
        "severity": "neutral",
        "badge": "local-possession",
        "args": {
            "session_id": "sess-local-bundle",
            "role_id": "role-local-bundle",
        },
        "command": "bos unpossess",
        "label": "Exit Local Possession",
        "description": "Exit Local Possession",
        "group": "general",
        "slot": "local",
    }
    assert task_entry["commands"]["local"] == task_entry["local_command"]
    assert task_entry["commands"]["primary"]["title"] == "Enter Safe Mode"
    assert task_entry["commands"]["primary"]["slot"] == "primary"
    assert task_entry["commands"]["hero"]["title"] == "Enter Safe Mode"
    assert task_entry["commands"]["hero"]["slot"] == "hero"
    assert task_entry["commands"]["next"]["title"] == "Review Audit"
    assert task_entry["commands"]["next"]["slot"] == "next"
    assert task_entry["commands"]["all"][0] == task_entry["local_command"]
    assert task_entry["commands"]["all"][1]["title"] == "Review Audit"
    assert task_entry["commands"]["all"][-1]["title"] == "Restore Workers"
    assert infos == [f"Cockpit snapshot bundle written to {bundle_dir}"]


def test_governance_cockpit_snapshot_html_bundle_writes_multi_task_demo(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    infos: list[str] = []
    bundle_dir = tmp_path / "cockpit-demo-multi"
    _install_result_bus(
        monkeypatch,
        [
            {
                "task_id": "task-cockpit-bundle-a",
                "worker_id": "worker-a",
                "orchestration_id": "orch-a",
                "orchestration_target": "agent_cli:review",
                "control_plane": "cockpit",
                "governance_status": "DEGRADED",
                "governance_history": [
                    {
                        "action": "DOWNGRADE",
                        "actor_id": "governance-core",
                        "reason": "safe mode",
                    }
                ],
            },
            {
                "task_id": "task-cockpit-bundle-b",
                "worker_id": "worker-b",
                "orchestration_id": "orch-b",
                "orchestration_target": "agent_cli:writer",
                "control_plane": "cockpit",
            },
        ],
    )
    monkeypatch.setattr(
        cli_governance,
        "bos_call",
        lambda uri: {
            "status": "success",
            "data": [
                {"worker_id": "worker-a", "state": "STARVING", "governance_status": "DEGRADED"},
                {"worker_id": "worker-b", "state": "ACTIVE", "governance_status": "ACTIVE"},
            ],
        }
        if uri == "bos://execution/swarm/radar"
        else _raise_daemon_error(),
    )
    monkeypatch.setattr(cli_governance, "print_success", lambda msg: infos.append(msg))

    cli_governance.handle_governance_cockpit(
        SimpleNamespace(
            task_id="task-cockpit-bundle-a",
            snapshot=True,
            html=True,
            bundle_dir=str(bundle_dir),
            bundle_tasks="task-cockpit-bundle-b",
        )
    )

    index_html = (bundle_dir / "index.html").read_text(encoding="utf-8")
    task_a_html = (bundle_dir / "task-cockpit-bundle-a.html").read_text(encoding="utf-8")
    task_b_html = (bundle_dir / "task-cockpit-bundle-b.html").read_text(encoding="utf-8")
    manifest = json.loads((bundle_dir / "manifest.json").read_text(encoding="utf-8"))

    danger_pos = index_html.index("task-cockpit-bundle-a")
    success_pos = index_html.index("task-cockpit-bundle-b")
    assert "task-cockpit-bundle-a.html" in index_html
    assert "task-cockpit-bundle-b.html" in index_html
    assert "Attention Tasks" in index_html
    assert "Stable Tasks" in index_html
    assert "Summary" in index_html
    assert "Total Tasks" in index_html
    assert ">2<" in index_html
    assert "Attention" in index_html
    assert ">1<" in index_html
    assert "Stable" in index_html
    assert "Last Updated" in index_html
    assert "Generated At" in index_html
    assert danger_pos < success_pos
    assert "Enter Safe Mode" in index_html
    assert "Review Audit" in index_html
    assert "<h1>task-cockpit-bundle-a</h1>" in task_a_html
    assert "<h1>task-cockpit-bundle-b</h1>" in task_b_html
    assert manifest["view"] == "snapshot-bundle"
    assert manifest["primary_task_id"] == "task-cockpit-bundle-a"
    assert manifest["total_tasks"] == 2
    assert manifest["index_page"] == "index.html"
    assert manifest["primary_page"] == "task-cockpit-bundle-a.html"
    assert manifest["generated_at"].endswith("UTC")
    assert manifest["site"] == {
        "title": "Hive Sovereignty Cockpit Demo",
        "kind": "governance-cockpit-demo",
        "generated_at": manifest["generated_at"],
        "primary_task_id": "task-cockpit-bundle-a",
    }
    assert manifest["pages"] == {
        "index": "index.html",
        "primary": "task-cockpit-bundle-a.html",
        "tasks": {
            "task-cockpit-bundle-a": "task-cockpit-bundle-a.html",
            "task-cockpit-bundle-b": "task-cockpit-bundle-b.html",
        },
    }
    assert manifest["summary"] == {
        "total_tasks": 2,
        "critical": 0,
        "attention": 1,
        "contained": 0,
        "stable": 1,
    }
    assert len(manifest["tasks"]) == 2
    task_a, task_b = manifest["tasks"]
    assert task_a["task_id"] == "task-cockpit-bundle-a"
    assert task_a["page_name"] == "task-cockpit-bundle-a.html"
    assert task_a["risk"] == "medium"
    assert task_a["severity"] == "warning"
    assert task_a["concern"] == "live_degraded_workers"
    assert task_a["hero"] == "Enter Safe Mode"
    assert task_a["local_possession"] == {}
    assert task_a["local_command"] == {}
    assert task_a["commands"]["primary"]["title"] == "Enter Safe Mode"
    assert task_a["commands"]["next"]["title"] == "Review Audit"
    assert task_a["commands"]["all"][0]["title"] == "Review Audit"

    assert task_b["task_id"] == "task-cockpit-bundle-b"
    assert task_b["page_name"] == "task-cockpit-bundle-b.html"
    assert task_b["risk"] == "low"
    assert task_b["severity"] == "success"
    assert task_b["concern"] == "stable"
    assert task_b["hero"] == "Review Audit"
    assert task_b["local_possession"] == {}
    assert task_b["local_command"] == {}
    assert task_b["commands"]["primary"]["title"] == "Review Audit"
    assert task_b["commands"]["next"]["title"] == "Review Audit"
    assert task_b["commands"]["all"][0]["title"] == "Review Audit"
    assert infos == [f"Cockpit snapshot bundle written to {bundle_dir}"]


def test_governance_cockpit_json_hero_only_trims_summary_payload(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    captured: list[str] = []
    _install_result_bus(
        monkeypatch,
        [
            {
                "task_id": "task-cockpit-hero-json",
                "worker_id": "worker-z",
                "orchestration_id": "orch-z",
                "orchestration_target": "agent_cli:review",
                "control_plane": "cockpit",
                "governance_status": "DEGRADED",
                "governance_history": [
                    {
                        "action": "DOWNGRADE",
                        "actor_id": "governance-core",
                        "reason": "safe mode",
                    }
                ],
            },
        ],
    )
    monkeypatch.setattr(
        cli_governance,
        "bos_call",
        lambda uri: {
            "status": "success",
            "data": [
                {"worker_id": "worker-z", "state": "STARVING", "governance_status": "DEGRADED"},
            ],
        }
        if uri == "bos://execution/swarm/radar"
        else _raise_daemon_error(),
    )
    monkeypatch.setattr(cli_governance.click, "echo", lambda data: captured.append(data))

    cli_governance.handle_governance_cockpit(
        SimpleNamespace(task_id="task-cockpit-hero-json", json=True, hero_only=True)
    )

    payload = json.loads(captured[0])
    assert payload["task_id"] == "task-cockpit-hero-json"
    assert "summary" not in payload
    assert payload["hero_action"]["title"] == "Enter Safe Mode"
    assert payload["next_commands"][0]["kind"] == "audit"
    assert payload["next_commands"][-1]["title"] == "Restore Workers"


def test_governance_cockpit_json_compact_matches_hero_only(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path,
) -> None:
    captured: list[str] = []
    _install_result_bus(
        monkeypatch,
        [
            {
                "task_id": "task-cockpit-compact-json",
                "worker_id": "worker-z",
                "orchestration_id": "orch-z",
                "orchestration_target": "agent_cli:review",
                "control_plane": "cockpit",
                "governance_status": "DEGRADED",
                "governance_history": [
                    {
                        "action": "DOWNGRADE",
                        "actor_id": "governance-core",
                        "reason": "safe mode",
                    }
                ],
            },
        ],
    )
    monkeypatch.setattr(
        cli_governance,
        "bos_call",
        lambda uri: {
            "status": "success",
            "data": [
                {"worker_id": "worker-z", "state": "STARVING", "governance_status": "DEGRADED"},
            ],
        }
        if uri == "bos://execution/swarm/radar"
        else _raise_daemon_error(),
    )
    session_file = tmp_path / ".bos_session"
    session_file.write_text(
        json.dumps(
            {
                "session_id": "sess-local-compact-json",
                "role_id": "role-local-compact-json",
                "runtime_projection": {
                    "session_id": "sess-local-compact-json",
                    "node_identity": {
                        "role_id": "role-local-compact-json",
                        "owner_id": "@Prime",
                        "governance_scope": "cockpit",
                    },
                    "role_context": {
                        "role_id": "role-local-compact-json",
                        "governance_scope": "cockpit",
                        "cockpit_mode": True,
                    },
                },
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(cli_governance, "SESSION_FILE", session_file)
    monkeypatch.setattr(cli_governance.click, "echo", lambda data: captured.append(data))

    cli_governance.handle_governance_cockpit(
        SimpleNamespace(task_id="task-cockpit-compact-json", json=True, compact=True)
    )

    payload = json.loads(captured[0])
    assert payload["task_id"] == "task-cockpit-compact-json"
    assert "summary" not in payload
    assert payload["hero_action"]["title"] == "Enter Safe Mode"
    assert payload["hero_command"]["kind"] == "governance_action"
    assert payload["hero_command"]["title"] == "Enter Safe Mode"
    assert payload["next_command"]["kind"] == "audit"
    assert payload["commands"]["hero"]["description"] == "Enter Safe Mode"
    assert payload["commands"]["hero"]["group"] == "governance"
    assert payload["commands"]["hero"]["kind"] == "governance_action"
    assert payload["commands"]["hero"]["label"] == "Enter Safe Mode"
    assert payload["commands"]["hero"]["slot"] == "hero"
    assert payload["commands"]["primary"]["kind"] == "governance_action"
    assert payload["commands"]["primary"]["description"] == "Enter Safe Mode"
    assert payload["commands"]["primary"]["group"] == "governance"
    assert payload["commands"]["primary"]["label"] == "Enter Safe Mode"
    assert payload["commands"]["primary"]["slot"] == "primary"
    assert payload["commands"]["next"]["kind"] == "audit"
    assert payload["commands"]["next"]["description"] == "Review Audit"
    assert payload["commands"]["next"]["group"] == "inspection"
    assert payload["commands"]["next"]["label"] == "Review Audit"
    assert payload["commands"]["next"]["slot"] == "next"
    assert payload["commands"]["local"] == {
        "kind": "local_possession",
        "title": "Exit Local Possession",
        "intent": "local-control",
        "severity": "neutral",
        "badge": "local-possession",
        "args": {
            "session_id": "sess-local-compact-json",
            "role_id": "role-local-compact-json",
        },
        "command": "bos unpossess",
        "label": "Exit Local Possession",
        "description": "Exit Local Possession",
        "group": "general",
        "slot": "local",
    }
    assert payload["commands"]["all"][0] == payload["commands"]["local"]
    assert payload["commands"]["all"][1:] == payload["next_commands"]
    assert payload["next_commands"][0]["kind"] == "audit"
    assert payload["next_commands"][-1]["title"] == "Restore Workers"


def test_governance_apply_action_updates_result_bus(monkeypatch: pytest.MonkeyPatch) -> None:
    printed_success: list[str] = []
    printed_info: list[str] = []
    calls: list[tuple[str, str | None, str, str, str]] = []

    result_bus_module = types.ModuleType("result_bus")

    class ResultBus:
        def apply_governance_action(
            self,
            *,
            task_id: str,
            worker_id: str | None,
            action: str,
            actor_id: str,
            reason: str,
        ) -> dict[str, object]:
            calls.append((task_id, worker_id, action, actor_id, reason))
            return {
                "task_id": task_id,
                "worker_id": worker_id or "worker-z",
                "governance_status": "FROZEN",
                "last_action": "FREEZE",
                "last_reason": reason,
            }

    result_bus_module.ResultBus = ResultBus
    monkeypatch.setitem(
        sys.modules,
        "organs.D_Execution.organs.engine.result_bus",
        result_bus_module,
    )
    monkeypatch.setattr(cli_governance, "print_success", lambda msg: printed_success.append(msg))
    monkeypatch.setattr(cli_governance, "print_info", lambda msg: printed_info.append(msg))

    cli_governance.handle_governance_apply_action(
        SimpleNamespace(
            task_id="task-20",
            worker_id="worker-z",
            action="freeze",
            actor_id="governance-core",
            reason="manual freeze",
            json=False,
        )
    )

    assert calls == [("task-20", "worker-z", "freeze", "governance-core", "manual freeze")]
    assert printed_success
    assert "FROZEN" in printed_success[0]
    assert printed_info == [
        "Next: bos swarm radar --worker-id worker-z",
        "Next: bos governance audit-results --worker-id worker-z",
    ]


def test_governance_apply_action_json_output(monkeypatch: pytest.MonkeyPatch) -> None:
    captured: list[str] = []

    result_bus_module = types.ModuleType("result_bus")

    class ResultBus:
        def apply_governance_action(
            self,
            *,
            task_id: str,
            worker_id: str | None,
            action: str,
            actor_id: str,
            reason: str,
        ) -> dict[str, object]:
            return {
                "task_id": task_id,
                "worker_id": worker_id or "worker-json",
                "governance_status": "DEGRADED",
                "last_action": "DOWNGRADE",
                "last_reason": reason,
            }

    result_bus_module.ResultBus = ResultBus
    monkeypatch.setitem(
        sys.modules,
        "organs.D_Execution.organs.engine.result_bus",
        result_bus_module,
    )
    monkeypatch.setattr(cli_governance.click, "echo", lambda data: captured.append(data))

    cli_governance.handle_governance_apply_action(
        SimpleNamespace(
            task_id="task-21",
            worker_id=None,
            action="downgrade",
            actor_id="governance-core",
            reason="safe mode",
            json=True,
        )
    )

    payload = json.loads(captured[0])
    assert payload["task_id"] == "task-21"
    assert payload["governance_status"] == "DEGRADED"
    assert payload["last_action"] == "DOWNGRADE"


def test_governance_apply_action_task_scope_reports_batch_follow_up(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    printed_success: list[str] = []
    printed_info: list[str] = []

    result_bus_module = types.ModuleType("result_bus")

    class ResultBus:
        def apply_governance_action(
            self,
            *,
            task_id: str,
            worker_id: str | None,
            action: str,
            actor_id: str,
            reason: str,
        ) -> dict[str, object]:
            return {
                "task_id": task_id,
                "worker_id": "",
                "governance_status": "DEGRADED",
                "last_action": "DOWNGRADE",
                "last_reason": reason,
                "target_scope": "task",
                "affected_count": 2,
                "affected_workers": ["worker-a", "worker-b"],
            }

    result_bus_module.ResultBus = ResultBus
    monkeypatch.setitem(
        sys.modules,
        "organs.D_Execution.organs.engine.result_bus",
        result_bus_module,
    )
    monkeypatch.setattr(cli_governance, "print_success", lambda msg: printed_success.append(msg))
    monkeypatch.setattr(cli_governance, "print_info", lambda msg: printed_info.append(msg))

    cli_governance.handle_governance_apply_action(
        SimpleNamespace(
            task_id="task-batch-1",
            worker_id=None,
            action="downgrade",
            actor_id="governance-core",
            reason="safe mode",
            json=False,
        )
    )

    assert printed_success == [
        "Applied governance action DOWNGRADE to task task-batch-1 (2 workers) -> DEGRADED (safe mode)"
    ]
    assert printed_info == [
        "Next: bos governance audit-results --task-id task-batch-1",
    ]


def test_governance_apply_action_prefers_daemon_runtime_path_when_worker_id_present(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    printed_success: list[str] = []
    printed_info: list[str] = []
    bos_calls: list[tuple[str, dict[str, object]]] = []
    result_bus_calls: list[tuple[str, str | None, str, str, str]] = []

    result_bus_module = types.ModuleType("result_bus")

    class ResultBus:
        def apply_governance_action(
            self,
            *,
            task_id: str,
            worker_id: str | None,
            action: str,
            actor_id: str,
            reason: str,
        ) -> dict[str, object]:
            result_bus_calls.append((task_id, worker_id, action, actor_id, reason))
            return {
                "task_id": task_id,
                "worker_id": worker_id or "worker-z",
                "governance_status": "FROZEN",
                "last_action": "FREEZE",
                "last_reason": reason,
            }

    result_bus_module.ResultBus = ResultBus
    monkeypatch.setitem(
        sys.modules,
        "organs.D_Execution.organs.engine.result_bus",
        result_bus_module,
    )

    def _fake_bos_call(uri: str, payload: dict[str, object]) -> dict[str, object]:
        bos_calls.append((uri, payload))
        return {
            "status": "success",
            "worker_id": "worker-z",
            "governance_status": "FROZEN",
            "runtime_effect": "reaped",
            "last_action": "FREEZE",
            "last_reason": "manual freeze",
        }

    monkeypatch.setattr(cli_governance, "bos_call", _fake_bos_call)
    monkeypatch.setattr(cli_governance, "print_success", lambda msg: printed_success.append(msg))
    monkeypatch.setattr(cli_governance, "print_info", lambda msg: printed_info.append(msg))

    cli_governance.handle_governance_apply_action(
        SimpleNamespace(
            task_id="task-30",
            worker_id="worker-z",
            action="freeze",
            actor_id="governance-core",
            reason="manual freeze",
            json=False,
        )
    )

    assert bos_calls == [
        (
            "bos://execution/swarm/governance_action",
            {
                "worker_id": "worker-z",
                "action": "freeze",
                "actor_id": "governance-core",
                "reason": "manual freeze",
            },
        )
    ]
    assert result_bus_calls == [
        ("task-30", "worker-z", "freeze", "governance-core", "manual freeze")
    ]
    assert printed_success
    assert "runtime=reaped" in printed_success[0]
    assert printed_info == [
        "Next: bos swarm radar --worker-id worker-z",
        "Next: bos governance audit-results --worker-id worker-z",
    ]


def test_governance_apply_action_prefers_daemon_runtime_path_when_task_scope(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    printed_success: list[str] = []
    printed_info: list[str] = []
    bos_calls: list[tuple[str, dict[str, object]]] = []

    result_bus_module = types.ModuleType("result_bus")

    class ResultBus:
        def apply_governance_action(
            self,
            *,
            task_id: str,
            worker_id: str | None,
            action: str,
            actor_id: str,
            reason: str,
        ) -> dict[str, object]:
            return {
                "task_id": task_id,
                "worker_id": "",
                "governance_status": "DEGRADED",
                "last_action": "DOWNGRADE",
                "last_reason": reason,
                "target_scope": "task",
                "affected_count": 2,
                "affected_workers": ["worker-a", "worker-b"],
            }

    result_bus_module.ResultBus = ResultBus
    monkeypatch.setitem(
        sys.modules,
        "organs.D_Execution.organs.engine.result_bus",
        result_bus_module,
    )

    def _fake_bos_call(uri: str, payload: dict[str, object]) -> dict[str, object]:
        bos_calls.append((uri, payload))
        return {
            "status": "success",
            "data": {
                "task_id": "task-32",
                "target_scope": "task",
                "affected_count": 2,
                "affected_workers": ["worker-a", "worker-b"],
                "governance_status": "DEGRADED",
                "runtime_effect": "budget_capped",
                "last_action": "DOWNGRADE",
                "last_reason": "safe mode",
            },
        }

    monkeypatch.setattr(cli_governance, "bos_call", _fake_bos_call)
    monkeypatch.setattr(cli_governance, "print_success", lambda msg: printed_success.append(msg))
    monkeypatch.setattr(cli_governance, "print_info", lambda msg: printed_info.append(msg))

    cli_governance.handle_governance_apply_action(
        SimpleNamespace(
            task_id="task-32",
            worker_id=None,
            action="downgrade",
            actor_id="governance-core",
            reason="safe mode",
            json=False,
        )
    )

    assert bos_calls == [
        (
            "bos://execution/swarm/governance_action",
            {
                "task_id": "task-32",
                "action": "downgrade",
                "actor_id": "governance-core",
                "reason": "safe mode",
            },
        )
    ]
    assert printed_success == [
        "Applied governance action DOWNGRADE to task task-32 (2 workers) -> DEGRADED (safe mode) [runtime=budget_capped]"
    ]
    assert printed_info == [
        "Next: bos governance audit-results --task-id task-32",
    ]


def test_governance_apply_action_reports_task_scope_partial_runtime_failures(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    printed_success: list[str] = []
    printed_info: list[str] = []
    result_bus_calls: list[tuple[str, str | None, str, str, str]] = []

    result_bus_module = types.ModuleType("result_bus")

    class ResultBus:
        def apply_governance_action(
            self,
            *,
            task_id: str,
            worker_id: str | None,
            action: str,
            actor_id: str,
            reason: str,
        ) -> dict[str, object]:
            result_bus_calls.append((task_id, worker_id, action, actor_id, reason))
            return {
                "task_id": task_id,
                "worker_id": worker_id or "",
                "governance_status": "DEGRADED",
                "last_action": "DOWNGRADE",
                "last_reason": reason,
                "target_scope": "task" if worker_id is None else "worker",
                "affected_count": 1 if worker_id else 3,
                "affected_workers": [worker_id] if worker_id else ["worker-a", "worker-b", "worker-c"],
            }

    result_bus_module.ResultBus = ResultBus
    monkeypatch.setitem(
        sys.modules,
        "organs.D_Execution.organs.engine.result_bus",
        result_bus_module,
    )

    monkeypatch.setattr(
        cli_governance,
        "bos_call",
        lambda uri, payload: {
            "status": "success",
            "data": {
                "task_id": "task-33",
                "target_scope": "task",
                "total_workers": 3,
                "affected_count": 1,
                "affected_workers": ["worker-a"],
                "skipped_workers": ["worker-b"],
                "failed_workers": [
                    {"worker_id": "worker-c", "message": "runtime channel broken"}
                ],
                "partial_failure": True,
                "governance_status": "DEGRADED",
                "runtime_effect": "partial_failure",
                "last_action": "DOWNGRADE",
                "last_reason": "safe mode",
            },
        },
    )
    monkeypatch.setattr(cli_governance, "print_success", lambda msg: printed_success.append(msg))
    monkeypatch.setattr(cli_governance, "print_info", lambda msg: printed_info.append(msg))

    cli_governance.handle_governance_apply_action(
        SimpleNamespace(
            task_id="task-33",
            worker_id=None,
            action="downgrade",
            actor_id="governance-core",
            reason="safe mode",
            json=False,
        )
    )

    assert result_bus_calls == [
        ("task-33", "worker-a", "downgrade", "governance-core", "safe mode")
    ]
    assert printed_success == [
        "Applied governance action DOWNGRADE to task task-33 (1/3 workers) -> DEGRADED (safe mode) [runtime=partial_failure]"
    ]
    assert printed_info == [
        "Runtime skipped inactive workers: worker-b",
        "Runtime failed workers: worker-c (runtime channel broken)",
        "Next: bos governance audit-results --task-id task-33",
    ]


def test_governance_apply_action_reports_task_scope_partial_runtime_restore(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    printed_success: list[str] = []
    printed_info: list[str] = []
    result_bus_calls: list[tuple[str, str | None, str, str, str]] = []

    result_bus_module = types.ModuleType("result_bus")

    class ResultBus:
        def apply_governance_action(
            self,
            *,
            task_id: str,
            worker_id: str | None,
            action: str,
            actor_id: str,
            reason: str,
        ) -> dict[str, object]:
            result_bus_calls.append((task_id, worker_id, action, actor_id, reason))
            return {
                "task_id": task_id,
                "worker_id": worker_id or "",
                "governance_status": "ACTIVE",
                "last_action": "RESTORE",
                "last_reason": reason,
                "target_scope": "task" if worker_id is None else "worker",
                "affected_count": 1 if worker_id else 3,
                "affected_workers": [worker_id] if worker_id else ["worker-r1", "worker-r2", "worker-r3"],
            }

    result_bus_module.ResultBus = ResultBus
    monkeypatch.setitem(
        sys.modules,
        "organs.D_Execution.organs.engine.result_bus",
        result_bus_module,
    )

    monkeypatch.setattr(
        cli_governance,
        "bos_call",
        lambda uri, payload: {
            "status": "success",
            "data": {
                "task_id": "task-34",
                "target_scope": "task",
                "total_workers": 3,
                "affected_count": 1,
                "affected_workers": ["worker-r1"],
                "skipped_workers": ["worker-r2"],
                "failed_workers": [
                    {"worker_id": "worker-r3", "message": "restore channel broken"}
                ],
                "partial_failure": True,
                "governance_status": "ACTIVE",
                "runtime_effect": "partial_failure",
                "last_action": "RESTORE",
                "last_reason": "resume after review",
            },
        },
    )
    monkeypatch.setattr(cli_governance, "print_success", lambda msg: printed_success.append(msg))
    monkeypatch.setattr(cli_governance, "print_info", lambda msg: printed_info.append(msg))

    cli_governance.handle_governance_apply_action(
        SimpleNamespace(
            task_id="task-34",
            worker_id=None,
            action="restore",
            actor_id="governance-core",
            reason="resume after review",
            json=False,
        )
    )

    assert result_bus_calls == [
        ("task-34", "worker-r1", "restore", "governance-core", "resume after review")
    ]
    assert printed_success == [
        "Applied governance action RESTORE to task task-34 (1/3 workers) -> ACTIVE (resume after review) [runtime=partial_failure]"
    ]
    assert printed_info == [
        "Runtime skipped inactive workers: worker-r2",
        "Runtime failed workers: worker-r3 (restore channel broken)",
        "Next: bos governance audit-results --task-id task-34",
    ]


def test_governance_apply_action_falls_back_to_result_bus_when_daemon_unreachable(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    printed_success: list[str] = []
    printed_info: list[str] = []
    result_bus_calls: list[tuple[str, str | None, str, str, str]] = []

    result_bus_module = types.ModuleType("result_bus")

    class ResultBus:
        def apply_governance_action(
            self,
            *,
            task_id: str,
            worker_id: str | None,
            action: str,
            actor_id: str,
            reason: str,
        ) -> dict[str, object]:
            result_bus_calls.append((task_id, worker_id, action, actor_id, reason))
            return {
                "task_id": task_id,
                "worker_id": worker_id or "worker-z",
                "governance_status": "FROZEN",
                "last_action": "FREEZE",
                "last_reason": reason,
            }

    result_bus_module.ResultBus = ResultBus
    monkeypatch.setitem(
        sys.modules,
        "organs.D_Execution.organs.engine.result_bus",
        result_bus_module,
    )
    monkeypatch.setattr(cli_governance, "bos_call", _raise_daemon_error)
    monkeypatch.setattr(cli_governance, "print_success", lambda msg: printed_success.append(msg))
    monkeypatch.setattr(cli_governance, "print_info", lambda msg: printed_info.append(msg))

    cli_governance.handle_governance_apply_action(
        SimpleNamespace(
            task_id="task-31",
            worker_id="worker-z",
            action="freeze",
            actor_id="governance-core",
            reason="manual freeze",
            json=False,
        )
    )

    assert result_bus_calls == [
        ("task-31", "worker-z", "freeze", "governance-core", "manual freeze")
    ]
    assert printed_success
    assert printed_info == [
        "Next: bos swarm radar --worker-id worker-z",
        "Next: bos governance audit-results --worker-id worker-z",
    ]
