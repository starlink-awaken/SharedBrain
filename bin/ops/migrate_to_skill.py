"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: Ops
Summary: 'Auto-converter for migrating legacy Python tools to the .skill format.'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Migrate To Skill ≡ Module
# 内涵 ≝ {Migrate, To, Skill}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, MigrateToSkill)}
# 功能 ⊢ {Migrate_To, To_Skill, Skill_Init}
# =============================================================================


import argparse
import inspect
import json
import os
from pathlib import Path


def migrate_file(file_path: str, output_dir: str):
    p = Path(file_path)
    if not p.exists():
        print(f"Error: {file_path} not found")
        return

    # Load module dynamically to inspect it
    module_name = p.stem
    try:
        # Import directly from file path
        import importlib.util
        spec = importlib.util.spec_from_file_location(module_name, file_path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    except Exception as e:  # noqa: BLE001
        print(f"Error loading {file_path}: {e}")
        return

    # 1. Extract metadata
    skill_id = module_name.lower().replace("_", "-")
    skill_name = module_name.replace("_", " ").title()

    # 2. Extract Docstring for Prompt
    doc = inspect.getdoc(module) or f"Auto-migrated skill for {skill_name}"

    # 3. Extract Tools (looking for 'run' function)
    tools = []
    if hasattr(module, "run"):
        func = module.run
        sig = inspect.signature(func)
        params = {
            "type": "object",
            "properties": {},
            "required": []
        }
        for name, param in sig.parameters.items():
            params["properties"][name] = {"type": "string", "description": f"Parameter {name}"}
            if param.default is inspect.Parameter.empty:
                params["required"].append(name)

        tools.append({
            "name": module_name,
            "description": inspect.getdoc(func) or f"Action for {skill_name}",
            "parameters": params
        })

    # 4. Generate Markdown
    content = f"""---
id: {skill_id}
name: {skill_name}
version: 1.0.0
origin: legacy-migration
---
# System Prompt
{doc}

# Tools
{json.dumps(tools[0] if len(tools) == 1 else tools, indent=2)}
"""

    out_p = Path(output_dir) / f"{module_name}.skill"
    out_p.write_text(content, encoding="utf-8")
    print(f"✅ Migrated {file_path} -> {out_p}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("file", help="Python file to migrate")
    parser.add_argument("--output", default="skills", help="Output directory")
    args = parser.parse_args()

    os.makedirs(args.output, exist_ok=True)
    migrate_file(args.file, args.output)
