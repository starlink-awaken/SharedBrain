from enum import Enum
from types import TracebackType
from typing import Any

from _typeshed import Incomplete

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

class MetabolicMode(Enum):
    STRICT = "strict"
    ADVISORY = "advisory"

class InsufficientEnergyError(Exception):
    def __init__(self, current: float, required: float) -> None: ...

class _PersistentConn(BaseMembrane):
    def __init__(self, conn: object) -> None: ...
    def __getattr__(self, name: str) -> object: ...
    def close(self) -> None: ...
    def __enter__(self) -> _PersistentConn: ...
    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> bool: ...

class EnergyLedger(BaseMembrane):
    TAX_RATE_DEFAULT: float
    TAX_RATES: dict
    EMERGENCY_ELIGIBLE_OPS: frozenset
    db_path: str
    mode: Incomplete
    def __init__(self, db_path: str | None = None) -> None: ...
    def close(self) -> None: ...
    def initialize(self, initial_balance: float = 100000.0, force: bool = False) -> None: ...
    def deduct_usage(
        self,
        agent_id: str,
        operation: str = "INTENT_EXECUTION",
        ref_id: str = "",
        usage: dict | None = None,
        cost_per_token: float = 0.001,
        apply_dynamic_pricing: bool = False,
    ) -> dict[str, Any]: ...
    def deduct_eu(
        self,
        agent_id: str,
        operation: str = "INTENT_EXECUTION",
        ref_id: str = "",
        amount: float = 1.0,
    ) -> dict[str, Any]: ...
    def credit_eu(self, amount: float, memo: str = "") -> dict[str, Any]: ...
    def adjust_worker_leverage(self, worker_id: str, delta: float) -> bool: ...
    def get_balance(self) -> float: ...
    def get_all_balances(self) -> dict[str, float]: ...
    def record_llm_cost(
        self, provider: str, model: str, tokens_used: int, cost_eu: float, *, agent_id: str = "@LLM"
    ) -> dict[str, Any]: ...
    def get_llm_cost_summary(self, since_hours: int = 24) -> dict[str, Any]: ...

def get_ledger() -> EnergyLedger: ...
def reset_ledger() -> None: ...

class _LedgerProxy:
    def __getattr__(self, name: str) -> object: ...

Ledger: Incomplete
