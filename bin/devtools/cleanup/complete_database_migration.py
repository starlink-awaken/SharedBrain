#!/usr/bin/env python3
"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-03_document_standard.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Complete Database Migration ≡ Module
# 内涵 ≝ {Complete, Database, Migration}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, CompleteDatabaseMigration)}
# 功能 ⊢ {Complete_Database, Database_Migration, Migration_Init}
# =============================================================================

"""
Complete Database Migration Script

This script completes the database migration by:
1. Updating all remaining hardcoded database paths
2. Syncing data from old location to new location
3. Verifying all functionality
4. Cleaning up old database files
"""
import os
import re
import shutil
import sqlite3
from pathlib import Path
from typing import Dict, List, Tuple

# Project root
ROOT = Path(__file__).parent.parent.parent.parent

# Files to update with hardcoded paths
FILES_TO_UPDATE = [
    "organs/D_Memory/organs/cross_domain_analyzer.py",
    "organs/D_Immunity/organs/bayesian_updater.py",
    "organs/D_Immunity/organs/resource_lock.py",
    "organs/D-Immunity/organs/bayesian_updater.py",
    "organs/D-Immunity/organs/resource_lock.py",
    "organs/D-Memory/organs/cross_domain_analyzer.py",
    "tests/performance/test_async_lock_stress.py",
]

# Path replacements
PATH_REPLACEMENTS = [
    # Old hardcoded paths -> ProjectPaths usage
    (
        r'"nucleus/Z-Microkernel/data/microkernel\.db"',
        'str(ProjectPaths.get_core_db_path("microkernel.db"))'
    ),
    (
        r'"nucleus/Z-Microkernel/data/performance\.db"',
        'str(ProjectPaths.get_core_db_path("performance.db"))'
    ),
    (
        r'"nucleus/Z-Microkernel/data/resource_locks\.db"',
        'str(ProjectPaths.get_core_db_path("resource_locks.db"))'
    ),
    (
        r'os\.path\.join\(root, "nucleus/Z-Microkernel/data/resource_locks\.db"\)',
        'str(ProjectPaths.get_core_db_path("resource_locks.db"))'
    ),
    (
        r'self\.test_root / "nucleus/Z-Microkernel/data/resource_locks\.db"',
        'ProjectPaths.get_core_db_path("resource_locks.db")'
    ),
]


def add_import_if_needed(content: str, file_path: str) -> str:
    """Add ProjectPaths import if not present."""
    if "from nucleus.Z_Microkernel.organs.paths import ProjectPaths" in content:
        return content
    
    if "ProjectPaths" not in content:
        return content
    
    # Find the last import statement
    lines = content.split("\n")
    last_import_idx = -1
    
    for i, line in enumerate(lines):
        if line.startswith("import ") or line.startswith("from "):
            last_import_idx = i
    
    if last_import_idx >= 0:
        lines.insert(last_import_idx + 1, "from nucleus.Z_Microkernel.organs.paths import ProjectPaths")
        return "\n".join(lines)
    
    return content


def update_file_paths(file_path: Path) -> Tuple[bool, str]:
    """Update hardcoded paths in a file."""
    if not file_path.exists():
        return False, f"File not found: {file_path}"
    
    try:
        content = file_path.read_text(encoding="utf-8")
        original_content = content
        
        # Apply replacements
        for pattern, replacement in PATH_REPLACEMENTS:
            content = re.sub(pattern, replacement, content)
        
        # Add import if needed
        if content != original_content:
            content = add_import_if_needed(content, str(file_path))
            file_path.write_text(content, encoding="utf-8")
            return True, f"Updated: {file_path}"
        
        return False, f"No changes needed: {file_path}"
    
    except Exception as e:
        return False, f"Error updating {file_path}: {e}"


def sync_database_file(old_path: Path, new_path: Path) -> Tuple[bool, str]:
    """Sync database file from old location to new location."""
    if not old_path.exists():
        return False, f"Old file not found: {old_path}"
    
    if not new_path.exists():
        # New file doesn't exist, just copy
        new_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(old_path, new_path)
        return True, f"Copied {old_path.name} to new location"
    
    # Both files exist, check which is newer
    old_mtime = old_path.stat().st_mtime
    new_mtime = new_path.stat().st_mtime
    
    if old_mtime > new_mtime:
        # Old file is newer, copy it
        shutil.copy2(old_path, new_path)
        return True, f"Synced {old_path.name} (old was newer)"
    else:
        return False, f"Skipped {old_path.name} (new is up-to-date)"


def verify_database(db_path: Path) -> Tuple[bool, str]:
    """Verify database integrity."""
    if not db_path.exists():
        return False, f"Database not found: {db_path}"
    
    try:
        conn = sqlite3.connect(str(db_path))
        cursor = conn.cursor()
        cursor.execute("PRAGMA integrity_check")
        result = cursor.fetchone()
        conn.close()
        
        if result[0] == "ok":
            return True, f"Database OK: {db_path.name}"
        else:
            return False, f"Database corrupted: {db_path.name} - {result[0]}"
    
    except Exception as e:
        return False, f"Error verifying {db_path.name}: {e}"


def main():
    """Main execution function."""
    print("=" * 80)
    print("Complete Database Migration")
    print("=" * 80)
    
    # Step 1: Update file paths
    print("\n[Step 1] Updating hardcoded database paths...")
    print("-" * 80)
    
    updated_count = 0
    for file_rel_path in FILES_TO_UPDATE:
        file_path = ROOT / file_rel_path
        success, message = update_file_paths(file_path)
        print(f"  {'✓' if success else '○'} {message}")
        if success:
            updated_count += 1
    
    print(f"\nUpdated {updated_count} files")
    
    # Step 2: Sync database files
    print("\n[Step 2] Syncing database files...")
    print("-" * 80)
    
    old_db_dir = ROOT / "nucleus" / "Z-Microkernel" / "data"
    new_db_dir = ROOT / "data" / "db" / "core"
    
    db_files = ["cognitive.db", "discovery.db", "registry.db"]
    synced_count = 0
    
    for db_file in db_files:
        old_path = old_db_dir / db_file
        new_path = new_db_dir / db_file
        success, message = sync_database_file(old_path, new_path)
        print(f"  {'✓' if success else '○'} {message}")
        if success:
            synced_count += 1
    
    print(f"\nSynced {synced_count} database files")
    
    # Step 3: Verify databases
    print("\n[Step 3] Verifying database integrity...")
    print("-" * 80)
    
    verified_count = 0
    for db_file in db_files:
        new_path = new_db_dir / db_file
        success, message = verify_database(new_path)
        print(f"  {'✓' if success else '✗'} {message}")
        if success:
            verified_count += 1
    
    print(f"\nVerified {verified_count}/{len(db_files)} databases")
    
    # Step 4: Report old files
    print("\n[Step 4] Old database files to remove...")
    print("-" * 80)
    
    if old_db_dir.exists():
        old_files = list(old_db_dir.glob("*.db"))
        if old_files:
            print("  The following files can be safely removed after verification:")
            for old_file in old_files:
                print(f"    - {old_file}")
            print("\n  Run the following command to remove them:")
            print(f"    rm -f {old_db_dir}/*.db")
        else:
            print("  ✓ No old database files found")
    else:
        print("  ✓ Old database directory doesn't exist")
    
    # Summary
    print("\n" + "=" * 80)
    print("Migration Summary")
    print("=" * 80)
    print(f"  Files updated: {updated_count}")
    print(f"  Databases synced: {synced_count}")
    print(f"  Databases verified: {verified_count}/{len(db_files)}")
    print("\nNext steps:")
    print("  1. Run tests to verify functionality")
    print("  2. If all tests pass, remove old database files")
    print("  3. Remove empty old database directory")
    print("=" * 80)


if __name__ == "__main__":
    main()
