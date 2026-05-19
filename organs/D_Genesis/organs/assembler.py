from __future__ import annotations

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L3
Constraint: "[!!] ROLE_ASSEMBLER"
Summary: 'D-Genesis Assembler — constructs RoleProfiles from Orthogonal Material Library components.'
Authority: organs/D-Genesis/AGENTS.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Assembler ≡ Module
# 内涵 ≝ {Assembler}
# 外延 ≝ {e | e ∈ D-Genesis ∧ implements(e, Assembler)}
# 功能 ⊢ {Init_Assembler, Execute_Assembler, Validate_Assembler}
# =============================================================================
import logging
import os

_log = logging.getLogger(__name__)

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError:
    BaseMembrane = object  # type: ignore[misc,assignment]


class ConflictMatrixException(Exception):
    pass


class RoleAssembler(BaseMembrane if BaseMembrane is not object else object):
    def __init__(self) -> None:
        if BaseMembrane is not object:
            super().__init__(metadata_path="organs/D-Genesis/organs/assembler.py")
        self.materials_dir = os.path.abspath(
            os.path.join(
                os.path.dirname(__file__),
                "..",
                "..",
                "..",
                "nucleus",
                "Z-Spore",
                "dna",
                "materials",
            )
        )

    def _load_material(self, category: str, component_id: str) -> dict:
        """Loads a specific component from the YAML database."""
        filepath = os.path.join(self.materials_dir, f"{category}.yaml")
        if not os.path.exists(filepath):
            return {}

        import yaml

        with open(filepath) as f:
            data = yaml.safe_load(f)

        mat = data.get(component_id, {})
        if mat:
            mat["id"] = component_id
        return mat

    def assemble_role(self, role_name: str, component_ids: list[str]) -> dict:
        """
        Builds a full Role Profile out of scattered atomic material IDs.
        Enforces Conflict Matrix validation to prevent 'Schizophrenic' Agents.
        """
        _log.info(f"🧬 [Assembler] Stitching DNA for new Role: {role_name} from {component_ids}")

        assembled_profile = {
            "name": role_name,
            "motifs": [],
            "skills": [],
            "mechanisms": [],
            "knowledge": [],
            "constraints": [],
            "required_tools": [],
            "max_budget_eu": 100.0,
            "system_prompt": "",
        }

        all_materials = []

        for cid in component_ids:
            found = False
            mat = None
            if cid.startswith("MT-"):
                mat = self._load_material("motifs", cid)
                if mat:
                    assembled_profile["motifs"].append(mat)
                    found = True
            elif cid.startswith("SK-"):
                mat = self._load_material("skills", cid)
                if mat:
                    assembled_profile["skills"].append(mat)
                    if "required_tools" in mat:
                        assembled_profile["required_tools"].extend(mat["required_tools"])
                    found = True
            elif cid.startswith("PM-"):
                mat = self._load_material("mechanisms", cid)
                if mat:
                    assembled_profile["mechanisms"].append(mat)
                    found = True
            elif cid.startswith("DK-"):
                mat = self._load_material("knowledge", cid)
                if mat:
                    assembled_profile["knowledge"].append(mat)
                    found = True
            elif cid.startswith("BC-"):
                mat = self._load_material("constraints", cid)
                if mat:
                    assembled_profile["constraints"].append(mat)
                    if "max_eu" in mat and mat["max_eu"] < assembled_profile["max_budget_eu"]:
                        assembled_profile["max_budget_eu"] = mat["max_eu"]
                    found = True

            if not found:
                _log.error(
                    f"🛑 [Assembler FATAL] Required component '{cid}' not found in material library!"
                )
                raise ValueError(f"GenesisAssemblyError: Missing required genetic material {cid}")

            if mat:
                all_materials.append(mat)

        # --- Conflict Matrix Validation (Anti-Schizophrenia) ---
        for mat in all_materials:
            if "conflicts_with" in mat:
                conflicts = set(mat["conflicts_with"])
                current_ids = {m["id"] for m in all_materials}
                intersection = conflicts.intersection(current_ids)
                if intersection:
                    _log.error(
                        f"🛑 [Assembler FATAL] Trait Conflict detected! {mat['id']} cannot coexist with {intersection}"
                    )
                    raise ConflictMatrixException(
                        f"Trait Dissonance: {mat['id']} conflicts with {intersection}. Assembly aborted to prevent schizophrenic agent."
                    )

        # Generate the High-Fidelity Prompt for this assembled role
        assembled_profile["system_prompt"] = self._compile_prompt(assembled_profile)
        return assembled_profile

    def _compile_prompt(self, profile: dict) -> str:
        prompt = f"IDENTITY: You are {profile['name']}.\n"

        if profile["motifs"]:
            prompt += "CORE MOTIF: " + " | ".join([m["bias"] for m in profile["motifs"]]) + "\n"

        if profile["skills"]:
            prompt += "SKILLS ENABLED: " + ", ".join([s["name"] for s in profile["skills"]]) + "\n"

        if profile["constraints"]:
            prompt += "STRICT CONSTRAINTS:\n"
            for c in profile["constraints"]:
                prompt += f"- {c['directive']}\n"

        if profile["knowledge"]:
            prompt += "KNOWLEDGE POINTERS (Use MCP to read):\n"
            for k in profile["knowledge"]:
                prompt += f"- {k['name']} -> {k['pointer']}\n"

        return prompt

    def health_check(self) -> dict:
        """Return operational status of this organ."""
        return {
            "organ": "RoleAssembler",
            "status": "ok",
            "materials_dir_exists": os.path.isdir(self.materials_dir),
        }


# Singleton instance
global_assembler = RoleAssembler()
