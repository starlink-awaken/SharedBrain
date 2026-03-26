from __future__ import annotations

from nucleus.interfaces.memory_sovereignty import MemorySovereigntyContext


def test_memory_sovereignty_context_to_dict_projects_stable_contract():
    """MemorySovereigntyContext should expose a stable service-facing payload."""

    context = MemorySovereigntyContext(
        owner_id="role-architect",
        primary_scope="task-alpha",
        role_id="role-architect",
        task_id="task-alpha",
        mount_summary={
            "owner_id": "role-architect",
            "primary_scope": "task-alpha",
            "mount_types": ["domain", "runtime"],
        },
    )

    assert context.to_dict() == {
        "owner_id": "role-architect",
        "primary_scope": "task-alpha",
        "role_id": "role-architect",
        "task_id": "task-alpha",
        "mount_summary": {
            "owner_id": "role-architect",
            "primary_scope": "task-alpha",
            "mount_types": ["domain", "runtime"],
        },
    }


def test_memory_sovereignty_context_defaults_optional_fields_to_empty_values():
    """Role/task fields should stay optional without inventing fake runtime context."""

    context = MemorySovereigntyContext(
        owner_id="agent-observer",
        primary_scope="task-observer",
    )

    assert context.to_dict() == {
        "owner_id": "agent-observer",
        "primary_scope": "task-observer",
        "role_id": "",
        "task_id": "",
        "mount_summary": {},
    }
