#!/usr/bin/env python3
"""
Update Path References Script

Automatically updates hardcoded database paths to use ProjectPaths module.
"""
import re
from pathlib import Path
import sys

# Add project root to path
ROOT = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(ROOT))


class PathReferenceUpdater:
    """Update hardcoded paths to use ProjectPaths."""
    
    # Mapping of old paths to ProjectPaths methods
    PATH_MAPPINGS = {
        # Core databases
        r'nucleus/Z-Microkernel/data/sessions\.db': 'ProjectPaths.get_core_db_path("sessions.db")',
        r'nucleus/Z-Microkernel/data/registry\.db': 'ProjectPaths.get_core_db_path("registry.db")',
        r'nucleus/Z-Microkernel/data/synapse_registry\.db': 'ProjectPaths.get_core_db_path("synapse_registry.db")',
        r'nucleus/Z-Microkernel/data/cognitive\.db': 'ProjectPaths.get_core_db_path("cognitive.db")',
        r'nucleus/Z-Microkernel/data/discovery\.db': 'ProjectPaths.get_core_db_path("discovery.db")',
        r'nucleus/Z_Microkernel/mesh/data/synapse_registry\.db': 'ProjectPaths.get_core_db_path("synapse_registry_mesh.db")',
        r'\.crush/crush\.db': 'ProjectPaths.get_core_db_path("crush.db")',
        
        # Organ databases - Economy
        r'organs/D-Economy/data/ACT-metabolic\.db': 'ProjectPaths.get_db_path("economy", "metabolic.db")',
        r'organs/D-Economy/data/starvation_test\.db': 'ProjectPaths.get_db_path("economy", "starvation_test.db")',
        
        # Organ databases - Immunity
        r'organs/D-Immunity/data/audit_log\.db': 'ProjectPaths.get_db_path("immunity", "audit_log.db")',
        r'organs/D-Immunity/data/violations\.db': 'ProjectPaths.get_db_path("immunity", "violations.db")',
        r'organs/D-Immunity/data/traces\.db': 'ProjectPaths.get_db_path("immunity", "traces.db")',
        r'organs/D-Immunity/data/threats\.db': 'ProjectPaths.get_db_path("immunity", "threats.db")',
        
        # Organ databases - Memory
        r'organs/D-Memory/data/ACT-memory\.db': 'ProjectPaths.get_db_path("memory", "memory.db")',
        r'organs/D-Memory/data/nks_graph\.db': 'ProjectPaths.get_db_path("memory", "nks_graph.db")',
        r'organs/D-Memory/data/roles\.db': 'ProjectPaths.get_db_path("memory", "roles.db")',
        r'organs/D-Memory/data/traces\.db': 'ProjectPaths.get_db_path("memory", "traces.db")',
        r'organs/D-Memory/data/fact_graph\.db': 'ProjectPaths.get_db_path("memory", "fact_graph.db")',
        r'organs/D-Memory/data/semantic_index\.db': 'ProjectPaths.get_db_path("memory", "semantic_index.db")',
        
        # Organ databases - Execution
        r'organs/D-Execution/data/tasks\.db': 'ProjectPaths.get_db_path("execution", "tasks.db")',
        r'organs/D-Execution/data/mapping_engine\.db': 'ProjectPaths.get_db_path("execution", "mapping_engine.db")',
        r'organs/D-Execution/data/knowledge_extractor\.db': 'ProjectPaths.get_db_path("execution", "knowledge_extractor.db")',
        r'organs/D-Execution/data/bos_mcp/messages\.db': 'ProjectPaths.get_db_path("execution", "messages.db")',
        r'organs/D-Execution/data/task_state\.db': 'ProjectPaths.get_db_path("execution", "task_state.db")',
        
        # Logs
        r'\.crush/logs/crush\.log': 'ProjectPaths.get_log_path("app", "crush.log")',
    }
    
    def __init__(self, dry_run: bool = False):
        self.dry_run = dry_run
        self.stats = {
            "files_scanned": 0,
            "files_updated": 0,
            "replacements": 0,
            "skipped": 0,
        }
    
    def update_file(self, file_path: Path) -> bool:
        """Update a single Python file."""
        self.stats["files_scanned"] += 1
        
        try:
            content = file_path.read_text(encoding='utf-8')
            original_content = content
            
            # Check if file already imports ProjectPaths
            has_import = 'from nucleus.Z_Microkernel.organs.paths import ProjectPaths' in content
            needs_import = False
            replacements_made = 0
            
            # Apply all path replacements
            for old_pattern, new_path in self.PATH_MAPPINGS.items():
                # Match string literals with the path
                # Pattern: "path" or 'path' or f"...{path}..." or f'...{path}...'
                patterns = [
                    # Simple string literals
                    (rf'(["\'])({old_pattern})\1', lambda m: f'str({new_path})'),
                    # Environment variable defaults
                    (rf'get\([^,]+,\s*["\']({old_pattern})["\']', lambda m: f'get({m.group(0).split(",")[0]}, str({new_path})'),
                ]
                
                for pattern, replacement in patterns:
                    matches = list(re.finditer(pattern, content))
                    if matches:
                        for match in reversed(matches):  # Replace from end to avoid offset issues
                            if callable(replacement):
                                new_text = replacement(match)
                            else:
                                new_text = replacement
                            
                            # Only replace if it's actually a path string
                            if old_pattern in match.group(0):
                                content = content[:match.start()] + new_text + content[match.end():]
                                replacements_made += 1
                                needs_import = True
            
            # If replacements were made and import is needed, add it
            if needs_import and not has_import and replacements_made > 0:
                # Find the best place to add import (after other imports)
                lines = content.split('\n')
                import_insert_idx = 0
                
                # Find last import or from statement
                for i, line in enumerate(lines):
                    if line.startswith('import ') or line.startswith('from '):
                        import_insert_idx = i + 1
                
                # Insert the import
                lines.insert(import_insert_idx, 'from nucleus.Z_Microkernel.organs.paths import ProjectPaths')
                content = '\n'.join(lines)
            
            # Write back if changed
            if content != original_content:
                if self.dry_run:
                    print(f"[DRY RUN] Would update: {file_path.relative_to(ROOT)}")
                    print(f"  Replacements: {replacements_made}")
                else:
                    file_path.write_text(content, encoding='utf-8')
                    print(f"✓ Updated: {file_path.relative_to(ROOT)}")
                    print(f"  Replacements: {replacements_made}")
                
                self.stats["files_updated"] += 1
                self.stats["replacements"] += replacements_made
                return True
            else:
                self.stats["skipped"] += 1
                return False
                
        except Exception as e:
            print(f"✗ Error processing {file_path.relative_to(ROOT)}: {e}")
            return False
    
    def update_all_python_files(self):
        """Update all Python files in the project."""
        print("=" * 80)
        print("Phase 3: Updating Path References")
        print("=" * 80)
        
        if self.dry_run:
            print("\n🔍 DRY RUN MODE - No files will be modified\n")
        
        # Find all Python files
        python_files = []
        for pattern in ['nucleus/**/*.py', 'organs/**/*.py', 'tests/**/*.py', 'bin/**/*.py']:
            python_files.extend(ROOT.glob(pattern))
        
        print(f"\n📁 Found {len(python_files)} Python files to scan\n")
        
        # Update each file
        for py_file in python_files:
            # Skip migration scripts themselves
            if 'migration' in str(py_file):
                continue
            
            self.update_file(py_file)
    
    def print_summary(self):
        """Print update summary."""
        print("\n" + "=" * 80)
        print("Path Reference Update Summary")
        print("=" * 80)
        print(f"\nFiles scanned:  {self.stats['files_scanned']}")
        print(f"Files updated:  {self.stats['files_updated']}")
        print(f"Files skipped:  {self.stats['skipped']}")
        print(f"Total replacements: {self.stats['replacements']}")
        print("=" * 80)
        
        if self.stats['files_updated'] > 0:
            print(f"\n✅ Phase 3 Complete! Updated {self.stats['files_updated']} files")
        else:
            print("\n⊙ No files needed updating")


def main():
    """Main update function."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Update path references to use ProjectPaths")
    parser.add_argument("--dry-run", action="store_true", help="Show what would be done")
    args = parser.parse_args()
    
    updater = PathReferenceUpdater(dry_run=args.dry_run)
    updater.update_all_python_files()
    updater.print_summary()
    
    if not args.dry_run and updater.stats['files_updated'] > 0:
        print("\n📋 Next Steps:")
        print("   1. Run tests to verify everything works: pytest tests/")
        print("   2. Check for any remaining hardcoded paths")
        print("   3. Proceed to Phase 4: Implement automated governance")


if __name__ == "__main__":
    main()
