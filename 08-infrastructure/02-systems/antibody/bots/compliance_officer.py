"""
Compliance Officer (Antibody Bot)
Location: 08-infrastructure/02-systems/antibody/bots/compliance_officer.py
Description: Enforces Law-Code Isomorphism by fixing violations detected by the Matrix Judge.
"""

import os
import sys
import re
import yaml
from pathlib import Path
from typing import List, Dict, Any

# Add project root to path
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../.."))
sys.path.append(ROOT_DIR)

# Import Matrix components
sys.path.append(os.path.join(ROOT_DIR, "08-infrastructure/02-systems/matrix"))
try:
    from law_parser import LawParser
    from judge import Judge
except ImportError:
    print("Warning: Matrix components not found. ComplianceOfficer disabled.")
    LawParser = None
    Judge = None


class ComplianceOfficer:
    def __init__(self, root_dir: str = ROOT_DIR):
        self.root_dir = Path(root_dir)
        self.parser = LawParser(self.root_dir) if LawParser else None
        self.judge = Judge(self.root_dir) if Judge else None
        self.rules = self.parser.scan_laws() if self.parser else []

    def scan(self) -> List[Dict[str, Any]]:
        """
        Scan for violations and return actionable items.
        """
        if not self.judge:
            return []

        issues = []

        # We only care about R1 and R4 for auto-fixing right now
        target_rules = [r for r in self.rules if r["id"] in ["R1", "R4"]]

        for root, dirs, files in os.walk(self.root_dir):
            if "node_modules" in dirs:
                dirs.remove("node_modules")
            if ".git" in dirs:
                dirs.remove(".git")
            if ".obsidian" in dirs:
                dirs.remove(".obsidian")
            if ".trash" in dirs:
                dirs.remove(".trash")
            if ".spec-workflow" in dirs:
                dirs.remove(".spec-workflow")
            if ".ruff_cache" in dirs:
                dirs.remove(".ruff_cache")
            if ".claude" in dirs:
                dirs.remove(".claude")
            if ".github" in dirs:
                dirs.remove(".github")
            if ".vscode" in dirs:
                dirs.remove(".vscode")
            if ".idea" in dirs:
                dirs.remove(".idea")
            if ".serena" in dirs:
                dirs.remove(".serena")
            if ".sisyphus" in dirs:
                dirs.remove(".sisyphus")
            if ".brain" in dirs:
                dirs.remove(".brain")
            if "tests" in dirs:
                dirs.remove("tests")

            for file in files:
                if file.startswith("."):
                    continue

                path = Path(root) / file

                for rule in target_rules:
                    violations = self.judge.check_rule(path, rule)
                    if violations:
                        issues.append({"file": path, "rule": rule, "violations": violations})
        return issues

    def fix(self, issues: List[Dict[str, Any]], dry_run: bool = True):
        """
        Apply fixes to the identified issues.
        """
        print(f"[ComplianceOfficer] Processing {len(issues)} issues (Dry Run: {dry_run})...")

        fixed_count = 0

        for issue in issues:
            rule_id = issue["rule"]["id"]
            file_path = issue["file"]

            if rule_id == "R4":
                if self._fix_r4_metadata(file_path, dry_run):
                    fixed_count += 1
            elif rule_id == "R1":
                if self._should_ignore_r1(file_path, issue["rule"]):
                    continue

                if self._fix_r1_naming(file_path, dry_run):
                    fixed_count += 1

        print(f"[ComplianceOfficer] Fixed {fixed_count} issues.")

    def _should_ignore_r1(self, path: Path, rule: Dict[str, Any]) -> bool:
        """
        Extra safety check for R1 renaming.
        """
        standard_files = {
            "CONTRIBUTING.md",
            "CODE_OF_CONDUCT.md",
            "SECURITY.md",
            "FUNDING.yml",
            "PULL_REQUEST_TEMPLATE.md",
            "ISSUE_TEMPLATE.md",
            "INDEX.md",
            "_index.md",
        }
        if path.name in standard_files:
            return True

        for pattern in rule.get("ignore", []):
            if path.match(pattern):
                return True

        return False

    def _fix_r4_metadata(self, path: Path, dry_run: bool) -> bool:
        """
        Fix R4: Add missing YAML frontmatter or update existing.
        """
        try:
            content = path.read_text(encoding="utf-8")

            match = re.match(r"^---\n(.*?)\n---", content, re.DOTALL)

            if match:
                existing_yaml = match.group(1)
                try:
                    data = yaml.safe_load(existing_yaml) or {}
                except yaml.YAMLError:
                    print(f"  [Error] Invalid YAML in {path.name}")
                    return False

                missing_fields = []
                defaults = {
                    "Type": "Knowledge",
                    "Status": "DRAFT",
                    "Owner": "@Worker-Antigravity",
                    "Created": os.popen("date +%Y-%m-%d").read().strip(),
                }

                updated = False
                for field, default_val in defaults.items():
                    if field not in data:
                        data[field] = default_val
                        missing_fields.append(field)
                        updated = True

                if updated:
                    new_yaml = yaml.dump(data, default_flow_style=False, sort_keys=False).strip()
                    # Use lambda to avoid backslash escaping issues in replacement string
                    # This is necessary because re.sub interprets backslashes in the replacement string
                    new_content = re.sub(
                        r"^---\n(.*?)\n---",
                        lambda m: f"---\n{new_yaml}\n---",
                        content,
                        count=1,
                        flags=re.DOTALL,
                    )

                    if dry_run:
                        print(
                            f"  [Dry Run] Would update frontmatter in {path.name} (Added: {missing_fields})"
                        )
                    else:
                        path.write_text(new_content, encoding="utf-8")
                        print(f"  [Fixed] Updated frontmatter in {path.name}")
                    return True
                else:
                    return False
            else:
                frontmatter = (
                    "---\n"
                    "Type: Knowledge\n"
                    "Status: DRAFT\n"
                    "Owner: @Worker-Antigravity\n"
                    f"Created: {os.popen('date +%Y-%m-%d').read().strip()}\n"
                    "---\n\n"
                )

                if dry_run:
                    print(f"  [Dry Run] Would add frontmatter to {path.name}")
                else:
                    path.write_text(frontmatter + content, encoding="utf-8")
                    print(f"  [Fixed] Added frontmatter to {path.name}")
                return True

        except Exception as e:
            print(f"  [Error] Failed to fix R4 for {path.name}: {e}")
            return False

    def _fix_r1_naming(self, path: Path, dry_run: bool) -> bool:
        """
        Fix R1: Rename file to kebab-case.
        """
        original_name = path.name
        # Remove numeric prefix for checking, but keep it for renaming if it's a structural prefix?
        # R1 says: "kebab-case-only.md".
        # If we have "01-Mission Statement.md", it should be "01-mission-statement.md".

        new_name = original_name.lower().replace(" ", "-").replace("_", "-")
        # Remove multiple dashes
        new_name = re.sub(r"-+", "-", new_name)

        if new_name == original_name:
            return False

        new_path = path.with_name(new_name)

        if dry_run:
            print(f"  [Dry Run] Would rename {original_name} -> {new_name}")
        else:
            try:
                path.rename(new_path)
                print(f"  [Fixed] Renamed {original_name} -> {new_name}")
            except OSError as e:
                print(f"  [Error] Failed to rename {original_name}: {e}")
                return False

        return True


if __name__ == "__main__":
    officer = ComplianceOfficer()
    issues = officer.scan()
    print(f"Found {len(issues)} issues.")
    officer.fix(issues, dry_run=False)
