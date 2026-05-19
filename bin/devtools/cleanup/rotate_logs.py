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
# Rotate Logs ≡ Module
# 内涵 ≝ {Rotate, Logs}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, RotateLogs)}
# 功能 ⊢ {Rotate_Logs, Init_Rotate, Validate_Logs}
# =============================================================================

"""
Log Rotation Script

Rotates log files based on size and age.
"""
import gzip
import shutil
from pathlib import Path

import click

# Project root
ROOT = Path(__file__).parent.parent.parent.parent

# Log rotation rules
ROTATION_RULES = {
    "analysis/analysis/logs/app": {
        "max_size_mb": 100,
        "max_age_days": 30,
        "max_backups": 10,
        "compress": True,
    },
    "analysis/analysis/logs/access": {
        "max_size_mb": 50,
        "max_age_days": 7,
        "max_backups": 7,
        "compress": True,
    },
    "analysis/analysis/logs/error": {
        "max_size_mb": 100,
        "max_age_days": 90,
        "max_backups": 30,
        "compress": True,
    },
    "analysis/analysis/logs/audit": {
        "max_size_mb": 500,
        "max_age_days": 365,
        "max_backups": 365,
        "compress": True,
    },
    "analysis/analysis/logs/performance": {
        "max_size_mb": 100,
        "max_age_days": 30,
        "max_backups": 10,
        "compress": True,
    },
}


def rotate_log(log_path: Path, rules: dict, dry_run: bool = False):
    """Rotate a single log file."""
    if not log_path.exists():
        return False

    # Check size
    size_mb = log_path.stat().st_size / (1024 * 1024)
    max_size = rules["max_size_mb"]

    if size_mb < max_size:
        return False

    # Rotate existing backups
    max_backups = rules["max_backups"]
    compress = rules["compress"]

    # Remove oldest backup if at limit
    oldest_backup = log_path.parent / f"{log_path.name}.{max_backups}"
    if compress:
        oldest_backup = Path(str(oldest_backup) + ".gz")

    if oldest_backup.exists():
        if dry_run:
            click.echo(f"[DRY RUN] Would remove: {oldest_backup.relative_to(ROOT)}")
        else:
            oldest_backup.unlink()
            click.echo(f"✓ Removed oldest backup: {oldest_backup.relative_to(ROOT)}")

    # Shift existing backups
    for i in range(max_backups - 1, 0, -1):
        old_backup = log_path.parent / f"{log_path.name}.{i}"
        new_backup = log_path.parent / f"{log_path.name}.{i + 1}"

        if compress:
            old_backup = Path(str(old_backup) + ".gz")
            new_backup = Path(str(new_backup) + ".gz")

        if old_backup.exists():
            if dry_run:
                click.echo(f"[DRY RUN] Would rename: {old_backup.name} → {new_backup.name}")
            else:
                old_backup.rename(new_backup)

    # Rotate current log
    backup_path = log_path.parent / f"{log_path.name}.1"

    if dry_run:
        click.echo(f"[DRY RUN] Would rotate: {log_path.relative_to(ROOT)} ({size_mb:.1f} MB)")
    else:
        # Copy current log to backup
        shutil.copy2(log_path, backup_path)

        # Compress if needed
        if compress:
            with open(backup_path, "rb") as f_in:
                with gzip.open(f"{backup_path}.gz", "wb") as f_out:
                    shutil.copyfileobj(f_in, f_out)
            backup_path.unlink()
            backup_path = Path(f"{backup_path}.gz")

        # Truncate current log
        log_path.write_text("")

        click.echo(
            f"✓ Rotated: {log_path.relative_to(ROOT)} → {backup_path.name} ({size_mb:.1f} MB)"
        )

    return True


def main():
    """Main rotation function."""
    import argparse

    parser = argparse.ArgumentParser(description="Rotate log files")
    parser.add_argument("--dry-run", action="store_true", help="Show what would be done")
    args = parser.parse_args()

    click.echo("=" * 80)
    click.echo("Log Rotation")
    click.echo("=" * 80)

    if args.dry_run:
        click.echo("\n🔍 DRY RUN MODE - No files will be modified\n")

    rotated_count = 0

    for log_dir, rules in ROTATION_RULES.items():
        log_path = ROOT / log_dir

        if not log_path.exists():
            continue

        click.echo(f"\n📁 Checking {log_dir}/")

        # Rotate all .log files in directory
        for log_file in log_path.glob("*.log"):
            if rotate_log(log_file, rules, args.dry_run):
                rotated_count += 1

    click.echo("\n" + "=" * 80)
    click.echo(f"Total rotated: {rotated_count} log files")
    click.echo("=" * 80)

    if not args.dry_run and rotated_count > 0:
        click.echo("\n✅ Log rotation complete!")


if __name__ == "__main__":
    main()
