from __future__ import annotations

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
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Fix Duplicate Metadata ≡ Module
# 内涵 ≝ {Fix, Duplicate, Metadata}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, FixDuplicateMetadata)}
# 功能 ⊢ {Fix_Duplicate, Duplicate_Metadata, Metadata_Init}
# =============================================================================

"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: '@Kiro'
Authority: AGENTS.md
Layer: L4-Operations
Created: 2026-03-07
Updated: 2026-03-07
Summary: 修复重复元数据工具 — 清理文件中的重复 YAML frontmatter，保留最完整的版本
Tags:
  - tool
  - cleanup
  - metadata
  - fix
---

修复重复元数据工具

扫描并修复包含多个 YAML frontmatter 块的文件，
保留最完整的元数据版本（包含 Summary 和 Tags 的版本）。
"""


import re
import sys
from pathlib import Path

import click


def extract_metadata_blocks(content: str) -> list[tuple[int, int, str]]:
    """
    提取所有 YAML frontmatter 块

    Returns:
        List of (start_pos, end_pos, metadata_content)
    """
    blocks = []
    pattern = r'"""[\s\n]*---\n(.*?)\n---[\s\n]*"""'

    for match in re.finditer(pattern, content, re.DOTALL):
        start = match.start()
        end = match.end()
        metadata = match.group(1)
        blocks.append((start, end, metadata))

    return blocks


def score_metadata(metadata: str) -> int:
    """
    评分元数据的完整性

    更高的分数表示更完整的元数据
    """
    score = 0

    # 必需字段
    if "Type:" in metadata:
        score += 10
    if "Status:" in metadata:
        score += 10
    if "Authority:" in metadata:
        score += 10

    # 重要字段
    if "Summary:" in metadata:
        score += 20
    if "Tags:" in metadata or "Tags" in metadata:
        score += 15
    if "Version:" in metadata:
        score += 5
    if "Layer:" in metadata:
        score += 5
    if "Owner:" in metadata:
        score += 5

    # 详细字段
    if "Created:" in metadata:
        score += 3
    if "Updated:" in metadata:
        score += 3
    if "Constraint:" in metadata:
        score += 5

    return score


def select_best_metadata(blocks: list[tuple[int, int, str]]) -> tuple[int, int, str] | None:
    """
    选择最完整的元数据块
    """
    if not blocks:
        return None

    if len(blocks) == 1:
        return blocks[0]

    # 评分并选择最高分的
    scored = [(score_metadata(meta), start, end, meta) for start, end, meta in blocks]
    scored.sort(reverse=True)

    best_score, start, end, meta = scored[0]
    return (start, end, meta)


def fix_file(filepath: Path, dry_run: bool = False) -> bool:
    """
    修复单个文件的重复元数据

    Returns:
        True if file was modified
    """
    try:
        with open(filepath, encoding="utf-8") as f:
            content = f.read()
    except OSError as e:
        click.echo(f"❌ 无法读取 {filepath}: {e}")
        return False

    # 提取所有元数据块
    blocks = extract_metadata_blocks(content)

    if len(blocks) <= 1:
        return False  # 没有重复

    click.echo(f"\n📝 {filepath}")
    click.echo(f"   发现 {len(blocks)} 个元数据块")

    # 选择最佳元数据
    best_block = select_best_metadata(blocks)
    if not best_block:
        return False

    best_start, best_end, best_meta = best_block

    # 显示选择的元数据
    click.echo(f"   选择最完整的元数据块 (评分: {score_metadata(best_meta)})")

    # 构建新内容
    # 1. 保留文件开头到第一个元数据块之前的内容
    first_block_start = min(start for start, _, _ in blocks)
    new_content = content[:first_block_start]

    # 2. 添加最佳元数据块
    new_content += f'"""\n---\n{best_meta}\n---\n"""\n'

    # 3. 保留最后一个元数据块之后的内容
    last_block_end = max(end for _, end, _ in blocks)
    remaining = content[last_block_end:]

    # 移除开头的空行和形式化摘要块
    remaining = remaining.lstrip("\n")

    # 如果有形式化摘要块，移除它
    formal_pattern = r"^# =+\n# 0\. 形式化摘要.*?\n# =+\n"
    remaining = re.sub(formal_pattern, "", remaining, flags=re.DOTALL)

    new_content += remaining

    if dry_run:
        click.echo("   [DRY RUN] 将会修复此文件")
        return True

    # 写入文件
    try:
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(new_content)
        click.echo("   ✅ 已修复")
        return True
    except OSError as e:
        click.echo(f"   ❌ 写入失败: {e}")
        return False


def main():
    import argparse

    parser = argparse.ArgumentParser(description="修复重复元数据工具")
    parser.add_argument("--directory", default=".", help="要扫描的目录（默认: 当前目录）")
    parser.add_argument("--dry-run", action="store_true", help="仅显示将要修复的文件，不实际修改")
    parser.add_argument("--file", help="修复单个文件")

    args = parser.parse_args()

    if args.file:
        # 修复单个文件
        filepath = Path(args.file)
        if not filepath.exists():
            click.echo(f"❌ 文件不存在: {filepath}")
            sys.exit(1)

        fixed = fix_file(filepath, args.dry_run)
        if fixed:
            click.echo("\n✅ 完成")
        else:
            click.echo("\n⚠️  文件无需修复")
        return

    # 扫描目录
    root = Path(args.directory)
    click.echo(f"🔍 扫描目录: {root}")
    click.echo(f"模式: {'DRY RUN' if args.dry_run else 'LIVE'}")
    click.echo()

    fixed_count = 0

    # 扫描 Python 文件
    for py_file in root.rglob("*.py"):
        # 排除特殊目录
        if any(part in str(py_file) for part in [".git", "__pycache__", ".venv", "venv"]):
            continue

        if fix_file(py_file, args.dry_run):
            fixed_count += 1

    click.echo(f"\n{'=' * 60}")
    click.echo(f"总计: {fixed_count} 个文件{'将会被' if args.dry_run else '已'}修复")

    if args.dry_run:
        click.echo("\n运行不带 --dry-run 参数来实际修复文件")


if __name__ == "__main__":
    main()
