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
# Bos Config Validate ≡ Module
# 内涵 ≝ {Bos, Config, Validate}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, BosConfigValidate)}
# 功能 ⊢ {Bos_Config, Config_Validate, Validate_Init}
# =============================================================================

"""B-OS Configuration Validator.

Validates database paths, environment variables, and configuration consistency.
Usage:
    python bin/bos_config_validate.py
    python bin/bos_config_validate.py --check-db
    python bin/bos_config_validate.py --check-env
"""


import argparse
import importlib.util
import os
import re
import sys
from collections.abc import Callable
from pathlib import Path

_DIRECT_KEY_PATTERN = re.compile(r"^[A-Za-z0-9_-]{43}=$")


def _load_bootstrap_helper() -> Callable[[], Path]:
    """Load the shared CLI bootstrap helper for direct script execution."""
    bootstrap_path = Path(__file__).resolve().with_name("bos_cli").joinpath("bootstrap.py")
    spec = importlib.util.spec_from_file_location("bos_cli_bootstrap", bootstrap_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load bootstrap helper from {bootstrap_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.ensure_project_root_on_sys_path


if __name__ == "__main__" and __package__ is None:
    _load_bootstrap_helper()()


def _looks_like_direct_encryption_key(value: str) -> bool:
    return bool(_DIRECT_KEY_PATTERN.fullmatch(value))


def check_database_paths() -> dict[str, any]:
    """Check all database paths are valid and accessible."""
    results = {
        "status": "OK",
        "errors": [],
        "warnings": [],
        "paths": {}
    }

    try:
        from nucleus.Z_Microkernel.constants import DatabaseConfig

        # Check BOS root
        bos_root = DatabaseConfig.get_bos_root()
        results["paths"]["bos_root"] = str(bos_root)

        if bos_root.exists():
            results["paths"]["bos_root_exists"] = True
        else:
            results["warnings"].append(f"BOS_ROOT does not exist: {bos_root}")
            results["paths"]["bos_root_exists"] = False

        # Check StateMgmt database path
        state_mgmt_db = DatabaseConfig.get_state_mgmt_db()
        results["paths"]["state_mgmt_db"] = state_mgmt_db

        if state_mgmt_db == ":memory:":
            results["paths"]["in_memory"] = True
        else:
            results["paths"]["in_memory"] = False
            db_dir = Path(state_mgmt_db).parent
            if db_dir.exists():
                results["paths"]["state_mgmt_dir_exists"] = True
            else:
                results["warnings"].append(f"StateMgmt directory does not exist: {db_dir}")

        # Check component databases
        components = ["state", "memory", "economy", "immunity", "execution"]
        for component in components:
            db_path = DatabaseConfig.get_component_db(component)
            results["paths"][f"{component}_db"] = db_path

    except ImportError as e:
        results["status"] = "ERROR"
        results["errors"].append(f"Failed to import DatabaseConfig: {e}")

    return results


def check_environment_variables() -> dict[str, any]:
    """Check required and optional environment variables."""
    results = {
        "status": "OK",
        "env_vars": {},
        "errors": [],
        "warnings": []
    }

    # Required variables
    required_vars = []

    # Optional variables with defaults
    optional_vars = {
        "BOS_ROOT": "~/.bos",
        "BOS_STATEMGMT_DB": "(auto)",
        "BOS_STATEMGMT_ENCRYPTION_KEY": "(optional)",
        "BOS_STATEMGMT_SALT": "(required when BOS_STATEMGMT_ENCRYPTION_KEY is password-like)",
        "BOS_TEST_MODE": "0",
    }

    for var in required_vars:
        value = os.environ.get(var)
        if value:
            results["env_vars"][var] = value
        else:
            results["errors"].append(f"Required environment variable not set: {var}")
            results["status"] = "ERROR"

    for var, default in optional_vars.items():
        value = os.environ.get(var)
        if value:
            # Mask sensitive values
            if "KEY" in var or "PASSWORD" in var or "SECRET" in var:
                results["env_vars"][var] = "***masked***"
            else:
                results["env_vars"][var] = value
        else:
            results["env_vars"][var] = f"(default: {default})"

    encryption_key = os.environ.get("BOS_STATEMGMT_ENCRYPTION_KEY")
    derivation_salt = os.environ.get("BOS_STATEMGMT_SALT")
    if (
        encryption_key
        and derivation_salt is None
        and not _looks_like_direct_encryption_key(encryption_key)
    ):
        results["errors"].append(
            "BOS_STATEMGMT_SALT is required when "
            "BOS_STATEMGMT_ENCRYPTION_KEY is password-like"
        )
        results["status"] = "ERROR"

    return results


def check_constants_module() -> dict[str, any]:
    """Check constants module loads correctly."""
    results = {
        "status": "OK",
        "constants": {},
        "errors": []
    }

    try:
        from nucleus.Z_Microkernel import constants

        # Check all expected classes exist
        expected_classes = [
            "DatabaseConfig",
            "SQLiteConfig",
            "ConnectionPoolConfig",
            "StateMgmtDefaults",
            "DHTDefaults",
            "EncryptionDefaults",
            "SemanticCacheDefaults",
        ]

        for cls_name in expected_classes:
            if hasattr(constants, cls_name):
                results["constants"][cls_name] = "✅"
            else:
                results["constants"][cls_name] = "❌"
                results["errors"].append(f"Missing constant class: {cls_name}")
                results["status"] = "ERROR"

        # Check specific values
        results["constants"]["PBKDF2_ITERATIONS"] = constants.EncryptionDefaults.PBKDF2_ITERATIONS
        results["constants"]["MAX_ENTITY_ID_LENGTH"] = constants.StateMgmtDefaults.MAX_ENTITY_ID_LENGTH

    except ImportError as e:
        results["status"] = "ERROR"
        results["errors"].append(f"Failed to import constants module: {e}")

    return results


def print_results(results: dict[str, any], title: str) -> None:
    """Print validation results."""
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")
    print(f"  Status: {results.get('status', 'UNKNOWN')}")
    print(f"{'='*60}")

    if "paths" in results:
        print("\n  Paths:")
        for key, value in results["paths"].items():
            print(f"    {key}: {value}")

    if "env_vars" in results:
        print("\n  Environment Variables:")
        for key, value in results["env_vars"].items():
            print(f"    {key}: {value}")

    if "constants" in results:
        print("\n  Constants:")
        for key, value in results["constants"].items():
            print(f"    {key}: {value}")

    if results.get("warnings"):
        print("\n  Warnings:")
        for warning in results["warnings"]:
            print(f"    ⚠️  {warning}")

    if results.get("errors"):
        print("\n  Errors:")
        for error in results["errors"]:
            print(f"    ❌ {error}")


def main() -> int:
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="B-OS Configuration Validator",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
    %(prog)s                     # Run all checks
    %(prog)s --check-db          # Check database paths only
    %(prog)s --check-env         # Check environment variables only
    %(prog)s --check-constants   # Check constants module only
        """
    )

    parser.add_argument(
        "--check-db",
        action="store_true",
        help="Check database paths only"
    )
    parser.add_argument(
        "--check-env",
        action="store_true",
        help="Check environment variables only"
    )
    parser.add_argument(
        "--check-constants",
        action="store_true",
        help="Check constants module only"
    )

    args = parser.parse_args()

    # If no specific check requested, run all
    run_all = not (args.check_db or args.check_env or args.check_constants)

    exit_code = 0

    if run_all or args.check_db:
        db_results = check_database_paths()
        print_results(db_results, "Database Configuration")
        if db_results["status"] == "ERROR":
            exit_code = 1

    if run_all or args.check_env:
        env_results = check_environment_variables()
        print_results(env_results, "Environment Variables")
        if env_results["status"] == "ERROR":
            exit_code = 1

    if run_all or args.check_constants:
        const_results = check_constants_module()
        print_results(const_results, "Constants Module")
        if const_results["status"] == "ERROR":
            exit_code = 1

    print(f"\n{'='*60}")
    if exit_code == 0:
        print("  ✅ All checks passed!")
    else:
        print("  ❌ Some checks failed!")
    print(f"{'='*60}\n")

    return exit_code


if __name__ == "__main__":
    sys.exit(main())
