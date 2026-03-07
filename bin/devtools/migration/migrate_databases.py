#!/usr/bin/env python3
"""
Database Migration Script

Migrates existing database files to the new centralized structure.
"""
import shutil
from pathlib import Path
import sys

# Add project root to path
ROOT = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(ROOT))

from nucleus.Z_Microkernel.organs.paths import ProjectPaths


# Database migration mapping
DB_MIGRATIONS = {
    # Core databases
    "nucleus/Z-Microkernel/data/sessions.db": "core/sessions.db",
    "nucleus/Z-Microkernel/data/registry.db": "core/registry.db",
    "nucleus/Z-Microkernel/data/synapse_registry.db": "core/synapse_registry.db",
    
    # Organ databases
    "organs/D-Economy/data/ACT-metabolic.db": "organs/economy/metabolic.db",
    "organs/D-Economy/data/starvation_test.db": "organs/economy/starvation_test.db",
    
    "organs/D-Immunity/data/audit_log.db": "organs/immunity/audit_log.db",
    "organs/D-Immunity/data/violations.db": "organs/immunity/violations.db",
    "organs/D-Immunity/organs/data/traces.db": "organs/immunity/traces.db",
    
    "organs/D-Memory/data/ACT-memory.db": "organs/memory/memory.db",
    "organs/D-Memory/data/nks_graph.db": "organs/memory/nks_graph.db",
    "organs/D-Memory/data/roles.db": "organs/memory/roles.db",
    "organs/D-Memory/data/traces.db": "organs/memory/traces.db",
    "organs/D-Memory/data/fact_graph.db": "organs/memory/fact_graph.db",
    
    "organs/D-Execution/data/tasks.db": "organs/execution/tasks.db",
    "organs/D-Execution/data/mapping_engine.db": "organs/execution/mapping_engine.db",
    "organs/D-Execution/data/knowledge_extractor.db": "organs/execution/knowledge_extractor.db",
    "organs/D-Execution/data/bos_mcp/messages.db": "organs/execution/messages.db",
}


def migrate_database(source: str, target: str, dry_run: bool = False):
    """Migrate a single database file."""
    source_path = ROOT / source
    target_path = ProjectPaths.DB_ROOT / target
    
    if not source_path.exists():
        print(f"⚠️  Source not found: {source}")
        return False
    
    # Create target directory
    target_path.parent.mkdir(parents=True, exist_ok=True)
    
    if target_path.exists():
        print(f"⚠️  Target already exists: {target}")
        return False
    
    if dry_run:
        print(f"[DRY RUN] Would move: {source} → {target}")
        return True
    
    try:
        # Move the file
        shutil.move(str(source_path), str(target_path))
        print(f"✓ Migrated: {source} → {target}")
        
        # Also move related files (.db-shm, .db-wal, .db-journal)
        for ext in ["-shm", "-wal", "-journal"]:
            related_source = source_path.parent / f"{source_path.name}{ext}"
            if related_source.exists():
                related_target = target_path.parent / f"{target_path.name}{ext}"
                shutil.move(str(related_source), str(related_target))
                print(f"  ✓ Also moved: {related_source.name}")
        
        return True
    except Exception as e:
        print(f"✗ Failed to migrate {source}: {e}")
        return False


def main():
    """Main migration function."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Migrate database files")
    parser.add_argument("--dry-run", action="store_true", help="Show what would be done")
    parser.add_argument("--force", action="store_true", help="Force migration even if target exists")
    args = parser.parse_args()
    
    print("=" * 80)
    print("Database Migration Script")
    print("=" * 80)
    
    if args.dry_run:
        print("\n🔍 DRY RUN MODE - No files will be moved\n")
    
    migrated = 0
    skipped = 0
    failed = 0
    
    for source, target in DB_MIGRATIONS.items():
        result = migrate_database(source, target, dry_run=args.dry_run)
        if result:
            migrated += 1
        elif result is False:
            failed += 1
        else:
            skipped += 1
    
    print("\n" + "=" * 80)
    print(f"Migration Summary:")
    print(f"  Migrated: {migrated}")
    print(f"  Skipped: {skipped}")
    print(f"  Failed: {failed}")
    print("=" * 80)
    
    if not args.dry_run and migrated > 0:
        print("\n✅ Migration complete!")
        print("   Next steps:")
        print("   1. Update code to use ProjectPaths.get_db_path()")
        print("   2. Run tests to verify everything works")
        print("   3. Commit the changes")


if __name__ == "__main__":
    main()
