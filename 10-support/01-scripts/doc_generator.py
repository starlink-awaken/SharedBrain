import os
import re
from pathlib import Path

ROOT_DIR = Path(__file__).parent.parent.parent
DOCS_STRUCTURE = {
    "00-origin": "Origin Layer - Genesis & Meta-Vision",
    "01-philosophy": "Philosophy Layer - Meta-Meta Model",
    "02-heaven": "Heaven Layer - Universal Axioms",
    "03-vision": "Vision Layer - Strategy & Roadmap",
    "04-governance": "Governance Layer - RFCs & Standards",
    "05-actors": "Actors Layer - Roles & Agents",
    "06-context": "Context Layer - Projects & Sessions",
    "07-memory": "Memory Layer - Knowledge & State",
    "08-infrastructure": "Infrastructure Layer - Systems Core",
    "09-output": "Output Layer - Reports & Archives",
    "10-support": "Support Layer - Tools & Scripts",
}


def generate_index(dir_path, title, description):
    index_path = dir_path / "INDEX.md"

    # Check if exists and has content
    if index_path.exists():
        with open(index_path, "r") as f:
            content = f.read()
            if len(content.strip()) > 50:  # Assume > 50 chars is valid content
                print(f"Skipping existing {index_path}")
                return

    print(f"Generating {index_path}")

    # Get subdirectories
    subdirs = [d.name for d in dir_path.iterdir() if d.is_dir() and not d.name.startswith(".")]
    subdirs.sort()

    content = f"""<!-- AUTO-GENERATED: DO NOT EDIT -->
# {dir_path.name} — Index

## OVERVIEW
{description}

## STRUCTURE
"""
    for subdir in subdirs:
        content += f"- [{subdir}](./{subdir}/README.md)\n"

        # Create README in subdir if it doesn't exist
        subdir_path = dir_path / subdir
        subdir_readme = subdir_path / "README.md"
        if not subdir_readme.exists():
            create_subdir_readme(subdir_path, subdir)

    with open(index_path, "w") as f:
        f.write(content)


def create_subdir_readme(dir_path, name):
    readme_path = dir_path / "README.md"
    print(f"  Creating {readme_path}")
    content = f"""# {name}

## Description
Auto-generated documentation for {name}.

## Contents
"""
    # List files
    files = [f.name for f in dir_path.iterdir() if f.is_file() and not f.name.startswith(".")]
    files.sort()
    for f in files:
        content += f"- {f}\n"

    with open(readme_path, "w") as f:
        f.write(content)


def main():
    print(f"Root: {ROOT_DIR}")
    for dir_name, description in DOCS_STRUCTURE.items():
        dir_path = ROOT_DIR / dir_name
        if dir_path.exists():
            generate_index(dir_path, description, description)
        else:
            print(f"Warning: {dir_path} does not exist")


if __name__ == "__main__":
    main()
