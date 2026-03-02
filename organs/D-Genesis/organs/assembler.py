"""
D-Genesis: The Assembler
Dynamically constructs RoleProfiles by pulling components from the Orthogonal Material Library.
"""
import logging
import os

import yaml

logger = logging.getLogger("bos.genesis.assembler")


class RoleAssembler:
    def __init__(self):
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

        with open(filepath) as f:
            data = yaml.safe_load(f)

        return data.get(component_id, {})

    def assemble_role(self, role_name: str, component_ids: list[str]) -> dict:
        """
        Builds a full Role Profile out of scattered atomic material IDs.
        Example: ['MT-01', 'SK-12', 'BC-01']
        """
        logger.info(f"🧬 [Assembler] Stitching DNA for new Role: {role_name} from {component_ids}")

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

        for cid in component_ids:
            found = False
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
                        assembled_profile["max_budget_eu"] = mat[
                            "max_eu"
                        ]  # Strongest constraint wins
                    found = True

            if not found:
                logger.error(
                    f"🛑 [Assembler FATAL] Required component '{cid}' not found in material library!"
                )
                raise ValueError(f"GenesisAssemblyError: Missing required genetic material {cid}")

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


# Singleton instance
global_assembler = RoleAssembler()
