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
Summary: 'Auto-generated metadata for adr_manager.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Adr Manager ≡ Manager
# 内涵 ≝ {Adr, Manager}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, AdrManager)}
# 功能 ⊢ {Adr_Manager, Init_Adr, Validate_Manager}
# =============================================================================


"""
ADR 管理工具

用于创建、更新和查询架构决策记录 (ADR)。
"""

import sys
from datetime import datetime
from pathlib import Path

import click


class ADRManager:
    """
    ADR 管理器

    管理架构决策记录的生命周期。
    """

    def __init__(self, adr_dir: str):
        self.adr_dir = Path(adr_dir)
        self.template_path = self.adr_dir / "ADR-TEMPLATE.md"
        self.index_path = self.adr_dir / "README.md"

    def get_next_number(self) -> int:
        """获取下一个 ADR 编号"""
        existing = list(self.adr_dir.glob("ADR-*.md"))
        existing = [f for f in existing if f.stem != "ADR-TEMPLATE"]

        if not existing:
            return 1

        numbers = []
        for f in existing:
            try:
                num = int(f.stem.replace("ADR-", ""))
                numbers.append(num)
            except ValueError:
                pass

        return max(numbers) + 1 if numbers else 1

    def create(self, title: str, author: str | None = None) -> str:
        """创建新的 ADR"""
        number = self.get_next_number()
        adr_id = f"ADR-{number:04d}"
        adr_path = self.adr_dir / f"{adr_id}.md"

        if not self.template_path.exists():
            raise FileNotFoundError(f"ADR template not found: {self.template_path}")

        template = self.template_path.read_text(encoding="utf-8")

        # 替换占位符
        content = template.replace("{NNNN}", f"{number:04d}")
        content = content.replace("{标题}", title)
        content = content.replace("YYYY-MM-DD", datetime.now().strftime("%Y-%m-%d"))
        content = content.replace("{姓名/角色}", author or "TBD")

        adr_path.write_text(content, encoding="utf-8")
        self._update_index()

        return str(adr_path)

    def _update_index(self) -> None:
        """更新 ADR 索引"""
        adrs = []

        for adr_file in sorted(self.adr_dir.glob("ADR-*.md")):
            if adr_file.stem == "ADR-TEMPLATE":
                continue

            content = adr_file.read_text(encoding="utf-8")

            # 解析基本信息
            adr_id = adr_file.stem

            # 提取标题
            title = "Unknown"
            for line in content.split("\n")[:5]:
                if line.startswith("# ADR-"):
                    title = line.replace(f"# {adr_id}: ", "").strip()
                    break

            # 提取状态
            status = "UNKNOWN"
            for line in content.split("\n"):
                if "**状态**:" in line or "**状态** :" in line:
                    status = line.split(":")[1].strip()
                    break

            # 提取日期
            date = "Unknown"
            for line in content.split("\n"):
                if "**日期**:" in line or "**日期** :" in line:
                    date = line.split(":")[1].strip()
                    break

            adrs.append(
                {
                    "id": adr_id,
                    "title": title,
                    "status": status,
                    "date": date,
                    "path": adr_file.name,
                }
            )

        # 生成索引内容
        index_content = """# 架构决策记录 (Architecture Decision Records)

**维护者**: 架构评审委员会 (ARB)
**最后更新**: {last_update}

---

## ADR 列表

| 编号 | 标题 | 状态 | 日期 | 影响范围 |
|------|------|------|------|----------|
""".format(last_update=datetime.now().strftime("%Y-%m-%d"))

        for adr in adrs:
            # 简单推断影响范围
            impact = "系统级" if "微内核" in adr["title"] or "Protocol" in adr["title"] else "域级"
            index_content += f"| [{adr['id']}]({adr['path']}) | {adr['title']} | {adr['status']} | {adr['date']} | {impact} |\n"

        index_content += """
---

## ADR 状态说明

| 状态 | 说明 |
|------|------|
| PROPOSED | 提案中，待评审 |
| ACCEPTED | 已采纳，正在实施或已实施 |
| SUPERSEDED | 已被新 ADR 取代 |
| DEPRECATED | 已废弃，不再使用 |

---

## 提交流程

1. 复制 `ADR-TEMPLATE.md` 为新文件 `ADR-NNNN.md`
2. 填写完整 ADR 内容
3. 提交至架构评审委员会
4. 评审通过后归档至此目录

---

## 相关文件

- [ADR 模板](./ADR-TEMPLATE.md)
- [架构评审委员会章程](../board/charter.yaml)
- [技术债务登记册](../debt/README.md)
"""

        self.index_path.write_text(index_content, encoding="utf-8")

    def list_adrs(self) -> list[dict]:
        """列出所有 ADR"""
        adrs = []

        for adr_file in sorted(self.adr_dir.glob("ADR-*.md")):
            if adr_file.stem == "ADR-TEMPLATE":
                continue

            content = adr_file.read_text(encoding="utf-8")
            adr_id = adr_file.stem

            title = status = date = "Unknown"

            for line in content.split("\n")[:10]:
                if line.startswith("# ADR-"):
                    title = line.replace(f"# {adr_id}: ", "").strip()
                elif "**状态**:" in line:
                    status = line.split(":")[1].strip()
                elif "**日期**:" in line:
                    date = line.split(":")[1].strip()

            adrs.append(
                {
                    "id": adr_id,
                    "title": title,
                    "status": status,
                    "date": date,
                    "path": str(adr_file),
                }
            )

        return adrs

    def show(self, adr_id: str) -> str | None:
        """显示指定 ADR 内容"""
        adr_file = self.adr_dir / f"{adr_id}.md"

        if not adr_file.exists():
            return None

        return adr_file.read_text(encoding="utf-8")


def main():
    """命令行入口"""
    import argparse

    parser = argparse.ArgumentParser(description="ADR 管理工具")
    parser.add_argument(
        "--adr-dir",
        "-d",
        default="docs/90-internal/governance/adr",
        help="ADR 目录 (default: docs/90-internal/governance/adr)",
    )

    subparsers = parser.add_subparsers(dest="command", help="命令")

    # create 命令
    create_parser = subparsers.add_parser("create", help="创建新 ADR")
    create_parser.add_argument("title", help="ADR 标题")
    create_parser.add_argument("--author", "-a", help="作者")

    # list 命令
    subparsers.add_parser("list", help="列出所有 ADR")

    # show 命令
    show_parser = subparsers.add_parser("show", help="显示 ADR 内容")
    show_parser.add_argument("adr_id", help="ADR ID (如 ADR-0001)")

    # update-index 命令
    subparsers.add_parser("update-index", help="更新 ADR 索引")

    args = parser.parse_args()

    manager = ADRManager(args.adr_dir)

    if args.command == "create":
        adr_path = manager.create(args.title, args.author)
        click.echo(f"Created ADR: {adr_path}")

    elif args.command == "list":
        adrs = manager.list_adrs()
        if not adrs:
            click.echo("No ADRs found.")
        else:
            click.echo(f"{'ID':<12} {'Status':<12} {'Date':<12} {'Title'}")
            click.echo("-" * 70)
            for adr in adrs:
                click.echo(f"{adr['id']:<12} {adr['status']:<12} {adr['date']:<12} {adr['title']}")

    elif args.command == "show":
        content = manager.show(args.adr_id)
        if content:
            click.echo(content)
        else:
            click.echo(f"ADR not found: {args.adr_id}")
            sys.exit(1)

    elif args.command == "update-index":
        manager._update_index()
        click.echo("Index updated.")

    else:
        parser.print_help()


if __name__ == "__main__":
    main()
