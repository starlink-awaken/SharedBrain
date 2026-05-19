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
# Cleanup Temp ≡ Module
# 内涵 ≝ {Cleanup, Temp}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, CleanupTemp)}
# 功能 ⊢ {Cleanup_Temp, Init_Cleanup, Validate_Temp}
# =============================================================================
# Cleanup Temporary Files
#
# Removes temporary files older than specified age.
import time
from pathlib import Path

import click

# Project root
ROOT = Path(__file__).parent.parent.parent.parent

# Cleanup rules
CLEANUP_RULES = {
    # Temporary files - 1 day
    ".runtime/tmp": {"max_age_days": 1, "patterns": ["*"]},
    # Runtime cache - 7 days
    ".runtime/cache": {"max_age_days": 7, "patterns": ["*"]},
    # Old workspaces - 7 days
    ".runtime/workspaces": {"max_age_days": 7, "patterns": ["*"]},
    # Python cache - immediate
    "__pycache__": {"max_age_days": 0, "patterns": ["**/__pycache__"]},
    # Pytest cache - 7 days
    ".pytest_cache": {"max_age_days": 7, "patterns": ["**/.pytest_cache"]},
}


def cleanup_directory(
    base_path: Path, max_age_days: int, patterns: list[str], dry_run: bool = False
) -> tuple[int, int]:
    """Clean up files in a directory based on age."""
    if not base_path.exists():
        return 0, 0

    cutoff_time = time.time() - (max_age_days * 86400)
    removed_count = 0
    removed_size = 0

    for pattern in patterns:
        for item in base_path.glob(pattern):
            try:
                # Check age
                mtime = item.stat().st_mtime
                if mtime < cutoff_time:
                    size = get_size(item)

                    if dry_run:
                        click.echo(
                            f"[DRY RUN] Would remove: {item.relative_to(ROOT)} ({format_size(size)})"
                        )
                    else:
                        if item.is_dir():
                            import shutil

                            shutil.rmtree(item)
                        else:
                            item.unlink()
                        click.echo(f"✓ Removed: {item.relative_to(ROOT)} ({format_size(size)})")

                    removed_count += 1
                    removed_size += size

            except (OSError, ImportError) as e:
                click.echo(f"✗ Error removing {item}: {e}")

    return removed_count, removed_size


def get_size(path: Path) -> int:
    """Get size of file or directory."""
    if path.is_file():
        return path.stat().st_size
    elif path.is_dir():
        total = 0
        for item in path.rglob("*"):
            if item.is_file():
                try:
                    total += item.stat().st_size
                except OSError:
                    pass
        return total
    return 0


def format_size(size: int) -> str:
    """Format size in human-readable format."""
    for unit in ["B", "KB", "MB", "GB"]:
        if size < 1024:
            return f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} TB"


def main() -> None:
    """Main cleanup function."""
    import argparse

    parser = argparse.ArgumentParser(description="Clean up temporary files")
    parser.add_argument("--dry-run", action="store_true", help="Show what would be removed")
    args = parser.parse_args()

    click.echo("=" * 80)
    click.echo("Temporary Files Cleanup")
    click.echo("=" * 80)

    if args.dry_run:
        click.echo("\n🔍 DRY RUN MODE - No files will be removed\n")

    total_count = 0
    total_size = 0

    for rel_path, rules in CLEANUP_RULES.items():
        base_path = ROOT / rel_path
        max_age = rules["max_age_days"]
        patterns = rules["patterns"]

        click.echo(f"\n📁 Cleaning {rel_path}/ (max age: {max_age} days)")
        count, size = cleanup_directory(base_path, max_age, patterns, args.dry_run)

        if count > 0:
            click.echo(f"   Removed: {count} items ({format_size(size)})")
        else:
            click.echo("   Nothing to clean")

        total_count += count
        total_size += size

    click.echo("\n" + "=" * 80)
    click.echo(f"Total removed: {total_count} items ({format_size(total_size)})")
    click.echo("=" * 80)

    if not args.dry_run and total_count > 0:
        click.echo("\n✅ Cleanup complete!")


if __name__ == "__main__":
    main()
