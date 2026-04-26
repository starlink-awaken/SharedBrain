from __future__ import annotations

from nucleus.Z_Spore.interfaces.memory_sovereignty import MemorySovereigntyContext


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
        sovereignty_level="domain",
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
        "sovereignty_level": "domain",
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
        "sovereignty_level": "",
    }


def test_memory_sovereignty_context_visible_scopes_and_access_checks():
    """Service-facing sovereignty context should expose a minimal authorization helper."""

    context = MemorySovereigntyContext(
        owner_id="role-digital-twin",
        primary_scope="work-hive",
        role_id="role-digital-twin",
        mount_summary={
            "governance_scopes": ["root", "family-hive"],
            "allowed_scopes": ["shared"],
        },
    )

    assert context.visible_scopes() == {"work-hive", "root", "family-hive", "shared"}
    assert context.can_access(governance_scope="root")
    assert context.can_access(governance_scope="shared")
    assert context.can_access(owner_id="role-digital-twin", governance_scope="private")
    assert not context.can_access(governance_scope="medical-private")
