#!/usr/bin/env python3
"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
Layer: L3
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Remove Invalid Organ Directories ≡ Module
# 内涵 ≝ {Remove, Invalid, Organ, Directories}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, RemoveInvalidOrganDirectories)}
# 功能 ⊢ {Remove_Invalid, Invalid_Organ, Organ_Init}
# =============================================================================

"""
清理错误创建的 organs/*.py/ 目录

问题根源：
BaseMembrane._ensure_data_directory() 方法在处理非标准 metadata_path 时，
错误地将 .py 文件名当作目录名，创建了 organs/file.py/data/ 这样的错误结构。

修复方案：
1. 修复 BaseMembrane._ensure_data_directory() 逻辑（已完成）
2. 清理已经创建的错误目录（本脚本）

标准路径格式：
- organs/D-Domain/organs/file.py -> organs/D-Domain/data/

错误路径格式（需要清理）：
- organs/file.py -> organs/file.py/data/ ❌
"""

import shutil
from pathlib import Path

import click


def main():
    """清理 organs/ 下所有以 .py 结尾的目录"""
    import sys

    project_root = Path(__file__).parent.parent.parent.parent
    organs_dir = project_root / "organs"

    if not organs_dir.exists():
        click.echo(f"❌ organs 目录不存在: {organs_dir}")
        return 1

    # 查找所有以 .py 结尾的目录
    invalid_dirs = []
    for item in organs_dir.iterdir():
        if item.is_dir() and item.name.endswith(".py"):
            invalid_dirs.append(item)

    if not invalid_dirs:
        click.echo("✅ 没有发现需要清理的目录")
        return 0

    click.echo(f"🔍 发现 {len(invalid_dirs)} 个需要清理的目录：\n")
    for d in invalid_dirs:
        click.echo(f"  - {d.relative_to(project_root)}")

    # 检查是否有 --force 参数
    force = "--force" in sys.argv or "-f" in sys.argv

    if not force:
        # 确认删除
        click.echo("\n⚠️  这些目录将被永久删除！")
        response = input("确认删除？(yes/no): ").strip().lower()

        if response != "yes":
            click.echo("❌ 取消操作")
            return 1
    else:
        click.echo("\n⚠️  强制模式：将自动删除所有目录")

    # 执行删除
    deleted_count = 0
    failed_count = 0

    for d in invalid_dirs:
        try:
            shutil.rmtree(d)
            click.echo(f"✅ 已删除: {d.relative_to(project_root)}")
            deleted_count += 1
        except Exception as e:  # noqa: BLE001
            click.echo(f"❌ 删除失败: {d.relative_to(project_root)} - {e}")
            failed_count += 1

    click.echo("\n📊 清理完成:")
    click.echo(f"  - 成功删除: {deleted_count} 个目录")
    click.echo(f"  - 删除失败: {failed_count} 个目录")

    return 0 if failed_count == 0 else 1


if __name__ == "__main__":
    exit(main())
