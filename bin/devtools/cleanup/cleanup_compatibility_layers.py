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
# Cleanup Compatibility Layers ≡ Module
# 内涵 ≝ {Cleanup, Compatibility, Layers}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, CleanupCompatibilityLayers)}
# 功能 ⊢ {Cleanup_Compatibility, Compatibility_Layers, Layers_Init}
# =============================================================================

"""
Cleanup Compatibility Layers

This script removes all compatibility layers and updates code to use new APIs.
"""
from pathlib import Path
import sys
import re

# Project root
ROOT = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(ROOT))


class CompatibilityLayerCleaner:
    """Clean up compatibility layers."""
    
    def __init__(self, dry_run: bool = True):
        self.dry_run = dry_run
        self.updates = []
        
    def update_uri_compatibility(self):
        """Remove URI compatibility layer and update usages."""
        print("\n🔧 Cleaning URI Compatibility Layer...")
        
        # 1. Remove LegacyRouterAdapter from compatibility.py
        compat_file = ROOT / "nucleus/Z-Microkernel/organs/uri/compatibility.py"
        if compat_file.exists():
            content = compat_file.read_text(encoding='utf-8')
            
            # Remove deprecated decorator
            content = re.sub(
                r'def deprecated\(func\):.*?return wrapper\n\n',
                '',
                content,
                flags=re.DOTALL
            )
            
            # Remove LegacyRouterAdapter class
            content = re.sub(
                r'class LegacyRouterAdapter:.*?(?=class UnifiedURIRouter:)',
                '',
                content,
                flags=re.DOTALL
            )
            
            # Remove COMPATIBILITY_CONFIG
            content = re.sub(
                r'COMPATIBILITY_CONFIG = \{[^}]+\}\n\n',
                '',
                content,
                flags=re.DOTALL
            )
            
            # Remove compatibility imports from __init__.py
            init_file = ROOT / "nucleus/Z-Microkernel/organs/uri/__init__.py"
            if init_file.exists():
                init_content = init_file.read_text(encoding='utf-8')
                init_content = re.sub(r'COMPATIBILITY_CONFIG,\s*', '', init_content)
                init_content = re.sub(r'LegacyRouterAdapter,\s*', '', init_content)
                init_content = re.sub(r'deprecated,\s*', '', init_content)
                init_content = re.sub(r'"COMPATIBILITY_CONFIG",\s*', '', init_content)
                init_content = re.sub(r'"LegacyRouterAdapter",\s*', '', init_content)
                init_content = re.sub(r'"deprecated",\s*', '', init_content)
                
                if not self.dry_run:
                    init_file.write_text(init_content, encoding='utf-8')
                print(f"  ✓ Updated: {init_file.relative_to(ROOT)}")
            
            if not self.dry_run:
                compat_file.write_text(content, encoding='utf-8')
            print(f"  ✓ Cleaned: {compat_file.relative_to(ROOT)}")
    
    def update_storage_provider(self):
        """Remove deprecated get_connection method and update usages."""
        print("\n🔧 Cleaning Storage Provider Compatibility...")
        
        # Files to update
        files_to_update = [
            "nucleus/Z-Microkernel/mesh/discovery/distributed_discovery.py",
            "nucleus/Z-Microkernel/infrastructure/storage/persistence_provider.py",
            "nucleus/Z_Microkernel/infrastructure/storage/persistence_provider.py",
            "nucleus/Z_Microkernel/mesh/discovery/distributed_discovery.py",
            "organs/D_Economy/organs/economic_governor.py",
            "organs/D_Economy/organs/nectar_engine.py",
            "organs/D_Economy/organs/energy_ledger.py",
            "organs/D_Immunity/organs/immunity_guard.py",
            "organs/D_Memory/organs/role_runtime_state.py",
            "organs/D-Economy/organs/economic_governor.py",
            "organs/D-Economy/organs/nectar_engine.py",
            "organs/D-Economy/organs/energy_ledger.py",
            "organs/D-Immunity/organs/immunity_guard.py",
            "organs/D-Memory/organs/role_runtime_state.py",
            "tests/chaos/test_metabolic_starvation.py",
            "tests/chaos/test_immune_auto_heal.py",
            "tests/chaos/test_db_wal_chaos.py",
            "tests/e2e/test_omni_evolution_full_cycle.py",
        ]
        
        for file_path in files_to_update:
            full_path = ROOT / file_path
            if not full_path.exists():
                continue
            
            content = full_path.read_text(encoding='utf-8')
            original = content
            
            # Replace PersistenceProvider.get_connection with get_relational_provider
            content = re.sub(
                r'PersistenceProvider\.get_connection\(([^)]+)\)',
                r'get_relational_provider(\1).connect(); provider.connection',
                content
            )
            
            # Simpler replacement for with statements
            content = re.sub(
                r'with PersistenceProvider\.get_connection\(([^)]+)\) as conn:',
                r'provider = get_relational_provider(\1)\n        provider.connect()\n        with provider.connection as conn:',
                content
            )
            
            # Add import if needed
            if 'get_relational_provider' in content and 'from nucleus.Z_Microkernel.infrastructure.storage.persistence_provider import get_relational_provider' not in content:
                # Find the import section
                import_match = re.search(r'(from nucleus\.Z_Microkernel\..*?import.*?\n)', content)
                if import_match:
                    insert_pos = import_match.end()
                    content = content[:insert_pos] + 'from nucleus.Z_Microkernel.infrastructure.storage.persistence_provider import get_relational_provider\n' + content[insert_pos:]
            
            if content != original:
                if not self.dry_run:
                    full_path.write_text(content, encoding='utf-8')
                print(f"  ✓ Updated: {full_path.relative_to(ROOT)}")
                self.updates.append(str(full_path.relative_to(ROOT)))
        
        # Remove deprecated method from persistence_provider.py
        provider_files = [
            "nucleus/Z-Microkernel/infrastructure/storage/persistence_provider.py",
            "nucleus/Z_Microkernel/infrastructure/storage/persistence_provider.py",
        ]
        
        for provider_file in provider_files:
            full_path = ROOT / provider_file
            if not full_path.exists():
                continue
            
            content = full_path.read_text(encoding='utf-8')
            
            # Remove the deprecated get_connection method
            content = re.sub(
                r'    @staticmethod\s+def get_connection\(.*?\):.*?""".*?""".*?provider\.connect\(\).*?return provider\.connection\n\n',
                '',
                content,
                flags=re.DOTALL
            )
            
            if not self.dry_run:
                full_path.write_text(content, encoding='utf-8')
            print(f"  ✓ Removed deprecated method from: {full_path.relative_to(ROOT)}")
    
    def update_role_permissions(self):
        """Remove deprecated strict parameter from get_permissions."""
        print("\n🔧 Cleaning Role Permissions Compatibility...")
        
        # Update role.py to remove strict parameter handling
        role_file = ROOT / "nucleus/interfaces/role.py"
        if role_file.exists():
            content = role_file.read_text(encoding='utf-8')
            
            # Remove the strict parameter warning
            content = re.sub(
                r'        if kwargs\.get\("strict"\):.*?            \)\n',
                '',
                content,
                flags=re.DOTALL
            )
            
            # Update docstring to remove strict parameter mention
            content = re.sub(
                r'        \.\. deprecated:: \*strict\* kwarg.*?            silently ignored\..*?\n\n',
                '',
                content,
                flags=re.DOTALL
            )
            
            if not self.dry_run:
                role_file.write_text(content, encoding='utf-8')
            print(f"  ✓ Cleaned: {role_file.relative_to(ROOT)}")
        
        # Update test file to remove strict parameter tests
        test_file = ROOT / "tests/unit/nucleus/interfaces/test_role.py"
        if test_file.exists():
            content = test_file.read_text(encoding='utf-8')
            
            # Remove strict parameter from test calls
            content = re.sub(r', strict=True', '', content)
            content = re.sub(r', strict=False', '', content)
            content = re.sub(r'strict=True', '', content)
            content = re.sub(r'strict=False', '', content)
            
            # Remove test methods for strict parameter
            content = re.sub(
                r'    def test_strict_.*?(?=    def test_|\Z)',
                '',
                content,
                flags=re.DOTALL
            )
            
            if not self.dry_run:
                test_file.write_text(content, encoding='utf-8')
            print(f"  ✓ Updated: {test_file.relative_to(ROOT)}")
    
    def generate_report(self):
        """Generate cleanup report."""
        print("\n" + "=" * 80)
        print("COMPATIBILITY LAYERS CLEANUP REPORT")
        print("=" * 80)
        
        print(f"\nFiles updated: {len(self.updates)}")
        
        if self.dry_run:
            print("\n⚠️  DRY RUN MODE - No changes were made")
            print("Run with --execute to apply changes")
        else:
            print("\n✅ Changes applied successfully")
        
        print("\n" + "=" * 80)
    
    def run(self):
        """Run the cleanup process."""
        print("=" * 80)
        print("COMPATIBILITY LAYERS CLEANUP")
        print("=" * 80)
        
        if self.dry_run:
            print("\n⚠️  Running in DRY RUN mode")
        else:
            print("\n⚠️  Running in EXECUTE mode - changes will be applied!")
        
        self.update_uri_compatibility()
        self.update_storage_provider()
        self.update_role_permissions()
        self.generate_report()


def main():
    """Main cleanup function."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Clean up compatibility layers")
    parser.add_argument(
        "--execute",
        action="store_true",
        help="Execute the cleanup (default is dry-run)"
    )
    
    args = parser.parse_args()
    
    cleaner = CompatibilityLayerCleaner(dry_run=not args.execute)
    cleaner.run()


if __name__ == "__main__":
    main()
