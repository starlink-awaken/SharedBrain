#!/usr/bin/env python3
"""
Quality commands for SharedBrain CLI.

Provides commands for quality assurance and checking.
"""

import subprocess
import sys
from pathlib import Path


def terminology_command(args):
    """
    Run terminology consistency check.

    Usage:
        ./brain terminology              # Check all documents
        ./brain terminology --dir <path> # Check specific directory
        ./brain terminology -v           # Verbose output
    """
    script_path = Path("10-support/01-scripts/terminology_checker.py")

    if not script_path.exists():
        print(f"❌ Error: Script not found: {script_path}")
        return 1

    cmd = [sys.executable, str(script_path)]

    # Add arguments
    if hasattr(args, 'dir') and args.dir:
        cmd.extend(["--dir", args.dir])

    if hasattr(args, 'verbose') and args.verbose:
        cmd.append("-v")

    # Run the script
    try:
        result = subprocess.run(cmd, check=False)
        return result.returncode
    except Exception as e:
        print(f"❌ Error running terminology check: {e}")
        return 1


def register_commands(subparsers):
    """Register quality commands with the CLI parser."""

    # terminology command
    terminology_parser = subparsers.add_parser(
        'terminology',
        help='Check terminology consistency across documents',
        description='Scan markdown files for terminology consistency issues'
    )
    terminology_parser.add_argument(
        '--dir',
        type=str,
        help='Specific directory to check (default: all pillars)'
    )
    terminology_parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Verbose output'
    )
    terminology_parser.set_defaults(func=terminology_command)
