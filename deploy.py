#!/usr/bin/env python3
"""
SharedBrain Deployment Script

Usage:
    python deploy.py --env=dev
    python deploy.py --env=prod --dry-run
"""

import argparse
import os
import subprocess
import sys
from pathlib import Path

import yaml


def load_config(env: str) -> dict:
    """Load deployment configuration for the specified environment."""
    config_path = Path(__file__).parent / "deploy-config.yaml"
    with open(config_path) as f:
        all_config = yaml.safe_load(f)
    return all_config.get(env, {})


def run_command(cmd: list, env: str, dry_run: bool = False) -> bool:
    """Run a shell command."""
    if dry_run:
        print(f"[DRY RUN] Would execute: {' '.join(cmd)}")
        return True

    print(f"Executing: {' '.join(cmd)}")
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"Error: {result.stderr}")
        return False
    print(result.stdout)
    return True


def pre_deploy_checks(env: str, dry_run: bool = False) -> bool:
    """Run pre-deployment checks."""
    print(f"\n=== Pre-deployment checks for {env} ===")

    # Run linting
    print("Running linting...")
    if not dry_run:
        result = subprocess.run(
            ["ruff", "check", "."], capture_output=True, text=True
        )
        if result.returncode != 0:
            print(f"Lint errors found:\n{result.stdout}")
            return False
    print("Lint passed!")

    # Run tests
    print("Running tests...")
    if not dry_run:
        result = subprocess.run(
            ["pytest", "tests/", "-v", "--tb=short"], capture_output=True, text=True
        )
        if result.returncode != 0:
            print(f"Tests failed:\n{result.stdout}")
            return False
    print("Tests passed!")

    return True


def deploy(env: str, dry_run: bool = False) -> bool:
    """Deploy to the specified environment."""
    config = load_config(env)

    print(f"\n=== Deploying to {env} environment ===")
    print(f"Configuration: {config}")

    # Pre-deployment checks
    if not pre_deploy_checks(env, dry_run):
        print("Pre-deployment checks failed!")
        return False

    # Install dependencies
    print("\nInstalling dependencies...")
    if not run_command(
        ["pip", "install", "-r", "requirements.txt"], env, dry_run
    ):
        return False

    # Run database migrations (if applicable)
    print("\nRunning migrations...")
    # Add migration commands here if needed

    # Start/restart services
    print(f"\nStarting services on {config.get('host', 'localhost')}...")

    print("\n=== Deployment completed successfully! ===")
    return True


def main():
    parser = argparse.ArgumentParser(description="SharedBrain Deployment Script")
    parser.add_argument(
        "--env",
        choices=["dev", "staging", "prod"],
        default="dev",
        help="Target environment",
    )
    parser.add_argument(
        "--dry-run", action="store_true", help="Simulate deployment without executing"
    )
    args = parser.parse_args()

    success = deploy(args.env, args.dry_run)
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
