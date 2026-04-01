# ---
# domain: D-Governance
# layer: test
# status: active
# ---
from __future__ import annotations

import json
from unittest.mock import patch

from bin.bos_cli.api_client import DaemonConnectionError
from bin.bos_cli.main import main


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
        },
    )
    payload = json.loads(capsys.readouterr().out)
    assert payload["round_id"] == "round-1"
    assert payload["participants"] == ["twin-a", "twin-b"]
    assert payload["governance_scope"] == "family"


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
