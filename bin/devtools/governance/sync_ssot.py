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
Summary: 'Auto-generated metadata for sync_ssot.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Sync Ssot ≡ Module
# 内涵 ≝ {Sync, Ssot}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, SyncSsot)}
# 功能 ⊢ {Sync_Ssot, Init_Sync, Validate_Ssot}
# =============================================================================


"""
SSOT 单向同步工具

基于 architecture-evolution-master-plan-v2.0 中的设计
第二周交付物: 从 Z-Spore/dna/ 单向同步到 Z-Core/L0-Genome/
"""

import argparse
import hashlib
import shutil
import sys
from pathlib import Path

import click


class SSOTSync:
    """SSOT 单向同步工具"""

    SSOT_ROOT = Path("nucleus/Z-Spore/dna")
    COPY_ROOT = Path("nucleus/Z-Core/L0-Genome")

    def __init__(self, root: Path, dry_run: bool = False):
        self.root = root.resolve()
        self.ssot_root = self.root / self.SSOT_ROOT
        self.copy_root = self.root / self.COPY_ROOT
        self.dry_run = dry_run
        self.changes: list[str] = []

    def validate_source_integrity(self) -> bool:
        """验证 SSOT 完整性"""
        if not self.ssot_root.exists():
            click.echo(f"❌ SSOT 目录不存在: {self.ssot_root}")
            return False

        md_files = list(self.ssot_root.glob("*.md"))
        if not md_files:
            click.echo(f"❌ SSOT 目录中没有 .md 文件: {self.ssot_root}")
            return False

        click.echo(f"✅ SSOT 完整性验证通过: {len(md_files)} 个文件")
        return True

    def check_copy_modifications(self) -> list[Path]:
        """检查副本是否被意外修改"""
        modified = []

        if not self.copy_root.exists():
            return modified

        for ssot_file in self.ssot_root.glob("*.md"):
            copy_file = self.copy_root / ssot_file.name

            if copy_file.exists():
                ssot_hash = self._hash_file(ssot_file)
                copy_hash = self._hash_file(copy_file)

                if ssot_hash != copy_hash:
                    modified.append(copy_file)

        return modified

    def sync(self, force: bool = False) -> bool:
        """执行同步"""
        click.echo("🔄 开始 SSOT 同步...")
        click.echo(f"   SSOT: {self.ssot_root}")
        click.echo(f"   副本: {self.copy_root}")

        # 1. 验证 SSOT 完整性
        if not self.validate_source_integrity():
            return False

        # 2. 检查副本修改
        modified = self.check_copy_modifications()
        if modified and not force:
            click.echo("\n⚠️  警告: 以下副本被修改:")
            for f in modified:
                click.echo(f"   - {f}")
            click.echo("\n使用 --force 覆盖，或手动修复")
            return False

        if self.dry_run:
            click.echo("\n📝 [Dry Run] 预览同步操作:")

        # 3. 清理副本目录
        if self.copy_root.exists():
            if self.dry_run:
                click.echo(f"   - 清理: {self.copy_root}")
            else:
                shutil.rmtree(self.copy_root)

        # 4. 复制所有文件
        if not self.dry_run:
            self.copy_root.mkdir(parents=True, exist_ok=True)

        copied_count = 0
        for ssot_file in sorted(self.ssot_root.glob("*.md")):
            if self.dry_run:
                click.echo(f"   - 复制: {ssot_file.name}")
            else:
                shutil.copy2(ssot_file, self.copy_root)
                self.changes.append(f"Copied: {ssot_file.name}")
            copied_count += 1

        # 5. 创建 .readonly 标记
        readonly_marker = self.copy_root / ".readonly"
        if self.dry_run:
            click.echo("   - 创建: .readonly")
        else:
            readonly_marker.write_text(
                """
这是只读副本！

所有修改应在 nucleus/Z-Spore/dna/ 进行，
然后运行 bin/devtools/sync_ssot.py 同步。

本目录的任何手动修改都会被覆盖！
""".strip()
                + "\n"
            )

        if self.dry_run:
            click.echo(f"\n✅ [Dry Run] 预览完成: 将复制 {copied_count} 个文件")
        else:
            click.echo(f"\n✅ 同步完成: 复制了 {copied_count} 个文件")

        return True

    def check(self) -> bool:
        """检查是否已同步"""
        click.echo("🔍 检查 SSOT 同步状态...")

        # 检查 SSOT 是否存在
        if not self.ssot_root.exists():
            click.echo("❌ SSOT 目录不存在")
            return False

        # 检查副本是否存在
        if not self.copy_root.exists():
            click.echo("❌ 副本目录不存在")
            return False

        # 检查 .readonly 标记
        readonly_marker = self.copy_root / ".readonly"
        if not readonly_marker.exists():
            click.echo("⚠️  副本缺少 .readonly 标记")

        # 检查文件数量
        ssot_files = {f.name for f in self.ssot_root.glob("*.md")}
        copy_files = {f.name for f in self.copy_root.glob("*.md")}

        if ssot_files == copy_files:
            click.echo(f"✅ 文件列表一致: {len(ssot_files)} 个文件")
        else:
            click.echo("❌ 文件列表不一致")
            missing_in_copy = ssot_files - copy_files
            extra_in_copy = copy_files - ssot_files
            if missing_in_copy:
                click.echo(f"   副本缺失: {missing_in_copy}")
            if extra_in_copy:
                click.echo(f"   副本多余: {extra_in_copy}")
            return False

        # 检查文件内容
        all_match = True
        for filename in ssot_files:
            ssot_file = self.ssot_root / filename
            copy_file = self.copy_root / filename

            ssot_hash = self._hash_file(ssot_file)
            copy_hash = self._hash_file(copy_file)

            if ssot_hash != copy_hash:
                click.echo(f"❌ 内容不一致: {filename}")
                all_match = False

        if all_match:
            click.echo("✅ 所有文件内容一致")
            return True
        else:
            return False

    def _hash_file(self, path: Path) -> str:
        """计算文件 hash"""
        return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description="SSOT 单向同步工具")
    parser.add_argument("--sync", action="store_true", help="执行同步")
    parser.add_argument("--check", action="store_true", help="检查同步状态")
    parser.add_argument("--force", action="store_true", help="强制覆盖副本修改")
    parser.add_argument("--dry-run", action="store_true", help="预览操作，不实际执行")
    parser.add_argument("--root", type=str, default=".", help="项目根目录")

    args = parser.parse_args()

    root = Path(args.root).resolve()
    syncer = SSOTSync(root, dry_run=args.dry_run)

    if args.check:
        success = syncer.check()
        sys.exit(0 if success else 1)
    elif args.sync:
        success = syncer.sync(force=args.force)
        sys.exit(0 if success else 1)
    else:
        # 默认: 检查并提示
        click.echo("SSOT 单向同步工具")
        click.echo("")
        click.echo("使用方式:")
        click.echo("  --check    检查同步状态")
        click.echo("  --sync     执行同步")
        click.echo("  --force    强制覆盖副本修改")
        click.echo("  --dry-run  预览操作")
        click.echo("")
        click.echo("示例:")
        click.echo("  bin/devtools/sync_ssot.py --check")
        click.echo("  bin/devtools/sync_ssot.py --sync")
        click.echo("  bin/devtools/sync_ssot.py --sync --force")

        # 默认执行检查
        click.echo("\n" + "=" * 60)
        syncer.check()


if __name__ == "__main__":
    main()
