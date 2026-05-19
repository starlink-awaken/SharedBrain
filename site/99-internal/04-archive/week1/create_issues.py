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
# Create Issues ≡ Module
# 内涵 ≝ {Create, Issues}
# 外延 ≝ {e | e ∈ Docs ∧ implements(e, CreateIssues)}
# 功能 ⊢ {Create_Issues, Init_Create, Validate_Issues}
# =============================================================================

"""
---
Type: Script
Layer: L0 (Tooling)
Domain: github-automation
Status: ACTIVE
---
批量创建GitHub Issues脚本

Usage:
    python3 docs/99-internal/04-archive/week1/create_issues.py [--dry-run]
"""

import json
import subprocess
import sys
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
        return False, "gh CLI not found. Install: https://cli.github.com/"


def create_label(name: str, color: str, description: str, dry_run: bool = False) -> bool:
    """创建GitHub标签"""
    if dry_run:
        print(f"[DRY-RUN] Would create label: {name}")
        return True

    success, output = run_gh_command([
        "label", "create", name,
        "--color", color,
        "--description", description,
        "--force"  # Update if exists
    ])

    if success:
        print(f"✓ Label '{name}' created/updated")
    else:
        print(f"✗ Failed to create label '{name}': {output}")

    return success


def create_milestone(title: str, description: str, due_date: str, dry_run: bool = False) -> bool:
    """创建GitHub里程碑"""
    if dry_run:
        print(f"[DRY-RUN] Would create milestone: {title}")
        return True

    success, output = run_gh_command([
        "milestone", "create",
        "--title", title,
        "--description", description,
        "--due-date", due_date
    ])

    if success or "already exists" in output.lower():
        print(f"✓ Milestone '{title}' created/updated")
        return True
    else:
        print(f"✗ Failed to create milestone '{title}': {output}")
        return False


def create_issue(title: str, body: str, labels: list[str], milestone: str, dry_run: bool = False) -> bool:
    """创建GitHub Issue"""
    if dry_run:
        print(f"[DRY-RUN] Would create issue: {title[:50]}...")
        return True

    cmd = [
        "issue", "create",
        "--title", title,
        "--body", body,
        "--milestone", milestone
    ]

    for label in labels:
        cmd.extend(["--label", label])

    success, output = run_gh_command(cmd)

    if success:
        print(f"✓ Issue created: {output.strip()}")
    else:
        print(f"✗ Failed to create issue: {output}")

    return success


def setup_labels(dry_run: bool = False) -> bool:
    """设置所有需要的标签"""
    print("\n=== 设置标签 ===")

    labels = [
        ("architecture", "0052CC", "Architecture and design related"),
        ("layer-violation", "D93F0B", "Architecture layer isolation violation"),
        ("path-facade", "5319E7", "Related to PathFacade implementation"),
        ("governance-facade", "5319E7", "Related to GovernanceFacade implementation"),
        ("spore-gateway", "5319E7", "Related to SporeGateway implementation"),
        ("P0", "B60205", "Critical priority - blocks release"),
        ("P1", "FBCA04", "High priority - should fix"),
        ("P2", "0E8A16", "Medium priority - nice to have"),
        ("facade-migration", "C2E0C6", "Migrating code to use new Facades"),
        ("M1", "1D76DB", "Milestone 1: Architecture Compliance"),
        ("M2", "1D76DB", "Milestone 2: Type Safety"),
    ]

    success_count = 0
    for name, color, description in labels:
        if create_label(name, color, description, dry_run):
            success_count += 1

    print(f"\n标签设置: {success_count}/{len(labels)} 成功")
    return success_count == len(labels)


def setup_milestones(dry_run: bool = False) -> bool:
    """设置里程碑"""
    print("\n=== 设置里程碑 ===")

    milestones = [
        ("M1-Architecture-Compliance", "Fix 50 architecture layer violations", "2026-04-30"),
        ("M2-Type-Safety", "Increase type coverage 30%→50%", "2026-05-31"),
        ("M3-BOS-Cloud-Beta", "Launch B-OS Cloud beta", "2026-06-30"),
    ]

    success_count = 0
    for title, description, due_date in milestones:
        if create_milestone(title, description, due_date, dry_run):
            success_count += 1

    print(f"\n里程碑设置: {success_count}/{len(milestones)} 成功")
    return success_count == len(milestones)


def create_all_issues(dry_run: bool = False, limit: int | None = None) -> dict:
    """批量创建所有Issues"""
    print("\n=== 批量创建Issues ===")

    with open(Path(__file__).with_name("issues.json"), encoding="utf-8") as f:
        issues = json.load(f)

    if limit:
        issues = issues[:limit]
        print(f"限制模式: 只创建前{limit}个Issues")

    stats = {"created": 0, "failed": 0, "by_priority": {"P0": 0, "P1": 0, "P2": 0}}

    for i, issue in enumerate(issues, 1):
        print(f"\n[{i}/{len(issues)}] {issue['title'][:60]}...")

        if create_issue(
            title=issue["title"],
            body=issue["body"],
            labels=issue["labels"],
            milestone="M1-Architecture-Compliance",
            dry_run=dry_run
        ):
            stats["created"] += 1
            stats["by_priority"][issue["priority"]] += 1
        else:
            stats["failed"] += 1

    return stats


def main():
    import argparse

    parser = argparse.ArgumentParser(description="批量创建GitHub Issues")
    parser.add_argument("--dry-run", action="store_true", help="模拟运行，不实际创建")
    parser.add_argument("--limit", type=int, help="限制创建的Issue数量")
    parser.add_argument("--setup-only", action="store_true", help="只设置标签和里程碑")
    parser.add_argument("--issues-only", action="store_true", help="只创建Issues")

    args = parser.parse_args()

    print("=" * 60)
    print("GitHub Issues 批量创建工具")
    print("=" * 60)

    if args.dry_run:
        print("\n⚠️  模拟模式 - 不会实际创建任何内容\n")

    # 检查gh CLI
    success, output = run_gh_command(["--version"])
    if not success:
        print(f"✗ GitHub CLI not available: {output}")
        sys.exit(1)
    print(f"✓ GitHub CLI: {output.strip()}")

    # 检查仓库
    success, output = run_gh_command(["repo", "view", "--json", "name"])
    if not success:
        print(f"✗ Not in a GitHub repository: {output}")
        sys.exit(1)

    results = {}

    # 设置标签和里程碑
    if not args.issues_only:
        results["labels"] = setup_labels(args.dry_run)
        results["milestones"] = setup_milestones(args.dry_run)

    # 创建Issues
    if not args.setup_only:
        stats = create_all_issues(args.dry_run, args.limit)
        results["issues"] = stats

    # 汇总
    print("\n" + "=" * 60)
    print("执行汇总")
    print("=" * 60)

    if "labels" in results:
        print(f"标签设置: {'✓' if results['labels'] else '✗'}")
    if "milestones" in results:
        print(f"里程碑设置: {'✓' if results['milestones'] else '✗'}")
    if "issues" in results:
        stats = results["issues"]
        print(f"\nIssues创建: {stats['created']}成功, {stats['failed']}失败")
        print(f"  P0: {stats['by_priority']['P0']}")
        print(f"  P1: {stats['by_priority']['P1']}")
        print(f"  P2: {stats['by_priority']['P2']}")

    print("\n✅ 完成")


if __name__ == "__main__":
    main()
