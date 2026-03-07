#!/usr/bin/env python3
"""
Complete Phase 2 Migration Script

Completes the remaining file migrations:
- Remaining database files
- Log files
- Configuration files
- Runtime cleanup
"""
import shutil
from pathlib import Path
import sys
from datetime import datetime

# Add project root to path
ROOT = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(ROOT))

from nucleus.Z_Microkernel.organs.paths import ProjectPaths


class Phase2Migrator:
    """Complete Phase 2 migration tasks."""
    
    def __init__(self, dry_run: bool = False):
        self.dry_run = dry_run
        self.stats = {
            "databases": {"migrated": 0, "skipped": 0, "failed": 0},
            "logs": {"migrated": 0, "skipped": 0, "failed": 0},
            "configs": {"migrated": 0, "skipped": 0, "failed": 0},
            "runtime": {"cleaned": 0, "skipped": 0, "failed": 0},
        }
    
    def migrate_remaining_databases(self):
        """Migrate remaining database files."""
        print("\n" + "=" * 80)
        print("Step 1: Migrating Remaining Database Files")
        print("=" * 80)
        
        # Additional databases found
        remaining_dbs = {
            "nucleus/Z-Microkernel/data/discovery.db": "core/discovery.db",
            "nucleus/Z-Microkernel/data/cognitive.db": "core/cognitive.db",
            "nucleus/Z_Microkernel/data/discovery.db": "core/discovery.db",
            "nucleus/Z_Microkernel/data/cognitive.db": "core/cognitive.db",
            "nucleus/Z_Microkernel/mesh/data/synapse_registry.db": "core/synapse_registry_mesh.db",
            ".crush/crush.db": "core/crush.db",
        }
        
        for source, target in remaining_dbs.items():
            self._migrate_file(
                source, 
                ProjectPaths.DB_ROOT / target,
                "databases"
            )
    
    def migrate_logs(self):
        """Migrate log files."""
        print("\n" + "=" * 80)
        print("Step 2: Migrating Log Files")
        print("=" * 80)
        
        log_migrations = {
            ".crush/logs/crush.log": ProjectPaths.APP_LOGS / "crush.log",
        }
        
        for source, target in log_migrations.items():
            self._migrate_file(source, target, "logs")
    
    def cleanup_runtime(self):
        """Clean up runtime directories."""
        print("\n" + "=" * 80)
        print("Step 3: Cleaning Runtime Directories")
        print("=" * 80)
        
        # Move PID files
        pid_files = list(ROOT.glob("*.pid"))
        for pid_file in pid_files:
            target = ProjectPaths.PIDS / pid_file.name
            self._migrate_file(str(pid_file.relative_to(ROOT)), target, "runtime")
        
        # Clean old workspaces (keep only recent ones)
        workspaces_dir = ROOT / ".runtime" / "workspaces"
        if workspaces_dir.exists():
            print(f"\n📁 Checking workspaces in {workspaces_dir}")
            for workspace in workspaces_dir.iterdir():
                if workspace.is_dir():
                    # Check if it's old (more than 7 days)
                    mtime = workspace.stat().st_mtime
                    age_days = (datetime.now().timestamp() - mtime) / 86400
                    
                    if age_days > 7:
                        if self.dry_run:
                            print(f"[DRY RUN] Would remove old workspace: {workspace.name} (age: {age_days:.1f} days)")
                        else:
                            try:
                                shutil.rmtree(workspace)
                                print(f"✓ Removed old workspace: {workspace.name} (age: {age_days:.1f} days)")
                                self.stats["runtime"]["cleaned"] += 1
                            except Exception as e:
                                print(f"✗ Failed to remove {workspace.name}: {e}")
                                self.stats["runtime"]["failed"] += 1
                    else:
                        print(f"⊙ Keeping recent workspace: {workspace.name} (age: {age_days:.1f} days)")
                        self.stats["runtime"]["skipped"] += 1
    
    def _migrate_file(self, source: str, target: Path, category: str):
        """Migrate a single file."""
        source_path = ROOT / source
        
        if not source_path.exists():
            print(f"⊙ Source not found (may already be migrated): {source}")
            self.stats[category]["skipped"] += 1
            return
        
        if target.exists():
            print(f"⊙ Target already exists: {target.relative_to(ROOT)}")
            self.stats[category]["skipped"] += 1
            return
        
        # Create target directory
        target.parent.mkdir(parents=True, exist_ok=True)
        
        if self.dry_run:
            print(f"[DRY RUN] Would move: {source} → {target.relative_to(ROOT)}")
            self.stats[category]["migrated"] += 1
            return
        
        try:
            # Move the file
            shutil.move(str(source_path), str(target))
            print(f"✓ Migrated: {source} → {target.relative_to(ROOT)}")
            self.stats[category]["migrated"] += 1
            
            # Also move related files for databases
            if category == "databases":
                for ext in ["-shm", "-wal", "-journal"]:
                    related_source = source_path.parent / f"{source_path.name}{ext}"
                    if related_source.exists():
                        related_target = target.parent / f"{target.name}{ext}"
                        shutil.move(str(related_source), str(related_target))
                        print(f"  ✓ Also moved: {related_source.name}")
        
        except Exception as e:
            print(f"✗ Failed to migrate {source}: {e}")
            self.stats[category]["failed"] += 1
    
    def print_summary(self):
        """Print migration summary."""
        print("\n" + "=" * 80)
        print("Phase 2 Migration Summary")
        print("=" * 80)
        
        for category, stats in self.stats.items():
            print(f"\n{category.upper()}:")
            print(f"  Migrated: {stats.get('migrated', 0) + stats.get('cleaned', 0)}")
            print(f"  Skipped:  {stats['skipped']}")
            print(f"  Failed:   {stats['failed']}")
        
        total_migrated = sum(s.get('migrated', 0) + s.get('cleaned', 0) for s in self.stats.values())
        total_failed = sum(s['failed'] for s in self.stats.values())
        
        print("\n" + "=" * 80)
        if total_failed == 0:
            print(f"✅ Phase 2 Migration Complete! ({total_migrated} items processed)")
        else:
            print(f"⚠️  Phase 2 Migration Completed with {total_failed} failures")
        print("=" * 80)


def main():
    """Main migration function."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Complete Phase 2 migration")
    parser.add_argument("--dry-run", action="store_true", help="Show what would be done")
    args = parser.parse_args()
    
    print("=" * 80)
    print("Phase 2 Migration - Complete Remaining Tasks")
    print("=" * 80)
    
    if args.dry_run:
        print("\n🔍 DRY RUN MODE - No files will be moved\n")
    
    migrator = Phase2Migrator(dry_run=args.dry_run)
    
    # Execute migration steps
    migrator.migrate_remaining_databases()
    migrator.migrate_logs()
    migrator.cleanup_runtime()
    
    # Print summary
    migrator.print_summary()
    
    if not args.dry_run:
        print("\n📋 Next Steps:")
        print("   1. Update code to use ProjectPaths for all file access")
        print("   2. Run tests to verify everything works")
        print("   3. Proceed to Phase 3: Update code references")


if __name__ == "__main__":
    main()
