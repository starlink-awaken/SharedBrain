#!/usr/bin/env python3
"""
Migration Script for O3 Microkernel Refactor

This script migrates existing microkernel organs to their respective D-Domains
according to the O3 microkernel refactor plan.
"""

import os
import shutil
from pathlib import Path


def create_domain_structure():
    """Create the directory structure for D-Domains."""
    domains = ["D-Execution", "D-Immunity", "D-Memory", "D-Economy", "D-Genesis"]

    for domain in domains:
        domain_path = Path(f"organs/{domain}")
        organs_path = domain_path / "organs"

        # Create domain directory structure
        domain_path.mkdir(exist_ok=True)
        organs_path.mkdir(exist_ok=True)

        # Create standard subdirectories
        (domain_path / "tests").mkdir(exist_ok=True)
        (domain_path / "rules").mkdir(exist_ok=True)
        (domain_path / "data").mkdir(exist_ok=True)

        print(f"Created domain structure for {domain}")


def migrate_organs():
    """Migrate organs to appropriate D-Domains based on their functionality."""

    # Mapping of organs to their target domains
    organ_mapping = {
        # Execution-related organs -> D-Execution
        "harness_controller.py": "D-Execution",
        "distributed_message_janitor.py": "D-Execution",
        "message_janitor.py": "D-Execution",
        "workflow_engine_v4.py": "D-Execution",
        "arbitrator.py": "D-Execution",
        "capability_matcher.py": "D-Execution",
        "crystallization_engine.py": "D-Execution",
        "ils_defaults.py": "D-Execution",
        "ils_engine.py": "D-Execution",
        "ils_plugins.py": "D-Execution",
        "ils_types.py": "D-Execution",
        "semantic_index.py": "D-Execution",
        "semantic_matcher.py": "D-Execution",
        "universal_worker.py": "D-Execution",
        "worker_abstraction.py": "D-Execution",
        "worker_profile.py": "D-Execution",
        "worker_registry.py": "D-Execution",
        "a2a_protocol.py": "D-Execution",  # symlink
        "agent_daemon_base.py": "D-Execution",  # symlink
        "archetype_distiller.py": "D-Execution",  # symlink
        "bootloader.py": "D-Execution",  # symlink
        "capability_registry.py": "D-Execution",  # symlink
        "compute_harvester.py": "D-Execution",  # symlink
        "copilot_worker.py": "D-Execution",  # symlink
        "env_resolver.py": "D-Execution",  # symlink
        "gemini_worker.py": "D-Execution",  # symlink
        "kiro_adapter.py": "D-Execution",  # symlink
        "leviathan_dashboard.py": "D-Execution",  # symlink
        "llm_adapter.py": "D-Execution",  # symlink
        "opencode_worker.py": "D-Execution",  # symlink
        "refinement_daemon.py": "D-Execution",  # symlink
        "synapse_hub.py": "D-Execution",  # symlink

        # Immunity/Security-related organs -> D-Immunity
        "cognitive_gateway.py": "D-Immunity",
        "_shield_mixin.py": "D-Immunity",
        "_witness_mixin.py": "D-Immunity",
        "bayesian_updater.py": "D-Immunity",
        "health_check.py": "D-Immunity",
        "persistent_rate_limiter.py": "D-Immunity",
        "redis_backends.py": "D-Immunity",
        "resource_lock.py": "D-Immunity",
        "metabolic_lock.py": "D-Immunity",

        # Memory-related organs -> D-Memory
        "output_reshaper.py": "D-Memory",  # symlink to new core module
        "config.py": "D-Memory",

        # Economy-related organs -> D-Economy
        "metabolic_watchdog.py": "D-Economy",

        # Genesis-related organs -> D-Genesis
        "primordial_toolkit.py": "D-Genesis",  # symlink
    }

    source_dir = Path("nucleus/Z-Microkernel/organs")
    moved_files = []

    for organ_file, target_domain in organ_mapping.items():
        source_file = source_dir / organ_file

        if source_file.exists():
            target_dir = Path(f"organs/{target_domain}/organs")
            target_file = target_dir / organ_file

            # Handle symlinks specially
            if source_file.is_symlink():
                # Copy the symlink itself, not the target
                if target_file.exists():
                    target_file.unlink()  # Remove existing file
                target_file.symlink_to(source_file.readlink())
            else:
                # Move regular files
                if target_file.exists():
                    target_file.unlink()  # Remove existing file before moving
                shutil.move(str(source_file), str(target_file))

            moved_files.append((organ_file, target_domain))
            print(f"Migrated {organ_file} -> organs/{target_domain}/organs/")
        else:
            print(f"Warning: {organ_file} not found in source directory")

    return moved_files


def update_imports_and_references(moved_files):
    """Update import statements and references in remaining files."""
    print("Updating import statements and references...")

    # Update core modules to use new domain structure
    core_modules_dir = Path("nucleus/Z-Microkernel/core")

    for core_module in core_modules_dir.glob("*.py"):
        content = core_module.read_text(encoding='utf-8')

        # Update imports for moved organs
        for moved_file, target_domain in moved_files:
            organ_name = moved_file.replace('.py', '')
            # Replace import references
            content = content.replace(
                f"from nucleus.Z_Microkernel.organs.{organ_name}",
                f"from organs.{target_domain}.organs.{organ_name}"
            ).replace(
                f"import {organ_name}",
                f"from organs.{target_domain}.organs import {organ_name}"
            )

        # Write updated content back
        core_module.write_text(content, encoding='utf-8')

    print("Updated core module imports")


def create_migration_report(moved_files):
    """Create a report of the migration."""
    report_content = f"""# Migration Report for O3 Microkernel Refactor

## Overview
This report details the migration of microkernel organs to their respective D-Domains
as part of the O3 microkernel refactor plan.

## Migrated Organs

The following organs were successfully migrated:

| Organ File | Target Domain |
|------------|---------------|
"""

    for organ_file, target_domain in moved_files:
        report_content += f"| {organ_file} | {target_domain} |\n"

    report_content += """

## Remaining Organs
The following organs remain in the microkernel as core components:
- URIRouter (now in core/uri_router.py)
- KernelCore (new in core/kernel_core.py)
- SovereignShield (new in core/sovereign_shield.py)
- MetabolicMonitor (new in core/metabolic_monitor.py)
- OutputReshaper (now in core/output_reshaper.py)
- SnapshotManager (new in core/snapshot_manager.py)
- SystemLogger (new in core/system_logger.py)
- MetricsCollector (new in core/metrics_collector.py)
- ConfigLoader (new in core/config_loader.py)
- SecurityManager (new in core/security_manager.py)
- DomainBusClient (new in core/domain_bus_client.py)
- HealthMonitor (new in core/health_monitor.py)

## Next Steps
1. Update all inter-domain communication to use the DomainBusClient
2. Verify all functionality still works correctly
3. Update tests to reflect new structure
4. Document the new architecture
"""

    report_path = Path("MIGRATION_REPORT.md")
    report_path.write_text(report_content, encoding='utf-8')
    print(f"Migration report created at {report_path}")


def main():
    print("Starting O3 Microkernel Refactor Migration...")

    # Step 1: Create domain structure
    print("\n1. Creating domain structure...")
    create_domain_structure()

    # Step 2: Migrate organs
    print("\n2. Migrating organs to appropriate domains...")
    moved_files = migrate_organs()

    # Step 3: Update imports and references
    print("\n3. Updating import statements and references...")
    update_imports_and_references(moved_files)

    # Step 4: Create migration report
    print("\n4. Creating migration report...")
    create_migration_report(moved_files)

    print(f"\nMigration completed! {len(moved_files)} organs were migrated.")


if __name__ == "__main__":
    main()