#!/usr/bin/env python3
"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: docs/AGENTS.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Create Issues Simple ≡ Module
# 内涵 ≝ {Create, Issues, Simple}
# 外延 ≝ {e | e ∈ Docs ∧ implements(e, CreateIssuesSimple)}
# 功能 ⊢ {Create_Issues, Issues_Simple, Simple_Init}
# =============================================================================

"""
---
Type: Script
Layer: L0 (Tooling)
Domain: github-automation
Status: ARCHIVED
---
简化版批量创建GitHub Issues脚本 (不使用里程碑)
"""

import json
import subprocess
from pathlib import Path


def run_gh_command(args: list[str]) -> tuple[bool, str]:
    """运行gh命令"""
    try:
        result = subprocess.run(
            ["gh"] + args,
            capture_output=True,
            text=True,
            check=True
        )
        return True, result.stdout
    except subprocess.CalledProcessError as e:
        return False, e.stderr
    except FileNotFoundError:
        return False, "gh CLI not found"


def create_issue(title: str, body: str, labels: list[str]) -> bool:
    """创建GitHub Issue (无里程碑)"""
    cmd = [
        "issue", "create",
        "--title", title,
        "--body", body,
    ]

    for label in labels:
        cmd.extend(["--label", label])

    success, output = run_gh_command(cmd)

    if success:
        print(f"✓ Created: {output.strip()}")
        return True
    else:
        print(f"✗ Failed: {output}")
        return False


def main():
    with open(Path(__file__).with_name("issues.json"), encoding="utf-8") as f:
        issues = json.load(f)

    print(f"Creating {len(issues)} issues...")
    print("=" * 60)

    created = 0
    failed = 0

    for i, issue in enumerate(issues, 1):
        print(f"\n[{i}/{len(issues)}] {issue['title'][:50]}...")

        if create_issue(
            title=issue["title"],
            body=issue["body"],
            labels=issue["labels"]
        ):
            created += 1
        else:
            failed += 1
            if failed > 3:
                print("\nToo many failures, stopping...")
                break

    print("\n" + "=" * 60)
    print(f"Summary: {created} created, {failed} failed")


if __name__ == "__main__":
    main()
