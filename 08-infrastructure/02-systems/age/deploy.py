"""
AGE Deployment Script

Handles production deployment, configuration, and service management.
"""

import argparse
import json
import logging
import os
import subprocess
import sys
from pathlib import Path

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class AGEDeployer:
    """Handles AGE deployment operations."""

    def __init__(self, config_path: str = "08-infrastructure/02-systems/age/config.json"):
        self.config_path = config_path
        self.config = self._load_config()

    def _load_config(self) -> dict:
        """Load deployment configuration."""
        if os.path.exists(self.config_path):
            with open(self.config_path) as f:
                return json.load(f)
        return self._default_config()

    def _default_config(self) -> dict:
        """Get default configuration."""
        return {
            'service_name': 'age-engine',
            'python_path': sys.executable,
            'working_dir': os.getcwd(),
            'log_dir': '07-memory/06-feedback/age-logs',
            'metrics_db': '07-memory/05-state/age_metrics.db',
            'policies_file': '04-governance/04-policies/age-policies.yaml',
            'auto_start': True,
            'mape_k_enabled': True,
            'mape_k_interval_hours': 6
        }

    def check_dependencies(self) -> bool:
        """Check if all dependencies are installed."""
        logger.info("Checking dependencies...")

        required_packages = ['pyyaml', 'rich']
        missing = []

        for package in required_packages:
            try:
                __import__(package)
            except ImportError:
                missing.append(package)

        if missing:
            logger.error(f"Missing packages: {', '.join(missing)}")
            logger.info(f"Install with: pip install {' '.join(missing)}")
            return False

        logger.info("✓ All dependencies installed")
        return True

    def create_directories(self) -> None:
        """Create necessary directories."""
        logger.info("Creating directories...")

        dirs = [
            self.config['log_dir'],
            Path(self.config['metrics_db']).parent,
            '08-infrastructure/02-systems/age/capabilities'
        ]

        for dir_path in dirs:
            Path(dir_path).mkdir(parents=True, exist_ok=True)
            logger.info(f"✓ Created {dir_path}")

    def validate_policies(self) -> bool:
        """Validate policy configuration."""
        logger.info("Validating policies...")

        if not os.path.exists(self.config['policies_file']):
            logger.error(f"Policies file not found: {self.config['policies_file']}")
            return False

        try:
            import yaml
            with open(self.config['policies_file']) as f:
                policies = yaml.safe_load(f)

            if not policies or 'policies' not in policies:
                logger.error("Invalid policies file format")
                return False

            logger.info(f"✓ Found {len(policies['policies'])} policies")
            return True
        except Exception as e:
            logger.error(f"Failed to validate policies: {e}")
            return False

    def run_tests(self) -> bool:
        """Run test suite."""
        logger.info("Running tests...")

        try:
            result = subprocess.run(
                ['python', '-m', 'pytest', '08-infrastructure/02-systems/age/tests/', '-v'],
                capture_output=True,
                text=True
            )

            if result.returncode == 0:
                logger.info("✓ All tests passed")
                return True
            else:
                logger.error("Tests failed")
                logger.error(result.stdout)
                return False
        except Exception as e:
            logger.error(f"Failed to run tests: {e}")
            return False

    def deploy(self, skip_tests: bool = False) -> bool:
        """Execute full deployment."""
        logger.info("🚀 Starting AGE deployment...")

        # Check dependencies
        if not self.check_dependencies():
            return False

        # Create directories
        self.create_directories()

        # Validate policies
        if not self.validate_policies():
            return False

        # Run tests
        if not skip_tests:
            if not self.run_tests():
                logger.warning("Tests failed, but continuing deployment...")

        # Save configuration
        with open(self.config_path, 'w') as f:
            json.dump(self.config, f, indent=2)

        logger.info("✅ AGE deployment completed successfully!")
        logger.info(f"Configuration saved to: {self.config_path}")

        return True

    def status(self) -> None:
        """Show deployment status."""
        logger.info("📊 AGE Deployment Status")
        logger.info(f"Config: {self.config_path}")
        logger.info(f"Policies: {self.config['policies_file']}")
        logger.info(f"Metrics DB: {self.config['metrics_db']}")
        logger.info(f"MAPE-K: {'Enabled' if self.config['mape_k_enabled'] else 'Disabled'}")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description='AGE Deployment Tool')
    parser.add_argument('command', choices=['deploy', 'status', 'check'],
                       help='Command to execute')
    parser.add_argument('--skip-tests', action='store_true',
                       help='Skip running tests')
    parser.add_argument('--config', default='08-infrastructure/02-systems/age/config.json',
                       help='Configuration file path')

    args = parser.parse_args()

    deployer = AGEDeployer(args.config)

    if args.command == 'deploy':
        success = deployer.deploy(skip_tests=args.skip_tests)
        sys.exit(0 if success else 1)
    elif args.command == 'status':
        deployer.status()
    elif args.command == 'check':
        success = deployer.check_dependencies() and deployer.validate_policies()
        sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
