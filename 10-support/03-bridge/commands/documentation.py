#!/usr/bin/env python3
"""
Documentation commands for SharedBrain CLI.

Provides commands for document lifecycle management.
"""

import subprocess
import sys
from pathlib import Path


def doc_create_command(args):
    """Create a new document from template."""
    script_path = Path("10-support/01-scripts/doc_evolution_helper.py")

    if not script_path.exists():
        print(f"❌ Error: Script not found: {script_path}")
        return 1

    cmd = [
        sys.executable, str(script_path),
        "create",
        "--type", args.type,
        "--title", args.title
    ]

    if hasattr(args, 'output') and args.output:
        cmd.extend(["--output", args.output])

    try:
        result = subprocess.run(cmd, check=False)
        return result.returncode
    except Exception as e:
        print(f"❌ Error creating document: {e}")
        return 1


def doc_update_command(args):
    """Update document version."""
    script_path = Path("10-support/01-scripts/doc_evolution_helper.py")

    if not script_path.exists():
        print(f"❌ Error: Script not found: {script_path}")
        return 1

    cmd = [
        sys.executable, str(script_path),
        "update",
        "--file", args.file,
        "--bump", args.bump
    ]

    try:
        result = subprocess.run(cmd, check=False)
        return result.returncode
    except Exception as e:
        print(f"❌ Error updating document: {e}")
        return 1


def doc_archive_command(args):
    """Archive a document."""
    script_path = Path("10-support/01-scripts/doc_evolution_helper.py")

    if not script_path.exists():
        print(f"❌ Error: Script not found: {script_path}")
        return 1

    cmd = [
        sys.executable, str(script_path),
        "archive",
        "--file", args.file,
        "--reason", args.reason
    ]

    try:
        result = subprocess.run(cmd, check=False)
        return result.returncode
    except Exception as e:
        print(f"❌ Error archiving document: {e}")
        return 1


def doc_review_command(args):
    """Review document quality."""
    script_path = Path("10-support/01-scripts/doc_evolution_helper.py")

    if not script_path.exists():
        print(f"❌ Error: Script not found: {script_path}")
        return 1

    cmd = [
        sys.executable, str(script_path),
        "review",
        "--file", args.file
    ]

    try:
        result = subprocess.run(cmd, check=False)
        return result.returncode
    except Exception as e:
        print(f"❌ Error reviewing document: {e}")
        return 1


def register_commands(subparsers):
    """Register documentation commands with the CLI parser."""

    # doc command group
    doc_parser = subparsers.add_parser(
        'doc',
        help='Document lifecycle management',
        description='Create, update, archive, and review documents'
    )

    doc_subparsers = doc_parser.add_subparsers(dest='doc_command', help='Document commands')

    # doc create
    create_parser = doc_subparsers.add_parser(
        'create',
        help='Create a new document from template'
    )
    create_parser.add_argument(
        '--type',
        required=True,
        choices=['protocol', 'standard', 'knowledge'],
        help='Document type'
    )
    create_parser.add_argument(
        '--title',
        required=True,
        help='Document title'
    )
    create_parser.add_argument(
        '--output',
        help='Output path (optional, auto-generated if not specified)'
    )
    create_parser.set_defaults(func=doc_create_command)

    # doc update
    update_parser = doc_subparsers.add_parser(
        'update',
        help='Update document version'
    )
    update_parser.add_argument(
        '--file',
        required=True,
        help='File path'
    )
    update_parser.add_argument(
        '--bump',
        choices=['major', 'minor', 'patch'],
        default='patch',
        help='Version bump type (default: patch)'
    )
    update_parser.set_defaults(func=doc_update_command)

    # doc archive
    archive_parser = doc_subparsers.add_parser(
        'archive',
        help='Archive a document'
    )
    archive_parser.add_argument(
        '--file',
        required=True,
        help='File path'
    )
    archive_parser.add_argument(
        '--reason',
        required=True,
        help='Archive reason'
    )
    archive_parser.set_defaults(func=doc_archive_command)

    # doc review
    review_parser = doc_subparsers.add_parser(
        'review',
        help='Review document quality'
    )
    review_parser.add_argument(
        '--file',
        required=True,
        help='File path'
    )
    review_parser.set_defaults(func=doc_review_command)
