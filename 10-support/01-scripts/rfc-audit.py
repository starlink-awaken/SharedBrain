#!/usr/bin/env python3
"""
RFC 状态追踪与审计脚本

功能:
- 扫描所有 RFC 提案
- 检查状态超时
- 生成审计报告
- 发送提醒

使用:
    python3 rfc_audit.py [--dry-run]
"""

import os
import json
import argparse
from datetime import datetime, timedelta
from pathlib import Path

# 配置
RFC_DIR = Path("06-context/30-areas/rfc")
ACTIVE_DIR = RFC_DIR / "active"
ARCHIVE_DIR = RFC_DIR / "archive"

# 时长限制 (天)
LIMITS = {
    "DRAFT": 7,
    "REVIEW": 14,
    "IMPLEMENTED": 30,
    "MONITORING": 90,
}


def parse_frontmatter(content: str) -> dict:
    """解析 YAML 前言"""
    lines = content.split("\n")
    metadata = {}
    in_frontmatter = False

    for line in lines:
        if line.strip() == "---":
            if not in_frontmatter:
                in_frontmatter = True
                continue
            else:
                break
        if in_frontmatter and ":" in line:
            key, value = line.split(":", 1)
            metadata[key.strip()] = value.strip().strip("'\"")
    return metadata


def get_status_age(content: str) -> int | None:
    """获取提案状态年龄(天)"""
    fm = parse_frontmatter(content)
    created = fm.get("Created", "")
    if not created:
        return None

    try:
        created_date = datetime.strptime(created, "%Y-%m-%d")
        age = (datetime.now() - created_date).days
        return age
    except:
        return None


def check_rfc_status(rfc_path: Path) -> dict:
    """检查单个 RFC 状态"""
    try:
        content = rfc_path.read_text(encoding="utf-8")
        fm = parse_frontmatter(content)

        status = fm.get("Status", "UNKNOWN")
        layer = fm.get("Layer", "L2")
        priority = fm.get("Priority", "P2")
        created = fm.get("Created", "")

        age = get_status_age(content)

        # 检查是否超时
        limit = LIMITS.get(status, 0)
        is_overdue = age is not None and age > limit if limit > 0 else False

        return {
            "path": str(rfc_path),
            "status": status,
            "layer": layer,
            "priority": priority,
            "created": created,
            "age": age,
            "limit": limit,
            "is_overdue": is_overdue,
        }
    except Exception as e:
        return {"path": str(rfc_path), "error": str(e)}


def scan_rfcs() -> dict:
    """扫描所有 RFC 提案"""
    results = {
        "active": [],
        "archive": [],
        "overdue": [],
        "summary": {},
    }

    # 扫描 active 目录
    for rfc in ACTIVE_DIR.glob("**/*.md"):
        if rfc.name == "README.md":
            continue
        result = check_rfc_status(rfc)
        results["active"].append(result)
        if result.get("is_overdue"):
            results["overdue"].append(result)

    # 统计
    status_counts = {}
    for rfc in results["active"]:
        status = rfc.get("status", "UNKNOWN")
        status_counts[status] = status_counts.get(status, 0) + 1

    results["summary"] = {
        "total": len(results["active"]),
        "overdue": len(results["overdue"]),
        "by_status": status_counts,
    }

    return results


def generate_report(results: dict) -> str:
    """生成审计报告"""
    report = []
    report.append("# RFC 状态审计报告")
    report.append(f"\n生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    report.append("\n## 摘要")
    report.append(f"\n- 总活跃提案: {results['summary']['total']}")
    report.append(f"- 超时提案: {results['summary']['overdue']}")

    report.append("\n### 按状态统计")
    for status, count in results['summary']['by_status'].items():
        report.append(f"- {status}: {count}")

    if results["overdue"]:
        report.append("\n## 超时提案")
        for rfc in results["overdue"]:
            report.append(f"\n### {rfc['path']}")
            report.append(f"- 状态: {rfc['status']}")
            report.append(f"- 时长: {rfc['age']} 天 (限制: {rfc['limit']} 天)")

    return "\n".join(report)


def main():
    parser = argparse.ArgumentParser(description="RFC 状态审计工具")
    parser.add_argument("--dry-run", action="store_true", help="仅显示报告，不执行操作")
    args = parser.parse_args()

    print("🔍 扫描 RFC 提案...")
    results = scan_rfcs()

    report = generate_report(results)
    print(report)

    if not args.dry_run and results["overdue"]:
        print("\n⚠️ 存在超时提案，请及时处理")


if __name__ == "__main__":
    main()
