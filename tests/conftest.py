"""
pytest configuration and fixtures for SharedBrain tests.

Authority: 04-governance/02-standards/testing-standard.md
"""
import sys
from pathlib import Path

# Add project root to Python path
ROOT_DIR = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT_DIR / "10-support" / "01-scripts"))
