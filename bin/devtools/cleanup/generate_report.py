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
# Generate Report ≡ Module
# 内涵 ≝ {Generate, Report}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, GenerateReport)}
# 功能 ⊢ {Generate_Report, Init_Generate, Validate_Report}
# =============================================================================

"""
Generate Cleanup Report

Generates a report of disk usage and cleanup statistics.
"""
from datetime import datetime
from pathlib import Path

import click

# Project root
ROOT = Path(__file__).parent.parent.parent.parent


def get_directory_size(path: Path) -> int:
    """Get total size of directory."""
    total = 0
    try:
        for item in path.rglob("*"):
            if item.is_file():
                try:
                    total += item.stat().st_size
                except OSError:
                    pass
    except OSError:
        pass
    return total


def format_size(size: int) -> str:
    """Format size in human-readable format."""
    for unit in ["B", "KB", "MB", "GB"]:
        if size < 1024:
            return f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} TB"


def count_files(path: Path, pattern: str = "*") -> int:
    """Count files in directory."""
    try:
        return len(list(path.glob(pattern)))
    except OSError:
        return 0


def main():
    """Generate cleanup report."""
    click.echo("=" * 80)
    click.echo("Cleanup Report")
    click.echo(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    click.echo("=" * 80)

    # Disk usage by category
    click.echo("\n📊 Disk Usage by Category:")
    click.echo("-" * 80)

    categories = {
        "Data (databases)": ROOT / "data",
        "Logs": ROOT / "logs",
        "Runtime": ROOT / ".runtime",
        "Config": ROOT / "config",
        "Tests": ROOT / "tests",
        "Docs": ROOT / "docs",
    }

    total_size = 0
    for name, path in categories.items():
        if path.exists():
            size = get_directory_size(path)
            total_size += size
            click.echo(f"  {name:25s}: {format_size(size):>12s}")
        else:
            click.echo(f"  {name:25s}: {'N/A':>12s}")

    click.echo("-" * 80)
    click.echo(f"  {'Total':25s}: {format_size(total_size):>12s}")

    # File counts
    click.echo("\n📁 File Counts:")
    click.echo("-" * 80)

    file_counts = {
        "Database files": (ROOT / "data/db", "**/*.db"),
        "Log files": (ROOT / "logs", "**/*.log"),
        "Compressed logs": (ROOT / "logs", "**/*.gz"),
        "Temporary files": (ROOT / ".runtime/tmp", "*"),
        "Cache files": (ROOT / ".runtime/cache", "*"),
    }

    for name, (path, pattern) in file_counts.items():
        if path.exists():
            count = count_files(path, pattern)
            click.echo(f"  {name:25s}: {count:>6d}")
        else:
            click.echo(f"  {name:25s}: {'N/A':>6s}")

    # Database sizes
    click.echo("\n💾 Database Sizes:")
    click.echo("-" * 80)

    db_root = ROOT / "data/db"
    if db_root.exists():
        # Core databases
        core_db = db_root / "core"
        if core_db.exists():
            click.echo("  Core databases:")
            for db_file in sorted(core_db.glob("*.db")):
                size = db_file.stat().st_size
                click.echo(f"    {db_file.name:30s}: {format_size(size):>12s}")

        # Organ databases
        organs_db = db_root / "organs"
        if organs_db.exists():
            click.echo("\n  Organ databases:")
            for organ_dir in sorted(organs_db.iterdir()):
                if organ_dir.is_dir():
                    organ_size = get_directory_size(organ_dir)
                    db_count = len(list(organ_dir.glob("*.db")))
                    click.echo(
                        f"    {organ_dir.name:30s}: {format_size(organ_size):>12s} ({db_count} files)"
                    )

    # Recommendations
    click.echo("\n💡 Recommendations:")
    click.echo("-" * 80)

    recommendations = []

    # Check for large logs
    logs_size = get_directory_size(ROOT / "logs") if (ROOT / "logs").exists() else 0
    if logs_size > 100 * 1024 * 1024:  # > 100MB
        recommendations.append(
            f"  ⚠️  Logs directory is large ({format_size(logs_size)}). Consider archiving old logs."
        )

    # Check for old temporary files
    tmp_path = ROOT / ".runtime/tmp"
    if tmp_path.exists():
        tmp_count = count_files(tmp_path)
        if tmp_count > 100:
            recommendations.append(f"  ⚠️  Many temporary files ({tmp_count}). Run cleanup_temp.py.")

    # Check for large databases
    if db_root.exists():
        for db_file in db_root.rglob("*.db"):
            size = db_file.stat().st_size
            if size > 100 * 1024 * 1024:  # > 100MB
                recommendations.append(
                    f"  ℹ️  Large database: {db_file.relative_to(ROOT)} ({format_size(size)})"
                )

    if recommendations:
        for rec in recommendations:
            click.echo(rec)
    else:
        click.echo("  ✅ No issues found. System is well-maintained.")

    click.echo("\n" + "=" * 80)


if __name__ == "__main__":
    main()
