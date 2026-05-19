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
# Validate File Structure ≡ Module
# 内涵 ≝ {Validate, File, Structure}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, ValidateFileStructure)}
# 功能 ⊢ {Validate_File, File_Structure, Structure_Init}
# =============================================================================
# Validate File Structure
#
# Validates that the file management architecture is correctly implemented.
import sys
from pathlib import Path

import click

from nucleus.Z_Microkernel.organs.paths import ProjectPaths

# Project root
ROOT = Path(__file__).parent.parent.parent.parent
# [PB-5] sys.path.insert(0, str(ROOT))


class FileStructureValidator:
    """Validate file structure implementation."""

    def __init__(self) -> None:
        self.errors = []
        self.warnings = []
        self.passed = []

    def validate_directory_structure(self) -> None:
        """Validate that all required directories exist."""
        click.echo("\n📁 Validating Directory Structure...")

        required_dirs = [
            ProjectPaths.DATA_ROOT,
            ProjectPaths.DB_ROOT,
            ProjectPaths.DB_CORE,
            ProjectPaths.DB_ORGANS,
            ProjectPaths.CONFIG_ROOT,
            ProjectPaths.LOGS_ROOT,
            ProjectPaths.APP_LOGS,
            ProjectPaths.RUNTIME_ROOT,
            ProjectPaths.PIDS,
            ProjectPaths.LOCKS,
            ProjectPaths.TMP,
        ]

        for directory in required_dirs:
            if directory.exists():
                self.passed.append(f"✓ Directory exists: {directory.relative_to(ROOT)}")
            else:
                self.errors.append(f"✗ Missing directory: {directory.relative_to(ROOT)}")

    def validate_database_migration(self) -> None:
        """Validate that databases are in correct locations."""
        click.echo("\n💾 Validating Database Migration...")

        # Check core databases
        core_dbs = [
            "sessions.db",
            "registry.db",
            "synapse_registry.db",
            "cognitive.db",
            "discovery.db",
        ]

        for db_name in core_dbs:
            db_path = ProjectPaths.get_core_db_path(db_name)
            if db_path.exists():
                self.passed.append(f"✓ Core database found: {db_name}")
            else:
                self.warnings.append(f"⚠ Core database not found: {db_name}")

        # Check organ databases
        organ_dbs = {
            "economy": ["metabolic.db"],
            "immunity": ["audit_log.db", "violations.db", "traces.db"],
            "memory": ["nks_graph.db", "roles.db", "fact_graph.db"],
            "execution": ["tasks.db", "mapping_engine.db"],
        }

        for organ, dbs in organ_dbs.items():
            for db_name in dbs:
                db_path = ProjectPaths.get_db_path(organ, db_name)
                if db_path.exists():
                    self.passed.append(f"✓ Organ database found: {organ}/{db_name}")
                else:
                    self.warnings.append(f"⚠ Organ database not found: {organ}/{db_name}")

    def validate_no_old_databases(self) -> None:
        """Validate that old database locations are empty."""
        click.echo("\n🔍 Checking for Old Database Locations...")

        old_locations = [
            ROOT / "nucleus/Z-Microkernel/data",
            ROOT / "organs/D-Economy/data",
            ROOT / "organs/D-Immunity/data",
            ROOT / "organs/D-Memory/data",
            ROOT / "organs/D-Execution/data",
            ROOT / "organs/D-Logos/data",
            ROOT / "organs/D-Genesis/data",
            ROOT / "05-Memory",
            ROOT / "06-Excrete",
        ]

        for location in old_locations:
            if location.exists():
                db_files = list(location.glob("*.db"))
                if db_files:
                    self.warnings.append(
                        f"⚠ Old databases still exist in: {location.relative_to(ROOT)}"
                    )
                    for db_file in db_files[:3]:
                        self.warnings.append(f"  - {db_file.name}")
                else:
                    self.passed.append(f"✓ Old location clean: {location.relative_to(ROOT)}")

    def validate_gitignore(self) -> None:
        """Validate .gitignore rules."""
        click.echo("\n📝 Validating .gitignore Rules...")

        gitignore_path = ROOT / ".gitignore"
        if not gitignore_path.exists():
            self.errors.append("✗ .gitignore file not found")
            return

        content = gitignore_path.read_text()

        required_rules = [
            "/data/db/",
            "/analysis/logs/",
            "/.runtime/",
        ]

        for rule in required_rules:
            if rule in content:
                self.passed.append(f"✓ .gitignore rule exists: {rule}")
            else:
                self.errors.append(f"✗ Missing .gitignore rule: {rule}")

    def validate_paths_module(self) -> None:
        """Validate ProjectPaths module."""
        click.echo("\n🔧 Validating ProjectPaths Module...")

        # Test path methods
        try:
            # Test core database path
            core_path = ProjectPaths.get_core_db_path("test.db")
            if "data/db/core" in str(core_path):
                self.passed.append("✓ get_core_db_path() works correctly")
            else:
                self.errors.append("✗ get_core_db_path() returns incorrect path")

            # Test organ database path
            organ_path = ProjectPaths.get_db_path("test_organ", "test.db")
            if "data/db/organs/test_organ" in str(organ_path):
                self.passed.append("✓ get_db_path() works correctly")
            else:
                self.errors.append("✗ get_db_path() returns incorrect path")

            # Test log path
            log_path = ProjectPaths.get_log_path("app", "test.log")
            if "analysis/analysis/logs/app" in str(log_path):
                self.passed.append("✓ get_log_path() works correctly")
            else:
                self.errors.append("✗ get_log_path() returns incorrect path")

        except (OSError, ValueError) as e:
            self.errors.append(f"✗ ProjectPaths module error: {e}")

    def validate_hooks(self) -> None:
        """Validate pre-commit hooks."""
        click.echo("\n🪝 Validating Pre-commit Hooks...")

        hooks_dir = ROOT / "bin/devtools/hooks"
        required_hooks = [
            "check_no_db.sh",
            "check_no_logs.sh",
            "check_no_temp.sh",
            "check_no_wal_shm.sh",
            "validate_config.py",
            "check_hardcoded_paths.py",
        ]

        for hook in required_hooks:
            hook_path = hooks_dir / hook
            if hook_path.exists():
                if hook_path.stat().st_mode & 0o111:  # Check executable
                    self.passed.append(f"✓ Hook exists and executable: {hook}")
                else:
                    self.warnings.append(f"⚠ Hook not executable: {hook}")
            else:
                self.errors.append(f"✗ Hook missing: {hook}")

        # Check pre-commit config
        precommit_config = ROOT / ".pre-commit-config.yaml"
        if precommit_config.exists():
            self.passed.append("✓ .pre-commit-config.yaml exists")
        else:
            self.errors.append("✗ .pre-commit-config.yaml missing")

    def validate_cleanup_scripts(self) -> None:
        """Validate cleanup scripts."""
        click.echo("\n🧹 Validating Cleanup Scripts...")

        cleanup_dir = ROOT / "bin/devtools/cleanup"
        required_scripts = [
            "cleanup_temp.py",
            "rotate_logs.py",
            "generate_report.py",
        ]

        for script in required_scripts:
            script_path = cleanup_dir / script
            if script_path.exists():
                if script_path.stat().st_mode & 0o111:
                    self.passed.append(f"✓ Cleanup script exists and executable: {script}")
                else:
                    self.warnings.append(f"⚠ Cleanup script not executable: {script}")
            else:
                self.errors.append(f"✗ Cleanup script missing: {script}")

    def print_summary(self) -> bool:
        """Print validation summary."""
        click.echo("\n" + "=" * 80)
        click.echo("Validation Summary")
        click.echo("=" * 80)

        click.echo(f"\n✅ Passed: {len(self.passed)}")
        click.echo(f"⚠️  Warnings: {len(self.warnings)}")
        click.echo(f"❌ Errors: {len(self.errors)}")

        if self.warnings:
            click.echo("\n⚠️  Warnings:")
            for warning in self.warnings[:10]:
                click.echo(f"  {warning}")
            if len(self.warnings) > 10:
                click.echo(f"  ... and {len(self.warnings) - 10} more")

        if self.errors:
            click.echo("\n❌ Errors:")
            for error in self.errors:
                click.echo(f"  {error}")

        click.echo("\n" + "=" * 80)

        if self.errors:
            click.echo("❌ Validation FAILED - Please fix errors above")
            return False
        elif self.warnings:
            click.echo("⚠️  Validation PASSED with warnings")
            return True
        else:
            click.echo("✅ Validation PASSED - All checks successful!")
            return True

    def run_all_validations(self) -> bool:
        """Run all validation checks."""
        click.echo("=" * 80)
        click.echo("File Structure Validation")
        click.echo("=" * 80)

        self.validate_directory_structure()
        self.validate_database_migration()
        self.validate_no_old_databases()
        self.validate_gitignore()
        self.validate_paths_module()
        self.validate_hooks()
        self.validate_cleanup_scripts()

        return self.print_summary()


def main() -> None:
    """Main validation function."""
    validator = FileStructureValidator()
    success = validator.run_all_validations()
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
