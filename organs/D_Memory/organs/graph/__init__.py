# ---
# domain: D-Memory
# layer: organ
# status: active
# ---
from __future__ import annotations

"""graph — ClosureTableIndex and FactIndex for D-Memory."""

from .closure_table_index import ClosureTableIndex
from .fact_index import FactIndex

__all__ = ["ClosureTableIndex", "FactIndex"]
