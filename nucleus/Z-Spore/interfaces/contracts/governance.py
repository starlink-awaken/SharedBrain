"""
Canonical governance contract lives at:
  nucleus/interfaces/contracts/governance.py

This file exists only as a compatibility redirect.
All code should import from the canonical path.
"""
from nucleus.interfaces.contracts.governance import GovernanceContract

__all__ = ["GovernanceContract"]
