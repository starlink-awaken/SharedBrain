import os
import yaml
import json
import re
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any


class SSOTGenerator:
    def __init__(self, root_dir: str = "/Volumes/Model/Workspace/SharedBrain"):
        self.root_dir = Path(root_dir)
        self.marker = "<!-- AUTO-GENERATED: DO NOT EDIT -->"
        self.matrix_path = self.root_dir / "08-infrastructure/02-systems/matrix/matrix_data.json"
        self.ignored_dirs = {
            "node_modules", ".venv", "venv", "__pycache__", ".git", ".idea", ".vscode",
            ".pytest_cache", ".ruff_cache", ".agent", ".gemini", ".serena", ".sisyphus",
            ".smart-env", ".synapse", "99-backup", "Archive", "backups", "11-backups", "02-archive"
        }

    def run(self):
        all_layermaps = []
        for root, dirs, files in os.walk(self.root_dir):
            # Prune ignored directories
            dirs[:] = [d for d in dirs if d not in self.ignored_dirs and not d.startswith(".")]
            if ".layermap.yaml" in files:
                all_layermaps.append(Path(root) / ".layermap.yaml")

        # Sort by depth to process parents before children if needed
        all_layermaps.sort(key=lambda x: len(x.parts))

        print(f"Found {len(all_layermaps)} layermap files.")

        system_data = []
        for lm_path in all_layermaps:
            data = self._process_dir(lm_path.parent)
            if data:
                system_data.append(data)

        self._update_matrix(system_data)
        self._generate_total_agents_md(system_data)
        self._update_mkdocs_nav(system_data)
        print("SSOT Convergence complete.")

    def _get_frontmatter(
        self,
        title: str,
        layer: str,
        owner: str = "@Prime",
        authority: str = "README.md",
        type_str: str = "Knowledge",
        status: str = "ACTIVE",
        version: str = "1.0.0",
        maturity: int = 0
    ) -> str:
        """Standard YAML frontmatter generator."""
        now = datetime.now().strftime("%Y-%m-%d")
        # Normalize layer string (ensure L prefix)
        if layer and not str(layer).startswith("L"):
            layer = f"L{layer}"
            
        return f"""---
Type: {type_str}
Status: {status}
Version: {version}
Owner: '{owner}'
Authority: {authority}
Created: '{now}'
Updated: '{now}'
Layer: {layer}
Maturity: {maturity}
Constraint: REQUIRED
---

"""

    def _update_mkdocs_nav(self, system_data):
        mkdocs_path = self.root_dir / "mkdocs.yml"
        if not mkdocs_path.exists():
            return

        with open(mkdocs_path, "r") as f:
            lines = f.readlines()

        new_lines = []
        in_nav = False

        for line in lines:
            if line.strip().startswith("nav:"):
                in_nav = True
                new_lines.append(line)
                continue
            if in_nav and line.strip().startswith("plugins:"):
                sorted_pillars = sorted(
                    [d for d in system_data if d["pillar"] > 0], key=lambda x: x["pillar"]
                )
                seen_pillars = set()
                for p in sorted_pillars:
                    if p["pillar"] in seen_pillars:
                        continue
                    seen_pillars.add(p["pillar"])

                    rel_path = f"{p['rel_path']}/INDEX.md"
                    new_lines.append(f"    - {p['id'].replace('-', ' ').title()}: {rel_path}\n")
                in_nav = False
                new_lines.append(line)
                continue
            if not in_nav:
                new_lines.append(line)

        with open(mkdocs_path, "w") as f:
            f.writelines(new_lines)

    def _generate_total_agents_md(self, system_data):
        total_ag_path = self.root_dir / "AGENTS.md"

        frontmatter = self._get_frontmatter(
            title="SharedBrain Matrix Overview",
            layer="L4",
            authority="02-heaven/05-fabrication/architecture.md",
            type_str="Matrix",
            maturity=100
        )

        content = frontmatter
        content += f"{self.marker}\n# 🕸️ SharedBrain Matrix Overview\n\n"
        content += "## System Pillars\n\n"
        content += "| Pillar | Layer | Maturity | Status | Purpose |\n"
        content += "| :--- | :--- | :--- | :--- | :--- |\n"

        # Only include top-level pillars (direct children of root)
        top_level_pillars = [
            d for d in system_data 
            if Path(d["rel_path"]).parent == Path(".") and d["pillar"] >= 0
        ]
        
        sorted_data = sorted(top_level_pillars, key=lambda x: x["pillar"])
        for node in sorted_data:
            link = f"[{node['name']}](./{node['rel_path']}/INDEX.md)"
            content += f"| {node['pillar']:02d} | L{node['layer']} | {node['maturity']}% | {node['status']} | {link} |\n"

        content += "\n## Pillar Roles\n"
        content += "- **00-02 (Foundation)**: Intent, Reason, and Law.\n"
        content += "- **03-04 (Control)**: Strategy and Governance.\n"
        content += "- **05-06 (Action)**: Actors and Active Context.\n"
        content += "- **07-10 (Persistence)**: Memory, Systems, Output, and Support.\n"

        with open(total_ag_path, "w") as f:
            f.write(content)

    def _process_dir(self, dir_path: Path):
        lm_file = dir_path / ".layermap.yaml"
        if not lm_file.exists():
            return None

        with open(lm_file, "r") as f:
            config = yaml.safe_load(f)

        if not config or "semantic_index" not in config:
            return None

        self._generate_index(dir_path, config)
        self._generate_agents(dir_path, config)

        # Handle both 'Layer' and 'layer'
        layer_val = config.get("Layer", config.get("layer", "L3"))
        layer_num = 3
        if isinstance(layer_val, str) and "L" in layer_val:
            match = re.search(r"L([-0-9]+)", layer_val)
            if match:
                layer_num = int(match.group(1))
        elif isinstance(layer_val, (int, float)):
            layer_num = int(layer_val)

        return {
            "id": config.get("SemanticLayer", config.get("semantic_layer", dir_path.name)),
            "rel_path": str(dir_path.relative_to(self.root_dir)),
            "pillar": int(dir_path.name.split("-")[0])
            if "-" in dir_path.name and dir_path.name.split("-")[0].isdigit()
            else 0,
            "layer": layer_num,
            "name": config.get("semantic_index", {}).get("purpose", dir_path.name),
            "maturity": config.get("semantic_index", {}).get("maturity", 0),
            "status": config.get("semantic_index", {}).get("status", "ACTIVE"),
        }

    def _generate_index(self, dir_path: Path, config: Dict):
        idx_path = dir_path / "INDEX.md"
        si = config.get("semantic_index", {})

        rel_to_root = dir_path.relative_to(self.root_dir)
        authority = "README.md"
        if len(rel_to_root.parts) > 0:
            parent_dir = rel_to_root.parent
            if parent_dir == Path("."):
                authority = "README.md"
            else:
                # Find nearest INDEX.md in parent chain
                check_dir = dir_path.parent
                while check_dir != self.root_dir:
                    if (check_dir / "INDEX.md").exists():
                        authority = str((check_dir / "INDEX.md").relative_to(self.root_dir))
                        break
                    check_dir = check_dir.parent

        frontmatter = self._get_frontmatter(
            title=f"{config.get('SemanticLayer', config.get('semantic_layer', dir_path.name))} — Index",
            layer=config.get("Layer", config.get("layer", "L4")),
            authority=authority,
            status=si.get("status", "ACTIVE"),
            maturity=si.get("maturity", 0)
        )

        content = frontmatter
        content += f"{self.marker}\n# {config.get('SemanticLayer', config.get('semantic_layer', dir_path.name))} — Index\n\n"
        content += f"## OVERVIEW\n{si.get('purpose', 'N/A')}\n\n"
        content += f"{si.get('description', '')}\n\n"

        if "child_dirs" in si:
            content += "## STRUCTURE\n"
            for d in si["child_dirs"]:
                # Standardize link naming: kebab-case
                link_name = d.lower().replace("_", "-")
                child_idx = dir_path / d / "INDEX.md"
                if child_idx.exists():
                    content += f"- [**{d}/**](./{link_name}/INDEX.md)\n"
                else:
                    content += f"- [**{d}/**](./{link_name}/)\n"
            content += "\n"

        with open(idx_path, "w") as f:
            f.write(content)

    def _generate_agents(self, dir_path: Path, config: Dict):
        ag_path = dir_path / "AGENTS.md"
        si = config.get("semantic_index", {})

        rel_to_root = dir_path.relative_to(self.root_dir)
        authority = f"{rel_to_root}/INDEX.md"

        frontmatter = self._get_frontmatter(
            title=f"🕸️ {config.get('SemanticLayer', config.get('semantic_layer', dir_path.name))}",
            layer=config.get("Layer", config.get("layer", "L4")),
            authority=authority,
            type_str="AgentMap",
            status=si.get("status", "ACTIVE"),
            maturity=si.get("maturity", 0)
        )

        content = frontmatter
        content += f"{self.marker}\n# 🕸️ {config.get('SemanticLayer', config.get('semantic_layer', dir_path.name))}\n\n"
        content += f"| Layer | {config.get('Layer', config.get('layer', 'N/A'))} |\n"
        content += f"| Maturity | {si.get('maturity', 0)}% |\n\n"
        content += f"**Purpose**: {si.get('purpose', 'N/A')}\n"

        with open(ag_path, "w") as f:
            f.write(content)

    def _update_matrix(self, system_data):
        if not self.matrix_path.exists():
            return

        with open(self.matrix_path, "r") as f:
            matrix = json.load(f)

        existing_ids = {n["id"] for n in matrix["nodes"]}
        for node_data in system_data:
            # Create a clean version for matrix without internal rel_path
            matrix_node = node_data.copy()
            rel_path = matrix_node.pop("rel_path", None)

            if matrix_node["id"] in existing_ids:
                for n in matrix["nodes"]:
                    if n["id"] == matrix_node["id"]:
                        n.update(matrix_node)
            else:
                matrix["nodes"].append(matrix_node)

        with open(self.matrix_path, "w") as f:
            json.dump(matrix, f, indent=2)


if __name__ == "__main__":
    SSOTGenerator().run()
