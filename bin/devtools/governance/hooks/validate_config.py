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
# Validate Config ≡ Module
# 内涵 ≝ {Validate, Config}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, ValidateConfig)}
# 功能 ⊢ {Validate_Config, Init_Validate, Validate_Config}
# =============================================================================

"""
Pre-commit hook: Validate configuration files
"""
import json
import sys
from pathlib import Path

import click
import yaml


def validate_json(file_path: Path) -> bool:
    """Validate JSON file."""
    try:
        with open(file_path, encoding='utf-8') as f:
            json.load(f)
        return True
    except json.JSONDecodeError as e:
        click.echo(f"❌ Invalid JSON in {file_path}: {e}")
        return False
    except (json.JSONDecodeError, ValueError, OSError) as e:
        click.echo(f"❌ Error reading {file_path}: {e}")
        return False


def validate_yaml(file_path: Path) -> bool:
    """Validate YAML file."""
    try:
        with open(file_path, encoding='utf-8') as f:
            yaml.safe_load(f)
        return True
    except yaml.YAMLError as e:
        click.echo(f"❌ Invalid YAML in {file_path}: {e}")
        return False
    except (yaml.YAMLError, ValueError, OSError) as e:
        click.echo(f"❌ Error reading {file_path}: {e}")
        return False


def main():
    """Main validation function."""
    if len(sys.argv) < 2:
        click.echo("Usage: validate_config.py <file1> <file2> ...")
        sys.exit(1)

    all_valid = True

    for file_path_str in sys.argv[1:]:
        file_path = Path(file_path_str)

        if not file_path.exists():
            continue

        suffix = file_path.suffix.lower()

        if suffix == '.json':
            if not validate_json(file_path):
                all_valid = False
        elif suffix in ['.yaml', '.yml']:
            if not validate_yaml(file_path):
                all_valid = False
        # TOML validation would require toml library

    if not all_valid:
        click.echo("\n❌ Configuration file validation failed!")
        click.echo("Please fix the errors above before committing.")
        sys.exit(1)

    sys.exit(0)


if __name__ == "__main__":
    main()
