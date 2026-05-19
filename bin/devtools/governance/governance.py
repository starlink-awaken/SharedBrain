from __future__ import annotations

#!/usr/bin/env python3
"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for governance.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Governance ≡ Module
# 内涵 ≝ {Governance}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, Governance)}
# 功能 ⊢ {Init_Governance, Execute_Governance, Validate_Governance}
# =============================================================================


"""
架构治理主入口

提供统一的命令行接口用于：
- 架构合规性检查
- 技术债务管理
- ADR 管理
- 生成治理报告
"""

import argparse
import sys
from pathlib import Path

import click
from adr_manager import ADRManager

# 导入子模块
from architecture_compliance import ArchitectureComplianceChecker
from debt_prioritizer import DebtPrioritizer

DEFAULT_DEBT_REGISTER = "docs/25-implementation/milestones/tech-debt-tracker.md"


def cmd_check(args):
    """执行架构合规性检查"""
    click.echo("=" * 70)
    click.echo("架构合规性检查")
    click.echo("=" * 70)
    click.echo()

    checker = ArchitectureComplianceChecker(args.codebase, args.rules)
    violations = checker.check_all()
    report = checker.generate_report(args.format)

    click.echo(report)

    if args.format != "json":
        click.echo()
        if violations:
            errors = sum(1 for v in violations if v.severity.value == "error")
            warnings = sum(1 for v in violations if v.severity.value == "warning")
            click.echo(f"发现 {len(violations)} 个违规：{errors} errors, {warnings} warnings")
        else:
            click.echo("✅ 无违规")

    # 退出码
    if args.fail_on == "error":
        if any(v.severity.value == "error" for v in violations):
            return 1
    elif args.fail_on == "warning":
        if any(v.severity.value in ("error", "warning") for v in violations):
            return 1

    return 0


def cmd_debt_report(args):
    """生成技术债务报告"""
    register_path = Path(args.register)
    if not register_path.exists():
        click.echo(f"错误：债务登记册不存在：{register_path}")
        return 1

    prioritizer = DebtPrioritizer()
    count = prioritizer.load_from_markdown(args.register)

    if count == 0:
        click.echo(
            "错误：债务登记册存在但未解析到有效记录，请检查登记册格式是否与 SSOT 约定一致。"
        )
        return 1

    report = prioritizer.generate_report(args.format)
    click.echo(report)

    if args.output:
        Path(args.output).write_text(report, encoding="utf-8")
        click.echo(f"\n报告已保存至：{args.output}")

    return 0


def cmd_adr(args):
    """ADR 管理"""
    manager = ADRManager(args.adr_dir)

    if args.adr_command == "create":
        adr_path = manager.create(args.title, args.author)
        click.echo(f"✅ 已创建 ADR: {adr_path}")

    elif args.adr_command == "list":
        adrs = manager.list_adrs()
        if not adrs:
            click.echo("未找到 ADR")
        else:
            click.echo(f"{'ID':<12} {'Status':<12} {'Date':<12} {'Title'}")
            click.echo("-" * 70)
            for adr in adrs:
                click.echo(f"{adr['id']:<12} {adr['status']:<12} {adr['date']:<12} {adr['title']}")
            click.echo(f"\n共 {len(adrs)} 个 ADR")

    elif args.adr_command == "show":
        content = manager.show(args.adr_id)
        if content:
            click.echo(content)
        else:
            click.echo(f"错误：未找到 ADR {args.adr_id}")
            return 1

    elif args.adr_command == "update-index":
        manager._update_index()
        click.echo("✅ 索引已更新")

    return 0


def cmd_report(args):
    """生成完整的治理报告"""
    click.echo("=" * 70)
    click.echo("架构治理综合报告")
    click.echo("=" * 70)
    click.echo()

    # 1. ADR 状态
    click.echo("📋 ADR 状态")
    click.echo("-" * 70)
    adr_manager = ADRManager(args.adr_dir)
    adrs = adr_manager.list_adrs()
    click.echo(f"总计 ADR: {len(adrs)}")

    status_counts = {}
    for adr in adrs:
        status = adr["status"]
        status_counts[status] = status_counts.get(status, 0) + 1

    for status, count in status_counts.items():
        click.echo(f"  {status}: {count}")
    click.echo()

    # 2. 技术债务状态
    click.echo("💰 技术债务状态")
    click.echo("-" * 70)
    debt_prioritizer = DebtPrioritizer()
    debt_register = Path(args.debt_register)
    if not debt_register.exists():
        click.echo(f"错误：债务登记册不存在：{debt_register}")
        return 1

    debt_count = debt_prioritizer.load_from_markdown(args.debt_register)
    if debt_count == 0:
        click.echo("错误：债务登记册存在但未解析到有效记录，治理报告拒绝输出空债务状态。")
        return 1

    click.echo(f"总计债务：{debt_count}")
    click.echo(f"总估算成本：{debt_prioritizer.get_total_cost():.1f} 人天")
    click.echo(f"关键债务：{len(debt_prioritizer.get_critical_debts())}")
    click.echo(f"未解决债务：{len(debt_prioritizer.get_open_debts())}")
    click.echo()

    # 3. 架构合规性
    click.echo("🔍 架构合规性")
    click.echo("-" * 70)
    checker = ArchitectureComplianceChecker(args.codebase, args.rules)
    violations = checker.check_all()
    click.echo(f"违规总数：{len(violations)}")

    error_count = sum(1 for v in violations if v.severity.value == "error")
    warning_count = sum(1 for v in violations if v.severity.value == "warning")
    click.echo(f"  Errors: {error_count}")
    click.echo(f"  Warnings: {warning_count}")

    if error_count == 0 and warning_count == 0:
        click.echo("✅ 架构合规性检查通过")

    click.echo()
    click.echo("=" * 70)
    click.echo("报告完成")
    click.echo("=" * 70)

    return 0


def main():
    parser = argparse.ArgumentParser(
        description="架构治理工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  # 架构合规性检查
  python governance.py check

  # 技术债务报告
  python governance.py debt-report

  # ADR 管理
  python governance.py adr create "新架构设计" --author "张三"
  python governance.py adr list
  python governance.py adr show ADR-0001

  # 完整治理报告
  python governance.py report
        """,
    )

    # 全局参数
    parser.add_argument("--codebase", "-c", default=".", help="代码库路径 (default: .)")
    parser.add_argument(
        "--rules",
        "-r",
        default="docs/90-internal/governance/architecture_rules.yaml",
        help="架构规则文件 (default: docs/90-internal/governance/architecture_rules.yaml)",
    )
    parser.add_argument(
        "--adr-dir",
        default="docs/90-internal/governance/adr",
        help="ADR 目录 (default: docs/90-internal/governance/adr)",
    )
    parser.add_argument(
        "--debt-register",
        default=DEFAULT_DEBT_REGISTER,
        help=f"债务登记册 (default: {DEFAULT_DEBT_REGISTER})",
    )

    subparsers = parser.add_subparsers(dest="command", help="命令")

    # check 命令
    check_parser = subparsers.add_parser("check", help="架构合规性检查")
    check_parser.add_argument(
        "--format", "-f", choices=["text", "json"], default="text", help="输出格式"
    )
    check_parser.add_argument(
        "--fail-on", choices=["error", "warning", "never"], default="error", help="退出条件"
    )
    check_parser.set_defaults(func=cmd_check)

    # debt-report 命令
    debt_parser = subparsers.add_parser("debt-report", help="技术债务报告")
    debt_parser.add_argument(
        "--register", default=DEFAULT_DEBT_REGISTER, help="债务登记册路径"
    )
    debt_parser.add_argument(
        "--format", "-f", choices=["text", "json"], default="text", help="输出格式"
    )
    debt_parser.add_argument("--output", "-o", help="输出文件路径")
    debt_parser.set_defaults(func=cmd_debt_report)

    # adr 命令
    adr_parser = subparsers.add_parser("adr", help="ADR 管理")
    adr_subparsers = adr_parser.add_subparsers(dest="adr_command", help="ADR 命令")

    # adr create
    adr_create = adr_subparsers.add_parser("create", help="创建新 ADR")
    adr_create.add_argument("title", help="ADR 标题")
    adr_create.add_argument("--author", "-a", help="作者")

    # adr list
    adr_subparsers.add_parser("list", help="列出所有 ADR")

    # adr show
    adr_show = adr_subparsers.add_parser("show", help="显示 ADR 内容")
    adr_show.add_argument("adr_id", help="ADR ID (如 ADR-0001)")

    # adr update-index
    adr_subparsers.add_parser("update-index", help="更新 ADR 索引")

    adr_parser.set_defaults(func=cmd_adr)

    # report 命令
    report_parser = subparsers.add_parser("report", help="生成完整治理报告")
    report_parser.set_defaults(func=cmd_report)

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return 0

    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
