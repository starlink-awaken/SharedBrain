from __future__ import annotations

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L3
Summary: 'QueenSystem: Template-driven hive spawn façade and lineage bridge.'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Queen System ≡ Module
# 内涵 ≝ {Queen, System}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, QueenSystem)}
# 功能 ⊢ {Queen_System, Init_Queen, Validate_System}
# =============================================================================



import logging
from dataclasses import dataclass
from typing import Any

from nucleus.Z_Spore.interfaces.lineage_governance import LineageRecord
from nucleus.Z_Spore.interfaces.node_assembly import NodeAssemblySpec
from nucleus.Z_Spore.interfaces.template_contracts import (
    HiveTemplate,
    PrototypeTemplate,
    RoleTemplate,
    TemplateLibrary,
    assemble_node_from_templates,
    get_default_template_library,
)

_log = logging.getLogger(__name__)


@dataclass(slots=True)
class QueenSpawnResult:
    """Materialized output of a queen-driven template spawn."""

    node_id: str
    role_template_id: str
    hive_template_id: str
    assembly: NodeAssemblySpec
    lineage: LineageRecord
    role_template: RoleTemplate
    prototype_template: PrototypeTemplate
    hive_template: HiveTemplate | None = None

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-serialisable mapping."""
        return {
            "node_id": self.node_id,
            "role_template_id": self.role_template_id,
            "hive_template_id": self.hive_template_id,
            "assembly": {
                "role_id": self.assembly.role_id,
                "template_id": self.assembly.template_id,
                "template_version": self.assembly.template_version,
                "created_by": self.assembly.created_by,
                "owner_id": self.assembly.owner_id,
                "parent_node_id": self.assembly.parent_node_id,
                "hive_id": self.assembly.hive_id,
                "sovereignty_level": self.assembly.sovereignty_level,
            },
            "lineage": self.lineage.to_dict(),
            "role_template": self.role_template.to_dict(),
            "prototype_template": self.prototype_template.to_dict(),
            "hive_template": self.hive_template.to_dict() if self.hive_template else None,
        }


class QueenSystem:
    """Template-driven queen façade for spawning nodes and hives."""

    def __init__(self, template_library: TemplateLibrary | None = None) -> None:
        self._library = template_library or get_default_template_library()

    def get_template_library(self) -> TemplateLibrary:
        """Return the underlying template library."""
        return self._library

    def spawn_role(
        self,
        role_template_id: str,
        *,
        created_by: str,
        hive_template_id: str = "",
        hive_id: str = "",
        parent_node_id: str = "",
        owner_id: str = "",
        node_id: str = "",
        governance_overrides: dict[str, Any] | None = None,
    ) -> QueenSpawnResult:
        """Materialize a concrete node from a role template."""
        role_template = self._library.get_role(role_template_id)
        if role_template is None:
            raise KeyError(f"Role template '{role_template_id}' not found")

        prototype_template = self._library.get_prototype(role_template.prototype_id)
        if prototype_template is None:
            raise KeyError(
                f"Prototype template '{role_template.prototype_id}' not found"
            )

        hive_template = self._library.get_hive(hive_template_id or role_template.hive_template_id)
        effective_hive_id = hive_id or (hive_template.template_id if hive_template else "")
        effective_owner_id = owner_id or role_template.owner_id or (hive_template.owner_id if hive_template else "")
        effective_parent_node_id = parent_node_id or effective_hive_id
        concrete_node_id = node_id or self._derive_node_id(
            role_template_id=role_template.template_id,
            hive_id=effective_hive_id,
            created_by=created_by,
        )

        assembly = assemble_node_from_templates(
            role_template,
            prototype_template=prototype_template,
            hive_template=hive_template,
            created_by=created_by,
            parent_node_id=effective_parent_node_id,
            hive_id=effective_hive_id,
            owner_id=effective_owner_id,
            governance_overrides=governance_overrides,
        )
        lineage = assembly.instantiate_lineage(concrete_node_id)
        _log.info(
            "[QueenSystem] Spawned node %s from role template %s in hive %s",
            concrete_node_id,
            role_template.template_id,
            effective_hive_id or "<root>",
        )
        return QueenSpawnResult(
            node_id=concrete_node_id,
            role_template_id=role_template.template_id,
            hive_template_id=hive_template.template_id if hive_template else "",
            assembly=assembly,
            lineage=lineage,
            role_template=role_template,
            prototype_template=prototype_template,
            hive_template=hive_template,
        )

    def spawn_hive(
        self,
        hive_template_id: str,
        *,
        created_by: str,
        hive_id: str = "",
        parent_node_id: str = "",
        owner_id: str = "",
        governance_overrides: dict[str, Any] | None = None,
    ) -> list[QueenSpawnResult]:
        """Materialize the default role set for a hive template."""
        hive_template = self._library.get_hive(hive_template_id)
        if hive_template is None:
            raise KeyError(f"Hive template '{hive_template_id}' not found")

        results: list[QueenSpawnResult] = []
        for index, role_template_id in enumerate(hive_template.default_role_templates):
            result = self.spawn_role(
                role_template_id,
                created_by=created_by,
                hive_template_id=hive_template.template_id,
                hive_id=hive_id or hive_template.template_id,
                parent_node_id=parent_node_id or f"{hive_template.template_id}:root",
                owner_id=owner_id or hive_template.owner_id,
                node_id=self._derive_node_id(
                    role_template_id=role_template_id,
                    hive_id=hive_id or hive_template.template_id,
                    created_by=created_by,
                    salt=str(index),
                ),
                governance_overrides=governance_overrides,
            )
            results.append(result)
        return results

    def describe_hive_template(self, hive_template_id: str) -> dict[str, Any]:
        """Return a normalized description of a hive template."""
        hive_template = self._library.get_hive(hive_template_id)
        if hive_template is None:
            raise KeyError(f"Hive template '{hive_template_id}' not found")
        return hive_template.to_dict()

    def describe_hive_linkage(
        self,
        personal_hive_template_id: str = "personal_hive_v1",
        family_hive_template_id: str = "family_hive_v1",
    ) -> dict[str, Any]:
        """Return a normalized linkage view between personal and family hives."""
        personal_hive = self.describe_hive_template(personal_hive_template_id)
        family_hive = self.describe_hive_template(family_hive_template_id)

        personal_roles = list(personal_hive.get("default_role_templates", []))
        family_roles = list(family_hive.get("default_role_templates", []))
        shared_roles = sorted(set(personal_roles) & set(family_roles))

        personal_mounts = list(personal_hive.get("shared_memory_mounts", []))
        family_mounts = list(family_hive.get("shared_memory_mounts", []))
        shared_mounts = sorted(set(personal_mounts) & set(family_mounts))

        def bridge_role(template_id: str, side: str, purpose: str) -> dict[str, Any]:
            role_template = self._library.get_role(template_id)
            if role_template is None:
                raise KeyError(f"Role template '{template_id}' not found")

            return {
                "side": side,
                "purpose": purpose,
                "template_id": role_template.template_id,
                "role_id": role_template.role_id,
                "description": role_template.description,
                "control_plane": str(role_template.governance.get("control_plane", "")),
                "sovereignty_level": str(
                    role_template.governance.get("sovereignty_level", "")
                ),
            }

        bridge_roles = [
            bridge_role(
                "digital_twin_v1",
                "personal",
                "identity anchor for the personal hive",
            ),
            bridge_role(
                "reserved_historian_v1",
                "personal",
                "memory and lineage anchor for the personal hive",
            ),
            bridge_role(
                "digital_steward_v1",
                "family",
                "shared governance bridge for the family hub",
            ),
            bridge_role(
                "family_health_assistant_v1",
                "family",
                "health and care boundary bridge for the family hub",
            ),
            bridge_role(
                "queen_system_v1",
                "family",
                "orchestration bridge for the family hub",
            ),
        ]

        return {
            "summary": {
                "personal_hive_template_id": personal_hive_template_id,
                "family_hive_template_id": family_hive_template_id,
                "personal_default_roles": personal_roles,
                "family_default_roles": family_roles,
                "shared_default_roles": shared_roles,
                "personal_shared_memory_mounts": personal_mounts,
                "family_shared_memory_mounts": family_mounts,
                "shared_memory_mounts": shared_mounts,
                "bridge_role_template_ids": [
                    item["template_id"] for item in bridge_roles
                ],
            },
            "personal_hive": personal_hive,
            "family_hive": family_hive,
            "linkage": {
                "bridge_roles": bridge_roles,
                "control_path": [
                    {
                        "from_hive_template_id": personal_hive_template_id,
                        "from_role_template_id": "digital_twin_v1",
                        "to_hive_template_id": family_hive_template_id,
                        "to_role_template_id": "digital_steward_v1",
                        "purpose": "identity_to_governance",
                    },
                    {
                        "from_hive_template_id": personal_hive_template_id,
                        "from_role_template_id": "reserved_historian_v1",
                        "to_hive_template_id": family_hive_template_id,
                        "to_role_template_id": "queen_system_v1",
                        "purpose": "memory_to_lineage",
                    },
                ],
            },
        }

    @staticmethod
    def _derive_node_id(
        *,
        role_template_id: str,
        hive_id: str,
        created_by: str,
        salt: str = "",
    ) -> str:
        """Derive a stable human-readable node identifier."""
        parts = [role_template_id, hive_id or "hive", created_by or "queen"]
        if salt:
            parts.append(salt)
        return ":".join(part.replace(" ", "_") for part in parts if part)
