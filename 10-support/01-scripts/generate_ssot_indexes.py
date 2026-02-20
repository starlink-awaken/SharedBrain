import os
import yaml
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any


class SSOTGenerator:
    def __init__(self, root_dir: str = "."):
        self.root_dir = Path(root_dir)
        self.marker = "<!-- AUTO-GENERATED: DO NOT EDIT -->"
        self.matrix_path = self.root_dir / "08-infrastructure/02-systems/matrix/matrix_data.json"

    def run(self):
        all_layermaps = [p for p in self.root_dir.rglob(".layermap.yaml")]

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

                    pillar_prefix = f"{p['pillar']:02d}"
                    rel_path = f"{p['id']}/INDEX.md"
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
        content = f"{self.marker}\n# 🕸️ SharedBrain Matrix Overview\n\n"
        content += "## System Pillars\n\n"
        content += "| Pillar | Layer | Maturity | Status | Purpose |\n"
        content += "| :--- | :--- | :--- | :--- | :--- |\n"

        sorted_data = sorted(system_data, key=lambda x: x["pillar"])
        for node in sorted_data:
            content += f"| {node['pillar']:02d} | L{node['layer']} | {node['maturity']}% | {node['status']} | {node['name']} |\n"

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

        return {
            "id": config.get("semantic_layer", dir_path.name),
            "pillar": int(dir_path.name.split("-")[0]) if "-" in dir_path.name else 0,
            "layer": int(config.get("layer", "L3")[-1]) if "L" in config.get("layer", "") else 3,
            "name": config.get("semantic_index", {}).get("purpose", dir_path.name),
            "maturity": config.get("semantic_index", {}).get("maturity", 0),
            "status": config.get("semantic_index", {}).get("status", "ACTIVE"),
        }

    def _generate_index(self, dir_path: Path, config: Dict):
        idx_path = dir_path / "INDEX.md"
        si = config.get("semantic_index", {})

        content = f"{self.marker}\n# {config.get('semantic_layer', dir_path.name)} — Index\n\n"
        content += f"## OVERVIEW\n{si.get('purpose', 'N/A')}\n\n"
        content += f"{si.get('description', '')}\n\n"

        if "child_dirs" in si:
            content += "## STRUCTURE\n"
            for d in si["child_dirs"]:
                # Check if INDEX.md exists in child dir or just link to dir
                child_idx = dir_path / d / "INDEX.md"
                if child_idx.exists():
                    content += f"- [**{d}/**](./{d}/INDEX.md)\n"
                else:
                    content += f"- [**{d}/**](./{d}/)\n"
            content += "\n"

        with open(idx_path, "w") as f:
            f.write(content)

    def _generate_agents(self, dir_path: Path, config: Dict):
        ag_path = dir_path / "AGENTS.md"
        si = config.get("semantic_index", {})

        content = f"{self.marker}\n# 🕸️ {config.get('semantic_layer', dir_path.name)}\n\n"
        content += f"| Layer | {config.get('layer', 'N/A')} |\n"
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
            if node_data["id"] in existing_ids:
                for n in matrix["nodes"]:
                    if n["id"] == node_data["id"]:
                        n.update(node_data)
            else:
                matrix["nodes"].append(node_data)

        with open(self.matrix_path, "w") as f:
            json.dump(matrix, f, indent=2)


if __name__ == "__main__":
    SSOTGenerator().run()
