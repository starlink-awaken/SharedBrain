# ---
# domain: scripts
# layer: tool
# status: compatibility
# ---
"""Compatibility facade for :mod:`workflows.perception.fact_injector`."""
from __future__ import annotations

from workflows.perception.fact_injector import DB_PATH, inject_facts

__all__ = ["DB_PATH", "inject_facts"]
