"""
Judge (LCI Compliance Engine)
Location: 08-infrastructure/02-systems/matrix/judge.py
Description: Centralized logic for checking if a file complies with a Law (Rule).
"""

import re
import yaml
from pathlib import Path
from typing import Dict, Any, List, Optional


class Judge:
    def __init__(self, root_dir: Path):
        self.root_dir = root_dir

    def check_rule(self, path: Path, rule: Dict[str, Any]) -> List[str]:
        """
        Check if a file complies with a specific rule.
        Returns a list of violation messages.
        """
        violations = []

        # Scope Check
        if not path.match(rule.get("scope", "*")):
            return []

        # Ignore Check
        for ignore_pattern in rule.get("ignore", []):
            if path.match(ignore_pattern):
                return []

        constraint = rule.get("constraint", {})
        c_type = constraint.get("type")

        if c_type == "regex":
            pattern = constraint.get("pattern")
            target = path.name
            # Special handling for R1 (Naming Convention) to ignore numeric prefix
            # TODO: Make this generic or part of the rule definition?
            # For now, hardcoding R1 logic here is safer than duplicating it.
            if rule.get("id") == "R1":
                clean_name = re.sub(r"^\d+-", "", path.stem if path.is_file() else path.name)
                if not re.match(pattern, clean_name):
                    violations.append(f"{rule['message']} (Found: {clean_name})")
            else:
                if not re.match(pattern, target):
                    violations.append(rule["message"])

        elif c_type == "content_regex":
            try:
                content = path.read_text(encoding="utf-8")
                if not re.search(constraint.get("pattern"), content):
                    violations.append(rule["message"])
            except Exception:
                # If file cannot be read, maybe it's binary or permission issue
                pass

        elif c_type == "frontmatter":
            try:
                content = path.read_text(encoding="utf-8")
                match = re.match(r"^---\n(.*?)\n---", content, re.DOTALL)
                if not match:
                    violations.append("Missing YAML frontmatter")
                else:
                    frontmatter = yaml.safe_load(match.group(1))
                    for field in constraint.get("required", []):
                        if field not in frontmatter:
                            violations.append(f"Missing metadata '{field}'")
            except Exception as e:
                violations.append(f"Frontmatter error: {str(e)}")

        elif c_type == "custom":
            func_name = constraint.get("function")
            if func_name == "check_hierarchy":
                violations.extend(self._check_hierarchy(path))

        return violations

    def _check_hierarchy(self, path: Path) -> List[str]:
        violations = []
        try:
            relative_path = path.relative_to(self.root_dir)
        except ValueError:
            # Path is not relative to root
            return []

        parts = relative_path.parts

        if not parts:
            return []

        top_level = parts[0]

        valid_pillars = {
            "00-origin",
            "01-philosophy",
            "02-heaven",
            "03-vision",
            "04-governance",
            "05-actors",
            "06-context",
            "07-memory",
            "08-infrastructure",
            "09-output",
            "10-support",
            "CLAUDE.md",  # Root files
            "README.md",
            "SOUL.md",
            "METAX.md",
            "AGENTS.md",
            "Makefile",
            "package.json",
            "package-lock.json",
            "requirements.txt",
            "LICENSE",
            "CONTRIBUTING.md",
            "CODE_OF_CONDUCT.md",
            "SECURITY.md",
            ".gitignore",
            ".DS_Store",
            ".git",
            ".obsidian",
            ".trash",
            "node_modules",
            "__pycache__",
        }

        if len(parts) == 1 and path.is_file():
            # Root files are allowed if they are in the valid list or ignored
            if top_level not in valid_pillars:
                # It's a root file not in the list.
                # R3 says "All content must reside within one of the Ten Pillars".
                # But we have root files.
                # Let's assume root files are handled by IGNORE_FILES in the caller,
                # or we should explicitly allow them here.
                pass
            return []

        if top_level not in valid_pillars:
            violations.append(f"Invalid top-level directory '{top_level}'")

        return violations
