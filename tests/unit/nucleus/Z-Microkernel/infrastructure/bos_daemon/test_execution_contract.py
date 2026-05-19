from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Microkernel/infrastructure/bos_daemon/AGENTS.md
Layer: L3
---
"""


from pathlib import Path

import pytest


def test_bos_uri_contract_matrix_freezes_wave1_execution_slice() -> None:
    from nucleus.Z_Microkernel.infrastructure.bos_daemon.execution_contract import (
        describe_bos_uri_contract,
    )

    assert describe_bos_uri_contract("bos://execution/task/list") == {
        "uri": "bos://execution/task/list",
        "daemon_required": True,
        "control_plane_mode": "session_auto_attach_and_gate",
        "fallback_allowed": False,
    }
    assert describe_bos_uri_contract("bos://execution/swarm/governance_action") == {
        "uri": "bos://execution/swarm/governance_action",
        "daemon_required": True,
        "control_plane_mode": "session_auto_attach_and_gate",
        "fallback_allowed": True,
    }
    assert describe_bos_uri_contract("bos://memory/fact_graph/query") == {
        "uri": "bos://memory/fact_graph/query",
        "daemon_required": True,
        "control_plane_mode": "passthrough_only",
        "fallback_allowed": False,
    }


def test_active_cli_docs_match_wave1_execution_contract() -> None:
    cli_guide = Path("docs/01-users/03-guides/cli-guide.md").read_text(encoding="utf-8")
    bin_readme = Path("bin/README.md").read_text(encoding="utf-8")
    bos_uri_reference = Path("docs/60-api/bos-uri-v1-reference.md").read_text(encoding="utf-8")

    for content in (cli_guide, bin_readme, bos_uri_reference):
        assert "--control-plane" in content
        assert "auto-attach" in content
        assert "bos://execution/swarm/governance_action" in content

    assert "other BOS URIs only forward an explicit" in cli_guide


def test_allowlisted_execution_fallback_candidate_does_not_require_detail_uri() -> None:
    from nucleus.Z_Microkernel.infrastructure.bos_daemon.execution_contract import (
        is_execution_fallback_candidate,
    )

    result = {
        "status": "error",
        "code": "uri_unresolved",
        "detail": {
            "reason": "route_unresolved",
            "domain": "execution",
            "resource": "swarm",
            "action": "governance_action",
        },
    }

    assert is_execution_fallback_candidate(
        result,
        "bos://execution/swarm/governance_action",
    ) is True


@pytest.mark.parametrize(
    ("result", "uri"),
    [
        (
            {
                "status": "error",
                "code": "uri_unresolved",
                "detail": {
                    "reason": "route_unresolved",
                    "uri": "bos://execution/swarm/other_action",
                },
            },
            "bos://execution/swarm/governance_action",
        ),
        (
            {
                "status": "error",
                "code": "uri_unresolved",
                "detail": {
                    "reason": "permission_denied",
                    "uri": "bos://execution/swarm/governance_action",
                },
            },
            "bos://execution/swarm/governance_action",
        ),
        (
            {
                "status": "success",
                "code": "uri_unresolved",
                "detail": {
                    "reason": "route_unresolved",
                    "uri": "bos://execution/swarm/governance_action",
                },
            },
            "bos://execution/swarm/governance_action",
        ),
        (
            {
                "status": "error",
                "code": "uri_unresolved",
                "detail": {
                    "reason": "route_unresolved",
                    "uri": "bos://execution/swarm/governance_action",
                },
            },
            "bos://execution/task/list",
        ),
    ],
)
def test_execution_fallback_candidate_rejects_non_contract_cases(
    result: dict[str, object],
    uri: str,
) -> None:
    from nucleus.Z_Microkernel.infrastructure.bos_daemon.execution_contract import (
        is_execution_fallback_candidate,
    )

    assert is_execution_fallback_candidate(result, uri) is False
