#!/usr/bin/env python3
"""
Pre-commit hook: Validate configuration files
"""
import sys
import json
import yaml
from pathlib import Path


def validate_json(file_path: Path) -> bool:
    """Validate JSON file."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            json.load(f)
        return True
    except json.JSONDecodeError as e:
        print(f"❌ Invalid JSON in {file_path}: {e}")
        return False
    except Exception as e:
        print(f"❌ Error reading {file_path}: {e}")
        return False


def validate_yaml(file_path: Path) -> bool:
    """Validate YAML file."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            yaml.safe_load(f)
        return True
    except yaml.YAMLError as e:
        print(f"❌ Invalid YAML in {file_path}: {e}")
        return False
    except Exception as e:
        print(f"❌ Error reading {file_path}: {e}")
        return False


def main():
    """Main validation function."""
    if len(sys.argv) < 2:
        print("Usage: validate_config.py <file1> <file2> ...")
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
        print("\n❌ Configuration file validation failed!")
        print("Please fix the errors above before committing.")
        sys.exit(1)
    
    sys.exit(0)


if __name__ == "__main__":
    main()
