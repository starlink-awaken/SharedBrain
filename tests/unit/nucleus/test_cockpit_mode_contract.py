from __future__ import annotations

from nucleus.interfaces.cockpit_mode import (
    CockpitBinding,
    apply_cockpit_binding,
    cockpit_binding_from_session,
)
from nucleus.interfaces.possession import PossessionSession
from nucleus.interfaces.worker_context import WorkerContext


def test_cockpit_binding_from_session_uses_possession_identity_surface():
    """Cockpit binding should derive control-plane metadata from possession."""

    session = PossessionSession(
        session_id="sess-cockpit",
        role_id="digital-twin",
        soul_data={
            "identity": {
                "node_id": "laowang-cockpit",
                "owner": "@Prime",
                "risk_tier": "high",
                "governance_scope": "cockpit",
                "cockpit_mode": True,
            }
        },
    )

    binding = cockpit_binding_from_session(session)

    assert binding.control_plane == "cockpit"
    assert binding.controller_session_id == "sess-cockpit"
    assert binding.controller_node_id == "laowang-cockpit"
    assert binding.owner_id == "@Prime"
    assert binding.governance_scope == "cockpit"


def test_apply_cockpit_binding_projects_control_plane_onto_worker_context():
    """Applying cockpit binding should stamp a worker with controller metadata."""

    ctx = WorkerContext(
        worker_id="worker-cockpit",
        role_id="work-assistant",
        task_id="task-1",
        mcp_endpoint="http://localhost:7421/mcp",
        soul_md_path="/repo/SOUL.md",
    )
    binding = CockpitBinding(
        controller_session_id="sess-cockpit",
        controller_node_id="laowang-cockpit",
        owner_id="@Prime",
        governance_scope="cockpit",
        risk_tier="high",
    )

    projected = apply_cockpit_binding(ctx, binding)

    assert projected.owner_id == "@Prime"
    assert projected.parent_node_id == "laowang-cockpit"
    assert projected.run_mode == "collective"
    assert projected.governance_scope == "cockpit"
    assert projected.control_plane == "cockpit"
    assert projected.controller_session_id == "sess-cockpit"
    assert projected.controller_node_id == "laowang-cockpit"
