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
# Test Governance Hive Cli ≡ Test
# 内涵 ≝ {Test, Governance, Hive, Cli}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestGovernanceHiveCli)}
# 功能 ⊢ {Test_Governance, Governance_Hive, Hive_Init}
# =============================================================================

# ---
# domain: D-Governance
# layer: test
# status: active
# ---

import asyncio
import importlib
import json
from unittest.mock import patch

from bin.bos_cli.api_client import DaemonConnectionError
from bin.bos_cli.main import main


class _CapturingRouter:
    def __init__(self) -> None:
        self.routes: dict[str, dict[str, object]] = {}

    def register(self, domain: str, resource: str, handler: object) -> None:
        self.routes.setdefault(domain, {})[resource] = handler


def _real_hive_cluster_approval_payload() -> dict[str, object]:
    try:
        governance_uri_registrar = importlib.import_module(
            "organs.D_Governance.organs.uri.uri_registrar"
        )
    except ModuleNotFoundError:
        return {
            "status": "approval_required",
            "proposal_id": "approval-proposal-1",
            "approval_type": "governance",
            "governance_scope": "cluster",
            "summary": "Approval required for bos://hive/federate/init_round (cluster)",
            "requested_by": "governance:hive-federation",
            "required_fields": ["consent_acknowledged", "approval_receipt"],
        }

    router = _CapturingRouter()
    governance_uri_registrar.register_governance_routes(router)
    handler = router.routes["hive"]["federate"]
    result = asyncio.run(
        handler(
            "bos://hive/federate/init_round",
            {
                "participant_twin_ids": ["twin-a"],
                "governance_scope": "cluster",
            },
        )
    )
    assert isinstance(result, dict)
    return result


def test_governance_hive_members_json_calls_hive_members_route(capsys) -> None:
    with patch(
        "bin.bos_cli.governance.bos_call",
        return_value={
            "status": "success",
            "members": [
                {
                    "twin_id": "twin-1",
                    "member_name": "Alice",
                    "role": "guardian",
                    "trust_level": "acquaintance",
                }
            ],
        },
    ) as bos_call_mock:
        with patch("sys.argv", ["bos_cli", "governance", "hive", "members", "--json"]):
            main()

    bos_call_mock.assert_called_once_with("bos://hive/members/list", {})
    payload = json.loads(capsys.readouterr().out)
    assert payload["count"] == 1
    assert payload["members"][0]["twin_id"] == "twin-1"


def test_governance_hive_deliberate_json_calls_hive_create_session_route(capsys) -> None:
    with patch(
        "bin.bos_cli.governance.bos_call",
        return_value={
            "status": "success",
            "session": {
                "session_id": "sess-1",
                "topic": "Next move",
                "participants": ["twin-a", "twin-b"],
                "consensus_mode": "majority",
                "anonymous": False,
            },
        },
    ) as bos_call_mock:
        with patch(
            "sys.argv",
            [
                "bos_cli",
                "governance",
                "hive",
                "deliberate",
                "--topic",
                "Next move",
                "--participant",
                "twin-a",
                "--participant",
                "twin-b",
                "--json",
            ],
        ):
            main()

    bos_call_mock.assert_called_once_with(
        "bos://hive/deliberate/create_session",
        {
            "topic": "Next move",
            "participant_twin_ids": ["twin-a", "twin-b"],
            "consensus_mode": "majority",
            "anonymous": False,
        },
    )
    payload = json.loads(capsys.readouterr().out)
    assert payload["session_id"] == "sess-1"
    assert payload["participants"] == ["twin-a", "twin-b"]


def test_governance_hive_deliberate_submit_proposal_json_calls_canonical_route(capsys) -> None:
    with patch(
        "bin.bos_cli.governance.bos_call",
        return_value={
            "status": "success",
            "proposal": {
                "proposal_id": "prop-1",
                "twin_id": "twin-a",
                "content": "Approve the migration",
            },
        },
    ) as bos_call_mock:
        with patch(
            "sys.argv",
            [
                "bos_cli",
                "governance",
                "hive",
                "deliberate",
                "--action",
                "submit_proposal",
                "--session-id",
                "sess-1",
                "--twin-id",
                "twin-a",
                "--content",
                "Approve the migration",
                "--json",
            ],
        ):
            main()

    bos_call_mock.assert_called_once_with(
        "bos://hive/deliberate/submit_proposal",
        {
            "session_id": "sess-1",
            "twin_id": "twin-a",
            "content": "Approve the migration",
        },
    )
    payload = json.loads(capsys.readouterr().out)
    assert payload["submitted"] is True
    assert payload["proposal"]["proposal_id"] == "prop-1"


def test_governance_hive_federate_init_json_calls_canonical_route(capsys) -> None:
    with patch(
        "bin.bos_cli.governance.bos_call",
        return_value={
            "status": "success",
            "round": {
                "round_id": "round-1",
                "participants": ["twin-a", "twin-b"],
            },
            "governance_scope": "family",
        },
    ) as bos_call_mock:
        with patch(
            "sys.argv",
            [
                "bos_cli",
                "governance",
                "hive",
                "federate",
                "--action",
                "init",
                "--participant",
                "twin-a",
                "--participant",
                "twin-b",
                "--json",
            ],
        ):
            main()

    bos_call_mock.assert_called_once_with(
        "bos://hive/federate/init_round",
        {
            "participant_twin_ids": ["twin-a", "twin-b"],
            "governance_scope": "family",
        },
    )
    payload = json.loads(capsys.readouterr().out)
    assert payload["round_id"] == "round-1"
    assert payload["participants"] == ["twin-a", "twin-b"]
    assert payload["governance_scope"] == "family"


def test_governance_hive_federate_cluster_scope_prints_approval_guidance(capsys) -> None:
    approval_payload = _real_hive_cluster_approval_payload()

    with patch(
        "bin.bos_cli.governance.bos_call",
        return_value=approval_payload,
    ) as bos_call_mock:
        with patch(
            "sys.argv",
            [
                "bos_cli",
                "governance",
                "hive",
                "federate",
                "--action",
                "init",
                "--participant",
                "twin-a",
                "--governance-scope",
                "cluster",
            ],
        ):
            main()

    bos_call_mock.assert_called_once_with(
        "bos://hive/federate/init_round",
        {
            "participant_twin_ids": ["twin-a"],
            "governance_scope": "cluster",
        },
    )
    output = capsys.readouterr().out
    assert "approval required" in output
    assert f"proposal_id={approval_payload['proposal_id']}" in output
    assert "approval_type=governance" in output
    assert "governance_scope=cluster" in output
    assert "Summary: Approval required for bos://hive/federate/init_round (cluster)" in output
    assert "Requested by: governance:hive-federation" in output
    assert "Required fields: consent_acknowledged, approval_receipt" in output
    assert "Approval preflight (governance flow): informational only" in output
    assert "Scope category: cluster" in output
    assert "bos approval show <proposal_id>" in output
    assert "compat:" in output
    assert "bos federation" in output
    assert "approval-show <proposal_id>" in output
    assert "bos approval submit <proposal_id>" in output
    assert "approval-submit <proposal_id>" in output
    assert "--approver" in output
    assert "--reason <text>" in output


def test_governance_hive_federate_cluster_scope_json_preserves_approval_payload(capsys) -> None:
    approval_payload = _real_hive_cluster_approval_payload()
    with patch(
        "bin.bos_cli.governance.bos_call",
        return_value=approval_payload,
    ) as bos_call_mock:
        with patch(
            "sys.argv",
            [
                "bos_cli",
                "governance",
                "hive",
                "federate",
                "--action",
                "init",
                "--participant",
                "twin-a",
                "--governance-scope",
                "cluster",
                "--json",
            ],
        ):
            main()

    bos_call_mock.assert_called_once_with(
        "bos://hive/federate/init_round",
        {
            "participant_twin_ids": ["twin-a"],
            "governance_scope": "cluster",
        },
    )
    payload = json.loads(capsys.readouterr().out)
    assert payload == approval_payload


def test_governance_hive_federate_apply_forwards_scope_and_consent(capsys) -> None:
    with patch(
        "bin.bos_cli.governance.bos_call",
        return_value={
            "status": "success",
            "result": {"applied": True},
            "governance_scope": "cluster",
        },
    ) as bos_call_mock:
        with patch(
            "sys.argv",
            [
                "bos_cli",
                "governance",
                "hive",
                "federate",
                "--action",
                "apply",
                "--round-id",
                "round-1",
                "--global-model-json",
                "[0.1, 0.2]",
                "--governance-scope",
                "cluster",
                "--consent-acknowledged",
                "--json",
            ],
        ):
            main()

    bos_call_mock.assert_called_once_with(
        "bos://hive/federate/apply",
        {
            "round_id": "round-1",
            "global_model": [0.1, 0.2],
            "governance_scope": "cluster",
            "consent_acknowledged": True,
        },
    )
    payload = json.loads(capsys.readouterr().out)
    assert payload["applied"] is True
    assert payload["governance_scope"] == "cluster"


def test_governance_hive_insights_detect_json_calls_canonical_route(capsys) -> None:
    patterns = [
        {
            "name": "stable federation quorum",
            "confidence": 0.9,
            "evidence": ["vote drift dropped"],
        }
    ]

    with patch(
        "bin.bos_cli.governance.bos_call",
        return_value={
            "status": "success",
            "insights": [
                {
                    "insight_id": "ins-1",
                    "description": "Emerging pattern: stable federation quorum",
                    "confidence": 0.9,
                }
            ],
        },
    ) as bos_call_mock:
        with patch(
            "sys.argv",
            [
                "bos_cli",
                "governance",
                "hive",
                "insights",
                "--action",
                "detect",
                "--patterns-json",
                json.dumps(patterns),
                "--json",
            ],
        ):
            main()

    bos_call_mock.assert_called_once_with(
        "bos://hive/insights/detect",
        {
            "pattern_cluster": patterns,
        },
    )
    payload = json.loads(capsys.readouterr().out)
    assert payload["count"] == 1
    assert payload["insights"][0]["insight_id"] == "ins-1"


def test_governance_hive_insights_recommend_without_patterns_uses_canonical_route(capsys) -> None:
    with patch(
        "bin.bos_cli.governance.bos_call",
        return_value={
            "status": "success",
            "recommendation": "Hold the current family scope until quorum stabilizes.",
        },
    ) as bos_call_mock:
        with patch(
            "sys.argv",
            [
                "bos_cli",
                "governance",
                "hive",
                "insights",
                "--action",
                "recommend",
                "--json",
            ],
        ):
            main()

    bos_call_mock.assert_called_once_with("bos://hive/insights/recommend", {})
    payload = json.loads(capsys.readouterr().out)
    assert payload["recommendation"].startswith("Hold the current family scope")


def test_governance_hive_members_handles_daemon_connection_error(capsys) -> None:
    with patch(
        "bin.bos_cli.governance.bos_call",
        side_effect=DaemonConnectionError("daemon offline"),
    ):
        with patch("sys.argv", ["bos_cli", "governance", "hive", "members"]):
            main()

    assert "daemon offline" in capsys.readouterr().out
