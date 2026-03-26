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

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Architecture Cleanup ≡ Module
# 内涵 ≝ {Architecture, Cleanup}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, ArchitectureCleanup)}
# 功能 ⊢ {Architecture_Cleanup, Init_Architecture, Validate_Cleanup}
# =============================================================================

# Type: Script
# Status: Active
# Version: 1.0.0
# Owner: '@Architect'
# Layer: Scripts
# Summary: 'Main entry point for architecture cleanup operations'
#
# Architecture cleanup tool for SharedBrain B-OS.
#
# Executes phased cleanup operations (P0 → P1 → P2) to achieve 100% compliance
# with Microkernel Fractal Axioms.
#
# Usage:
#     # Dry-run mode (no changes, just report)
#     python3 scripts/architecture_cleanup.py --dry-run
#
#     # Execute P0 operations only
#     python3 scripts/architecture_cleanup.py --phase P0
#
#     # Execute all phases
#     python3 scripts/architecture_cleanup.py --all
#
#     # Execute with verbose logging
#     python3 scripts/architecture_cleanup.py --all --verbose

import argparse
import logging
import sys
from pathlib import Path

try:
    from cleanup_package.config_loader import ConfigLoader
    from cleanup_package.models import Phase
    from cleanup_package.orchestrator import CleanupOrchestrator
except ImportError:
    from bin.devtools.architecture.cleanup_package.config_loader import ConfigLoader
    from bin.devtools.architecture.cleanup_package.models import Phase
    from bin.devtools.architecture.cleanup_package.orchestrator import CleanupOrchestrator

_log = logging.getLogger(__name__)


def setup_logging(verbose: bool = False) -> None:
    """
    Set up logging configuration.

    Args:
        verbose: Enable verbose (DEBUG) logging
    """
    level = logging.DEBUG if verbose else logging.INFO

    # Configure root logger
    logging.basicConfig(
        level=level,
        format="[%(asctime)s] [%(levelname)s] [%(name)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )


def parse_args() -> argparse.Namespace:
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="Architecture cleanup tool for SharedBrain B-OS",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Dry-run mode (preview changes without executing)
  %(prog)s --dry-run

  # Execute P0 operations only
  %(prog)s --phase P0

  # Execute all phases (P0 → P1 → P2)
  %(prog)s --all

  # Execute with verbose logging
  %(prog)s --all --verbose

  # Skip test execution (not recommended)
  %(prog)s --all --skip-tests
        """,
    )

    # Execution mode
    mode_group = parser.add_mutually_exclusive_group(required=True)
    mode_group.add_argument(
        "--phase", type=str, choices=["P0", "P1", "P2"], help="Execute a single phase"
    )
    mode_group.add_argument("--all", action="store_true", help="Execute all phases (P0 → P1 → P2)")

    # Dry-run option (can be combined with --phase or --all)
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview changes without executing (no filesystem modifications)",
    )

    # Options
    parser.add_argument(
        "--config",
        type=Path,
        default=Path("scripts/cleanup_config.yaml"),
        help="Path to cleanup configuration file (default: scripts/cleanup_config.yaml)",
    )
    parser.add_argument(
        "--skip-tests",
        action="store_true",
        help="Skip test execution after operations (not recommended)",
    )
    parser.add_argument(
        "--no-backup", action="store_true", help="Skip Git checkpoint creation (not recommended)"
    )
    parser.add_argument("--verbose", action="store_true", help="Enable verbose (DEBUG) logging")
    parser.add_argument(
        "--root",
        type=Path,
        default=Path.cwd(),
        help="Root path of the repository (default: current directory)",
    )

    return parser.parse_args()


def main() -> int:
    """
    Main entry point for architecture cleanup.

    Returns:
        Exit code (0 for success, 1 for failure)
    """
    args = parse_args()

    # Set up logging
    setup_logging(args.verbose)

    _log.info("=" * 80)
    _log.info("SharedBrain B-OS Architecture Cleanup Tool")
    _log.info("=" * 80)
    _log.info("")

    # Load configuration
    try:
        _log.info(f"Loading configuration from: {args.config}")
        config_loader = ConfigLoader(args.config)
        config = config_loader.load()

        # Override config with command line arguments
        if args.dry_run:
            config.dry_run = True
            _log.info("DRY-RUN MODE: No filesystem modifications will be made")

        if args.skip_tests:
            config.run_tests_after_each_op = False
            _log.warning("Test execution disabled (not recommended)")

        if args.no_backup:
            config.create_backups = False
            _log.warning("Git checkpoint creation disabled (not recommended)")

    except (OSError, ValueError) as e:
        _log.error(f"Failed to load configuration: {e}", exc_info=True)
        return 1

    # Initialize orchestrator
    try:
        orchestrator = CleanupOrchestrator(config, args.root)
    except (OSError, ValueError) as e:
        _log.error(f"Failed to initialize orchestrator: {e}", exc_info=True)
        return 1

    # Execute cleanup
    try:
        if args.all:
            _log.info("Executing all phases (P0 → P1 → P2)")
            result = orchestrator.execute_cleanup()
        elif args.phase:
            phase = Phase[args.phase]
            _log.info(f"Executing phase {phase.name}")
            phase_result = orchestrator.execute_phase(phase)
            result = type(
                "Result", (), {"success": phase_result.success, "phases": [phase_result]}
            )()
        else:
            _log.error("Must specify either --phase or --all")
            return 1

        # Print summary report
        _log.info("")
        _log.info(orchestrator.generate_report())

        # Print final status
        _log.info("")
        if result.success:
            _log.info("✅ Cleanup completed successfully")
            return 0
        else:
            _log.error("❌ Cleanup failed")
            return 1

    except KeyboardInterrupt:
        _log.warning("Cleanup interrupted by user")
        return 130
    except (OSError, ValueError) as e:
        _log.error(f"Cleanup failed with exception: {e}", exc_info=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())
