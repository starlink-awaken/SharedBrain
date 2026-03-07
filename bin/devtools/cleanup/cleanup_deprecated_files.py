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
# Cleanup Deprecated Files ≡ Module
# 内涵 ≝ {Cleanup, Deprecated, Files}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, CleanupDeprecatedFiles)}
# 功能 ⊢ {Cleanup_Deprecated, Deprecated_Files, Files_Init}
# =============================================================================

"""
Cleanup Deprecated Files

This script removes all deprecated redirect files and updates imports throughout the codebase.
"""
from pathlib import Path
import sys
import re
from typing import List, Dict, Tuple

# Project root
ROOT = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(ROOT))


# Deprecated files to remove
DEPRECATED_FILES = [
    # Config redirects
    "nucleus/Z-Microkernel/config/__init__.py",
    "nucleus/Z-Microkernel/config/harness_config.py",
    "nucleus/Z_Microkernel/config/__init__.py",
    
    # Logging redirects
    "nucleus/Z-Microkernel/logging/__init__.py",
    "nucleus/Z_Microkernel/logging/__init__.py",
    
    # Metrics redirects
    "nucleus/Z-Microkernel/metrics/__init__.py",
    "nucleus/Z_Microkernel/metrics/__init__.py",
    
    # Security redirects
    "nucleus/Z-Microkernel/security/__init__.py",
    
    # Shared/Router redirects
    "nucleus/Z-Microkernel/shared/__init__.py",
    "nucleus/Z-Microkernel/shared/router/__init__.py",
    
    # Interfaces redirects
    "nucleus/Z-Microkernel/interfaces/__init__.py",
    "nucleus/Z-Microkernel/interfaces/storage/__init__.py",
    "nucleus/Z_Microkernel/interfaces/__init__.py",
    "nucleus/Z_Microkernel/interfaces/storage/__init__.py",
]

# Import mapping: old -> new
IMPORT_MAPPINGS = {
    # Config
    r"from nucleus\.Z_Microkernel\.config\.harness_config import": 
        "from nucleus.Z_Microkernel.infrastructure.config.harness_config import",
    r"from nucleus\.Z_Microkernel\.config import": 
        "from nucleus.Z_Microkernel.infrastructure.config import",
    r"from nucleus\.Z-Microkernel\.config\.harness_config import": 
        "from nucleus.Z_Microkernel.infrastructure.config.harness_config import",
    r"from nucleus\.Z-Microkernel\.config import": 
        "from nucleus.Z_Microkernel.infrastructure.config import",
    
    # Logging
    r"from nucleus\.Z_Microkernel\.logging import": 
        "from nucleus.Z_Microkernel.infrastructure.monitoring import",
    r"from nucleus\.Z-Microkernel\.logging import": 
        "from nucleus.Z_Microkernel.infrastructure.monitoring import",
    
    # Metrics
    r"from nucleus\.Z_Microkernel\.metrics import": 
        "from nucleus.Z_Microkernel.infrastructure.monitoring import",
    r"from nucleus\.Z-Microkernel\.metrics import": 
        "from nucleus.Z_Microkernel.infrastructure.monitoring import",
    
    # Security
    r"from nucleus\.Z_Microkernel\.security import": 
        "from nucleus.Z_Microkernel.syscall.security import",
    r"from nucleus\.Z-Microkernel\.security import": 
        "from nucleus.Z_Microkernel.syscall.security import",
    
    # Shared/Router
    r"from nucleus\.Z_Microkernel\.shared\.router import": 
        "from nucleus.Z_Microkernel.mesh.routing import",
    r"from nucleus\.Z-Microkernel\.shared\.router import": 
        "from nucleus.Z_Microkernel.mesh.routing import",
    r"from nucleus\.Z_Microkernel\.shared import router": 
        "from nucleus.Z_Microkernel.mesh import routing as router",
    r"from nucleus\.Z-Microkernel\.shared import router": 
        "from nucleus.Z_Microkernel.mesh import routing as router",
    
    # Interfaces
    r"from nucleus\.Z_Microkernel\.interfaces\.storage import": 
        "from nucleus.interfaces.microkernel.storage import",
    r"from nucleus\.Z-Microkernel\.interfaces\.storage import": 
        "from nucleus.interfaces.microkernel.storage import",
    r"from nucleus\.Z_Microkernel\.interfaces import": 
        "from nucleus.interfaces.microkernel import",
    r"from nucleus\.Z-Microkernel\.interfaces import": 
        "from nucleus.interfaces.microkernel import",
}


class DeprecatedFileCleaner:
    """Clean up deprecated files and update imports."""
    
    def __init__(self, dry_run: bool = True):
        self.dry_run = dry_run
        self.files_to_delete = []
        self.files_to_update = []
        self.import_updates = []
        
    def scan_deprecated_files(self):
        """Scan for deprecated files."""
        print("\n📁 Scanning for deprecated files...")
        
        for file_path in DEPRECATED_FILES:
            full_path = ROOT / file_path
            if full_path.exists():
                self.files_to_delete.append(full_path)
                print(f"  Found: {file_path}")
        
        print(f"\n✓ Found {len(self.files_to_delete)} deprecated files")
    
    def scan_import_usage(self):
        """Scan for files using deprecated imports."""
        print("\n🔍 Scanning for deprecated import usage...")
        
        # Scan all Python files
        python_files = list(ROOT.glob("**/*.py"))
        
        for py_file in python_files:
            # Skip deprecated files themselves
            if py_file in self.files_to_delete:
                continue
            
            # Skip __pycache__ and .git
            if "__pycache__" in str(py_file) or ".git" in str(py_file):
                continue
            
            try:
                content = py_file.read_text(encoding='utf-8')
                
                # Check for deprecated imports
                for old_pattern, new_import in IMPORT_MAPPINGS.items():
                    if re.search(old_pattern, content):
                        self.files_to_update.append(py_file)
                        self.import_updates.append((py_file, old_pattern, new_import))
                        break
            except Exception as e:
                print(f"  ⚠️ Error reading {py_file}: {e}")
        
        print(f"\n✓ Found {len(self.files_to_update)} files with deprecated imports")
    
    def update_imports(self):
        """Update deprecated imports to new locations."""
        print("\n📝 Updating imports...")
        
        updated_count = 0
        
        for py_file, old_pattern, new_import in self.import_updates:
            try:
                content = py_file.read_text(encoding='utf-8')
                original_content = content
                
                # Replace the import
                content = re.sub(old_pattern, new_import, content)
                
                if content != original_content:
                    if not self.dry_run:
                        py_file.write_text(content, encoding='utf-8')
                    
                    updated_count += 1
                    print(f"  ✓ Updated: {py_file.relative_to(ROOT)}")
            
            except Exception as e:
                print(f"  ✗ Error updating {py_file}: {e}")
        
        print(f"\n✓ Updated {updated_count} files")
    
    def delete_deprecated_files(self):
        """Delete deprecated files."""
        print("\n🗑️  Deleting deprecated files...")
        
        deleted_count = 0
        
        for file_path in self.files_to_delete:
            try:
                if not self.dry_run:
                    file_path.unlink()
                
                deleted_count += 1
                print(f"  ✓ Deleted: {file_path.relative_to(ROOT)}")
            
            except Exception as e:
                print(f"  ✗ Error deleting {file_path}: {e}")
        
        print(f"\n✓ Deleted {deleted_count} files")
    
    def cleanup_empty_directories(self):
        """Remove empty directories left after file deletion."""
        print("\n🧹 Cleaning up empty directories...")
        
        # Directories that might be empty after cleanup
        potential_empty_dirs = [
            ROOT / "nucleus/Z-Microkernel/config",
            ROOT / "nucleus/Z-Microkernel/logging",
            ROOT / "nucleus/Z-Microkernel/metrics",
            ROOT / "nucleus/Z-Microkernel/security",
            ROOT / "nucleus/Z-Microkernel/shared/router",
            ROOT / "nucleus/Z-Microkernel/shared",
            ROOT / "nucleus/Z-Microkernel/interfaces/storage",
            ROOT / "nucleus/Z-Microkernel/interfaces",
            ROOT / "nucleus/Z_Microkernel/config",
            ROOT / "nucleus/Z_Microkernel/logging",
            ROOT / "nucleus/Z_Microkernel/metrics",
            ROOT / "nucleus/Z_Microkernel/interfaces/storage",
            ROOT / "nucleus/Z_Microkernel/interfaces",
        ]
        
        removed_count = 0
        
        for dir_path in potential_empty_dirs:
            if dir_path.exists() and dir_path.is_dir():
                # Check if directory is empty (no files, only __pycache__ allowed)
                contents = list(dir_path.iterdir())
                non_cache_contents = [c for c in contents if c.name != "__pycache__"]
                
                if not non_cache_contents:
                    try:
                        # Remove __pycache__ if exists
                        pycache = dir_path / "__pycache__"
                        if pycache.exists():
                            import shutil
                            if not self.dry_run:
                                shutil.rmtree(pycache)
                        
                        # Remove the directory
                        if not self.dry_run:
                            dir_path.rmdir()
                        
                        removed_count += 1
                        print(f"  ✓ Removed empty directory: {dir_path.relative_to(ROOT)}")
                    
                    except Exception as e:
                        print(f"  ⚠️ Could not remove {dir_path}: {e}")
        
        print(f"\n✓ Removed {removed_count} empty directories")
    
    def generate_report(self):
        """Generate cleanup report."""
        print("\n" + "=" * 80)
        print("DEPRECATED FILES CLEANUP REPORT")
        print("=" * 80)
        
        print(f"\nFiles to delete: {len(self.files_to_delete)}")
        print(f"Files to update: {len(self.files_to_update)}")
        print(f"Import updates: {len(self.import_updates)}")
        
        if self.dry_run:
            print("\n⚠️  DRY RUN MODE - No changes were made")
            print("Run with --execute to apply changes")
        else:
            print("\n✅ Changes applied successfully")
        
        print("\n" + "=" * 80)
    
    def run(self):
        """Run the cleanup process."""
        print("=" * 80)
        print("DEPRECATED FILES CLEANUP")
        print("=" * 80)
        
        if self.dry_run:
            print("\n⚠️  Running in DRY RUN mode")
        else:
            print("\n⚠️  Running in EXECUTE mode - changes will be applied!")
        
        self.scan_deprecated_files()
        self.scan_import_usage()
        self.update_imports()
        self.delete_deprecated_files()
        self.cleanup_empty_directories()
        self.generate_report()


def main():
    """Main cleanup function."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Clean up deprecated files")
    parser.add_argument(
        "--execute",
        action="store_true",
        help="Execute the cleanup (default is dry-run)"
    )
    
    args = parser.parse_args()
    
    cleaner = DeprecatedFileCleaner(dry_run=not args.execute)
    cleaner.run()


if __name__ == "__main__":
    main()
