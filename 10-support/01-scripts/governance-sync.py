#!/usr/bin/env python3
"""
Governance Sync Engine 2.0 (LCI-Driven)
Location: 10-support/01-scripts/governance-sync.py
Description: Synchronizes system constraints from the SSOT (02-heaven) and identifies active Worker PROFILE.
"""

import os
import re
import yaml
import json
import argparse
from pathlib import Path
from typing import Dict, List, Any


class GovernanceSync:
    def __init__(self, root_dir: Path):
        self.root_dir = root_dir
        self.laws_path = self.root_dir / "02-heaven/05-fabrication/file-rule.md"
        self.workers_dir = self.root_dir / "05-actors/03-workers"
        self.active_rules = []
        self.worker_profile = None

    def sync_laws(self):
        """Extract rules from LCI source (Heaven)."""
        print("[Sync] Pulling Laws from Heaven (L0)...")
        if not self.laws_path.exists():
            print(f"[Sync] Error: Laws not found at {self.laws_path}")
            return

        content = self.laws_path.read_text(encoding="utf-8")
        # Extract YAML blocks with 'rule' marker
        rule_blocks = re.findall(r"```yaml rule\n(.*?)\n```", content, re.DOTALL)

        for block in rule_blocks:
            try:
                rule = yaml.safe_load(block)
                if rule:
                    self.active_rules.append(
                        {
                            "id": rule.get("id"),
                            "name": rule.get("name"),
                            "level": rule.get("level", "ERROR"),
                            "message": rule.get("message", ""),
                        }
                    )
            except Exception as e:
                print(f"[Sync] Error parsing rule block: {e}")

    def load_worker_identity(self, worker_id: str):
        """Load Worker Profile from Actors layer."""
        print(f"[Sync] Identifying Worker: {worker_id}")
        # Normalize worker_id
        wid = worker_id.lower()
        if not wid.startswith("@"):
            wid = f"@{wid}"

        profile_path = self.workers_dir / f"{wid}.md"

        if profile_path.exists():
            content = profile_path.read_text(encoding="utf-8")
            # Extract frontmatter
            match = re.match(r"^---\n(.*?)\n---", content, re.DOTALL)
            if match:
                self.worker_profile = yaml.safe_load(match.group(1))
                self.worker_profile["id"] = worker_id
                print(
                    f"[Sync] Profile Loaded: {self.worker_profile.get('archetype', 'Generic')} Archetype"
                )
        else:
            print(f"[Sync] Warning: Profile for {worker_id} not found at {profile_path}.")

    def generate_report(self) -> str:
        report = "## 🛡️ [GOVERNANCE SYNC] 当前生效约束\n\n"
        if self.worker_profile:
            report += f"**身份验证**: ✅ {self.worker_profile['id']} ({self.worker_profile.get('archetype', 'Worker')})\n"
            report += f"**角色属性**: {self.worker_profile.get('role_type', 'Generic')}\n"
            report += f"**层级权限**: {self.worker_profile.get('layer', 'L3')}\n\n"

        report += "### ⚖️ 法律条文 (Active Laws)\n"
        for rule in self.active_rules:
            tag = "🔴" if rule["level"] == "ERROR" else "🟠"
            report += f"- {tag} **{rule['id']}**: {rule['name']} - {rule['message']}\n"

        report += "\n*注意：违反 L0 法律将触发系统免疫反应（Antibody）。*\n"
        return report


def main():
    parser = argparse.ArgumentParser(description="SharedBrain Governance Sync")
    parser.add_argument("--worker", default="@Worker-Antigravity", help="Worker ID to load")
    parser.add_argument("--output", default="text", choices=["text", "json"], help="Output format")
    args = parser.parse_args()

    # Determine root
    current_path = Path(__file__).resolve()
    for parent in current_path.parents:
        if parent.name == "SharedBrain":
            root = parent
            break
    else:
        root = Path.cwd()

    sync = GovernanceSync(root)
    sync.sync_laws()
    sync.load_worker_identity(args.worker)

    if args.output == "json":
        result = {"worker": sync.worker_profile, "rules": sync.active_rules}
        import json

        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(sync.generate_report())


if __name__ == "__main__":
    main()
