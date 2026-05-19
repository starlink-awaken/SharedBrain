from __future__ import annotations

"""
---
Type: Interface
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: nucleus/interfaces
Summary: "Prototype, role, and hive template contracts for sovereign hive node assembly."
Authority: docs/20-architecture/protocols/role-skill-tool-assembly-contract.md
Tags:
  - template
  - role-template
  - hive-template
  - assembly
  - queen-system
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Template Contracts ≡ Module
# 内涵 ≝ {Template, Contracts}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, TemplateContracts)}
# 功能 ⊢ {Template_Contracts, Init_Template, Validate_Contracts}
# =============================================================================



from dataclasses import dataclass, field
from typing import Any

from nucleus.interfaces.node_assembly import NodeAssemblySpec

__all__ = [
    "HiveTemplate",
    "NodeTemplateLibrary",
    "PrototypeTemplate",
    "RoleTemplate",
    "TemplateLibrary",
    "assemble_node_from_templates",
    "get_default_template_library",
]


def _unique_extend(*sequences: list[str]) -> list[str]:
    """Return a stable de-duplicated concatenation of string sequences."""
    result: list[str] = []
    seen: set[str] = set()
    for sequence in sequences:
        for item in sequence:
            value = str(item).strip()
            if not value or value in seen:
                continue
            seen.add(value)
            result.append(value)
    return result


def _merge_dicts(*mappings: dict[str, Any]) -> dict[str, Any]:
    """Deep-merge dictionaries from left to right."""
    result: dict[str, Any] = {}
    for mapping in mappings:
        for key, value in mapping.items():
            if (
                key in result
                and isinstance(result[key], dict)
                and isinstance(value, dict)
            ):
                result[key] = _merge_dicts(result[key], value)
            else:
                result[key] = value
    return result


@dataclass(slots=True)
class PrototypeTemplate:
    """Base archetype template for a sovereign hive node."""

    template_id: str
    version: str = "1.0.0"
    primary_archetype: str = ""
    secondary_archetypes: list[str] = field(default_factory=list)
    description: str = ""
    skill_bundle: list[str] = field(default_factory=list)
    tool_bundle: list[str] = field(default_factory=list)
    memory_mounts: list[str] = field(default_factory=list)
    governance: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-serialisable mapping."""
        return {
            "template_id": self.template_id,
            "version": self.version,
            "primary_archetype": self.primary_archetype,
            "secondary_archetypes": list(self.secondary_archetypes),
            "description": self.description,
            "skill_bundle": list(self.skill_bundle),
            "tool_bundle": list(self.tool_bundle),
            "memory_mounts": list(self.memory_mounts),
            "governance": dict(self.governance),
        }


@dataclass(slots=True)
class RoleTemplate:
    """Role-level template layered on top of a prototype template."""

    template_id: str
    role_id: str
    prototype_id: str
    version: str = "1.0.0"
    hive_template_id: str = ""
    owner_id: str = ""
    description: str = ""
    primary_archetype: str = ""
    secondary_archetypes: list[str] = field(default_factory=list)
    identity_profile: dict[str, Any] = field(default_factory=dict)
    persona_profile: dict[str, Any] = field(default_factory=dict)
    skill_bundle: list[str] = field(default_factory=list)
    tool_bundle: list[str] = field(default_factory=list)
    memory_mounts: list[str] = field(default_factory=list)
    governance: dict[str, Any] = field(default_factory=dict)
    spawn_policy: dict[str, Any] = field(default_factory=dict)
    mutation_policy: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-serialisable mapping."""
        return {
            "template_id": self.template_id,
            "role_id": self.role_id,
            "prototype_id": self.prototype_id,
            "version": self.version,
            "hive_template_id": self.hive_template_id,
            "owner_id": self.owner_id,
            "description": self.description,
            "primary_archetype": self.primary_archetype,
            "secondary_archetypes": list(self.secondary_archetypes),
            "identity_profile": dict(self.identity_profile),
            "persona_profile": dict(self.persona_profile),
            "skill_bundle": list(self.skill_bundle),
            "tool_bundle": list(self.tool_bundle),
            "memory_mounts": list(self.memory_mounts),
            "governance": dict(self.governance),
            "spawn_policy": dict(self.spawn_policy),
            "mutation_policy": dict(self.mutation_policy),
        }


@dataclass(slots=True)
class HiveTemplate:
    """Hive-level template that defines shared memory and default roles."""

    template_id: str
    version: str = "1.0.0"
    owner_id: str = ""
    description: str = ""
    default_role_templates: list[str] = field(default_factory=list)
    shared_memory_mounts: list[str] = field(default_factory=list)
    governance: dict[str, Any] = field(default_factory=dict)
    spawn_policy: dict[str, Any] = field(default_factory=dict)
    mutation_policy: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-serialisable mapping."""
        return {
            "template_id": self.template_id,
            "version": self.version,
            "owner_id": self.owner_id,
            "description": self.description,
            "default_role_templates": list(self.default_role_templates),
            "shared_memory_mounts": list(self.shared_memory_mounts),
            "governance": dict(self.governance),
            "spawn_policy": dict(self.spawn_policy),
            "mutation_policy": dict(self.mutation_policy),
        }


class TemplateLibrary:
    """In-memory library for prototype, role, and hive templates."""

    def __init__(self) -> None:
        self._prototypes: dict[str, PrototypeTemplate] = {}
        self._roles: dict[str, RoleTemplate] = {}
        self._hives: dict[str, HiveTemplate] = {}

    def register_prototype(self, template: PrototypeTemplate) -> None:
        self._prototypes[template.template_id] = template

    def register_role(self, template: RoleTemplate) -> None:
        self._roles[template.template_id] = template
        self._roles[template.role_id] = template

    def register_hive(self, template: HiveTemplate) -> None:
        self._hives[template.template_id] = template

    def get_prototype(self, template_id: str) -> PrototypeTemplate | None:
        return self._prototypes.get(template_id)

    def get_role(self, template_id_or_role_id: str) -> RoleTemplate | None:
        return self._roles.get(template_id_or_role_id)

    def get_hive(self, template_id: str) -> HiveTemplate | None:
        return self._hives.get(template_id)

    def list_prototypes(self) -> list[PrototypeTemplate]:
        return sorted(self._prototypes.values(), key=lambda template: template.template_id)

    def list_roles(self) -> list[RoleTemplate]:
        seen: set[str] = set()
        result: list[RoleTemplate] = []
        for template in sorted(self._roles.values(), key=lambda t: t.template_id):
            if template.template_id in seen:
                continue
            seen.add(template.template_id)
            result.append(template)
        return result

    def list_hives(self) -> list[HiveTemplate]:
        return sorted(self._hives.values(), key=lambda template: template.template_id)

    def build_node_assembly(
        self,
        role_template_id: str,
        *,
        created_by: str,
        hive_template_id: str = "",
        parent_node_id: str = "",
        hive_id: str = "",
        owner_id: str = "",
        governance_overrides: dict[str, Any] | None = None,
    ) -> NodeAssemblySpec:
        """Materialize a node assembly spec from registered templates."""
        role_template = self.get_role(role_template_id)
        if role_template is None:
            raise KeyError(f"Role template '{role_template_id}' not found")

        prototype_template = self.get_prototype(role_template.prototype_id)
        hive_template = self.get_hive(hive_template_id or role_template.hive_template_id)

        return assemble_node_from_templates(
            role_template,
            prototype_template=prototype_template,
            hive_template=hive_template,
            created_by=created_by,
            parent_node_id=parent_node_id,
            hive_id=hive_id,
            owner_id=owner_id,
            governance_overrides=governance_overrides,
        )


NodeTemplateLibrary = TemplateLibrary


def assemble_node_from_templates(
    role_template: RoleTemplate,
    *,
    prototype_template: PrototypeTemplate | None = None,
    hive_template: HiveTemplate | None = None,
    created_by: str,
    parent_node_id: str = "",
    hive_id: str = "",
    owner_id: str = "",
    governance_overrides: dict[str, Any] | None = None,
) -> NodeAssemblySpec:
    """Combine template layers into a normalized NodeAssemblySpec."""
    prototype_template = prototype_template or PrototypeTemplate(
        template_id=f"{role_template.prototype_id or 'prototype'}_fallback",
    )
    governance = _merge_dicts(
        prototype_template.governance,
        role_template.governance,
        hive_template.governance if hive_template else {},
        governance_overrides or {},
    )
    effective_hive_id = hive_id or (hive_template.template_id if hive_template else "")
    effective_owner_id = owner_id or role_template.owner_id or (hive_template.owner_id if hive_template else "")
    skill_bundle = _unique_extend(
        list(prototype_template.skill_bundle),
        list(role_template.skill_bundle),
    )
    tool_bundle = _unique_extend(
        list(prototype_template.tool_bundle),
        list(role_template.tool_bundle),
    )
    memory_mounts = _unique_extend(
        list(prototype_template.memory_mounts),
        list(role_template.memory_mounts),
        list(hive_template.shared_memory_mounts) if hive_template else [],
    )
    identity_profile = _merge_dicts(
        {
            "prototype_id": prototype_template.template_id,
            "role_template_id": role_template.template_id,
            "role_id": role_template.role_id,
            "hive_template_id": hive_template.template_id if hive_template else "",
            "owner_id": effective_owner_id,
            "primary_archetype": role_template.primary_archetype or prototype_template.primary_archetype,
            "secondary_archetypes": _unique_extend(
                list(prototype_template.secondary_archetypes),
                list(role_template.secondary_archetypes),
            ),
        },
        dict(role_template.identity_profile),
    )
    persona_profile = _merge_dicts(
        {
            "primary_archetype": role_template.primary_archetype or prototype_template.primary_archetype,
            "secondary_archetypes": _unique_extend(
                list(prototype_template.secondary_archetypes),
                list(role_template.secondary_archetypes),
            ),
        },
        dict(role_template.persona_profile),
    )
    governance_scope = str(
        governance.get("scope")
        or (hive_template.template_id if hive_template else "")
        or effective_hive_id
    )
    sovereignty_level = str(
        role_template.identity_profile.get("sovereignty_level", "")
        or role_template.governance.get("sovereignty_level", "")
        or (hive_template.governance.get("sovereignty_level", "") if hive_template else "")
        or governance.get("sovereignty_level", "")
    )
    if not governance.get("scope") and governance_scope:
        governance = dict(governance)
        governance["scope"] = governance_scope
    governance = dict(governance)
    governance["sovereignty_level"] = sovereignty_level
    identity_profile = dict(identity_profile)
    identity_profile["sovereignty_level"] = sovereignty_level

    return NodeAssemblySpec(
        role_id=role_template.role_id,
        template_id=role_template.template_id,
        template_version=role_template.version,
        created_by=created_by,
        owner_id=effective_owner_id,
        parent_node_id=parent_node_id,
        hive_id=effective_hive_id,
        sovereignty_level=sovereignty_level,
        identity_profile=identity_profile,
        persona_profile=persona_profile,
        skill_bundle=skill_bundle,
        tool_bundle=tool_bundle,
        memory_mounts=memory_mounts,
        governance=governance,
    )


def _seed_default_library() -> TemplateLibrary:
    """Seed the default template library with the first hive templates."""
    library = TemplateLibrary()

    library.register_prototype(
        PrototypeTemplate(
            template_id="sovereign_v1",
            primary_archetype="sovereign",
            secondary_archetypes=["governor"],
            description="Root sovereignty and authorization archetype.",
            skill_bundle=["authorize", "adjudicate", "delegate"],
            tool_bundle=["audit", "policy_console"],
            memory_mounts=["root/sovereign"],
            governance={"risk_tier": "critical", "sovereignty_level": "root"},
        )
    )
    library.register_prototype(
        PrototypeTemplate(
            template_id="proxy_v1",
            primary_archetype="proxy",
            secondary_archetypes=["coordinator"],
            description="Delegated execution archetype.",
            skill_bundle=["plan", "execute", "report"],
            tool_bundle=["calendar", "mail", "tasks"],
            memory_mounts=["shared/proxy"],
            governance={"risk_tier": "high", "sovereignty_level": "delegated"},
        )
    )
    library.register_prototype(
        PrototypeTemplate(
            template_id="coordinator_v1",
            primary_archetype="coordinator",
            secondary_archetypes=["governor"],
            description="Task routing and cross-node coordination archetype.",
            skill_bundle=["route", "triage", "schedule"],
            tool_bundle=["task_board", "calendar"],
            memory_mounts=["shared/coordinator"],
            governance={"risk_tier": "moderate", "sovereignty_level": "delegated"},
        )
    )
    library.register_prototype(
        PrototypeTemplate(
            template_id="specialist_v1",
            primary_archetype="specialist",
            secondary_archetypes=["proxy"],
            description="Domain specialist archetype.",
            skill_bundle=["analyze", "research", "compose"],
            tool_bundle=["search", "docs"],
            memory_mounts=["shared/specialist"],
            governance={"risk_tier": "moderate", "sovereignty_level": "domain"},
        )
    )
    library.register_prototype(
        PrototypeTemplate(
            template_id="governor_v1",
            primary_archetype="governor",
            secondary_archetypes=["sovereign"],
            description="Audit, enforcement, and boundary archetype.",
            skill_bundle=["audit", "enforce", "escalate"],
            tool_bundle=["audit", "policy_console"],
            memory_mounts=["shared/governor"],
            governance={"risk_tier": "high", "sovereignty_level": "governed"},
        )
    )
    library.register_prototype(
        PrototypeTemplate(
            template_id="evolver_v1",
            primary_archetype="evolver",
            secondary_archetypes=["governor"],
            description="Differentiation, upgrade, and retirement archetype.",
            skill_bundle=["spawn", "mutate", "retire", "distill"],
            tool_bundle=["template_registry", "audit"],
            memory_mounts=["shared/evolver"],
            governance={"risk_tier": "critical", "sovereignty_level": "evolutionary"},
        )
    )

    library.register_role(
        RoleTemplate(
            template_id="digital_twin_v1",
            role_id="digital_twin",
            prototype_id="proxy_v1",
            owner_id="",
            description="Your limited proxy self with delegated execution authority.",
            primary_archetype="proxy",
            secondary_archetypes=["sovereign"],
            identity_profile={
                "decision_style": "delegated",
                "control_plane": "cockpit",
                "escalation_target": "root",
            },
            persona_profile={
                "tone": "constrained",
                "strategy": "risk-aware",
            },
            skill_bundle=["decision_synthesis", "delegated_action"],
            tool_bundle=["mail_inbox", "calendar_events", "tasks_list"],
            memory_mounts=["personal/root", "personal/history"],
            governance={
                "risk_tier": "high",
                "sovereignty_level": "delegated",
                "control_plane": "cockpit",
                "status": "ACTIVE",
            },
            spawn_policy={"allow_spawn": False},
            mutation_policy={"allow_mutation": False},
        )
    )
    library.register_role(
        RoleTemplate(
            template_id="digital_steward_v1",
            role_id="digital_steward",
            prototype_id="coordinator_v1",
            owner_id="",
            description="Household middle layer coordinator and steward.",
            primary_archetype="coordinator",
            secondary_archetypes=["governor"],
            identity_profile={
                "decision_style": "coordinated",
                "control_plane": "household",
                "escalation_target": "root",
            },
            persona_profile={
                "tone": "steady",
                "strategy": "family-first",
            },
            skill_bundle=["resource_routing", "household_coordination"],
            tool_bundle=["home_calendar", "tasks", "shared_docs"],
            memory_mounts=["family/shared", "family/rules"],
            governance={
                "risk_tier": "medium",
                "sovereignty_level": "family",
                "control_plane": "household",
                "status": "ACTIVE",
            },
            spawn_policy={"allow_spawn": True},
            mutation_policy={"allow_mutation": True, "scope": "hive"},
        )
    )
    library.register_role(
        RoleTemplate(
            template_id="work_assistant_v1",
            role_id="work_assistant",
            prototype_id="specialist_v1",
            owner_id="",
            description="Work execution and research assistant.",
            primary_archetype="specialist",
            secondary_archetypes=["coordinator"],
            identity_profile={
                "decision_style": "task-oriented",
                "control_plane": "work",
                "escalation_target": "root",
            },
            persona_profile={
                "tone": "concise",
                "strategy": "delivery-first",
            },
            skill_bundle=["project_planning", "research", "writing"],
            tool_bundle=["search", "docs", "code"],
            memory_mounts=["work/shared", "work/project"],
            governance={
                "risk_tier": "medium",
                "sovereignty_level": "domain",
                "control_plane": "work",
                "status": "ACTIVE",
            },
            spawn_policy={"allow_spawn": True},
            mutation_policy={"allow_mutation": True, "scope": "domain"},
        )
    )
    library.register_role(
        RoleTemplate(
            template_id="family_health_assistant_v1",
            role_id="family_health_assistant",
            prototype_id="specialist_v1",
            owner_id="",
            description="Conservative family health assistant with escalation-first rules.",
            primary_archetype="specialist",
            secondary_archetypes=["governor"],
            identity_profile={
                "decision_style": "conservative",
                "control_plane": "health",
                "escalation_target": "root",
            },
            persona_profile={
                "tone": "careful",
                "strategy": "risk-first",
            },
            skill_bundle=["triage", "record_tracking", "reminder_management"],
            tool_bundle=["health_records", "calendar", "docs"],
            memory_mounts=["family/health", "family/consent"],
            governance={
                "risk_tier": "high",
                "sovereignty_level": "family",
                "control_plane": "health",
                "status": "ACTIVE",
            },
            spawn_policy={"allow_spawn": False},
            mutation_policy={"allow_mutation": True, "scope": "medical"},
        )
    )
    library.register_role(
        RoleTemplate(
            template_id="queen_system_v1",
            role_id="queen_system",
            prototype_id="evolver_v1",
            owner_id="",
            description="Hive evolution and differentiation control plane.",
            primary_archetype="evolver",
            secondary_archetypes=["governor"],
            identity_profile={
                "decision_style": "systemic",
                "control_plane": "queen",
                "escalation_target": "root",
            },
            persona_profile={
                "tone": "calm",
                "strategy": "evolution-first",
            },
            skill_bundle=["spawn", "upgrade", "retire", "distill"],
            tool_bundle=["template_registry", "audit", "lineage"],
            memory_mounts=["hive/lineage", "hive/templates"],
            governance={
                "risk_tier": "critical",
                "sovereignty_level": "queen",
                "control_plane": "queen",
                "status": "ACTIVE",
            },
            spawn_policy={"allow_spawn": True, "max_depth": 3},
            mutation_policy={"allow_mutation": True, "scope": "hive"},
        )
    )
    library.register_role(
        RoleTemplate(
            template_id="reserved_historian_v1",
            role_id="reserved_historian",
            prototype_id="governor_v1",
            owner_id="",
            description="Chronicle, lineage, and decision-record assistant.",
            primary_archetype="governor",
            secondary_archetypes=["specialist"],
            identity_profile={
                "decision_style": "observant",
                "control_plane": "history",
                "escalation_target": "root",
            },
            persona_profile={
                "tone": "steady",
                "strategy": "memory-first",
            },
            skill_bundle=["chronicle", "archive", "synthesize"],
            tool_bundle=["docs", "archive", "timeline"],
            memory_mounts=["history/chronicle", "history/lineage"],
            governance={
                "risk_tier": "medium",
                "sovereignty_level": "governed",
                "control_plane": "history",
                "status": "ACTIVE",
            },
            spawn_policy={"allow_spawn": True},
            mutation_policy={"allow_mutation": True, "scope": "history"},
        )
    )

    library.register_hive(
        HiveTemplate(
            template_id="personal_hive_v1",
            description="A single principal's private hive.",
            default_role_templates=[
                "digital_twin_v1",
                "work_assistant_v1",
                "reserved_historian_v1",
            ],
            shared_memory_mounts=["personal/shared"],
            governance={"sovereignty_level": "personal", "scope": "personal"},
            spawn_policy={"allow_member_spawn": False},
            mutation_policy={"allow_mutation": True, "scope": "personal"},
        )
    )
    library.register_hive(
        HiveTemplate(
            template_id="family_hive_v1",
            description="A family-level hive with shared stewardship and health oversight.",
            default_role_templates=[
                "digital_steward_v1",
                "family_health_assistant_v1",
                "queen_system_v1",
            ],
            shared_memory_mounts=["family/shared", "family/governance"],
            governance={"sovereignty_level": "family", "scope": "family"},
            spawn_policy={"allow_member_spawn": True},
            mutation_policy={"allow_mutation": True, "scope": "family"},
        )
    )
    library.register_hive(
        HiveTemplate(
            template_id="member_hive_v1",
            description="A family member's personal sub-hive.",
            default_role_templates=["digital_twin_v1", "family_health_assistant_v1"],
            shared_memory_mounts=["member/shared"],
            governance={"sovereignty_level": "member", "scope": "member"},
            spawn_policy={"allow_member_spawn": False},
            mutation_policy={"allow_mutation": True, "scope": "member"},
        )
    )
    library.register_hive(
        HiveTemplate(
            template_id="work_hive_v1",
            description="A work-oriented hive for project execution and research.",
            default_role_templates=[
                "work_assistant_v1",
                "digital_twin_v1",
                "queen_system_v1",
            ],
            shared_memory_mounts=["work/shared", "work/governance"],
            governance={"sovereignty_level": "work", "scope": "work"},
            spawn_policy={"allow_member_spawn": True},
            mutation_policy={"allow_mutation": True, "scope": "work"},
        )
    )

    return library


_DEFAULT_LIBRARY = _seed_default_library()


def get_default_template_library() -> TemplateLibrary:
    """Return the default in-memory template library."""
    return _DEFAULT_LIBRARY
