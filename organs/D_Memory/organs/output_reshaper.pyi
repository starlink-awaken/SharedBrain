from collections.abc import Callable as Callable
from dataclasses import dataclass, field
from enum import Enum
from typing import Any

from _typeshed import Incomplete

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
from nucleus.Z_Spore.interfaces import IOrgan as IOrgan

BaseMembrane = object
TOKEN_THRESHOLD: int
TRUNCATE_THRESHOLD: int
MAX_OUTPUT_TOKENS: int
LLM_TIMEOUT: float
ERROR_KEYWORDS: Incomplete

class Strategy(Enum):
    PASSTHROUGH = "passthrough"
    LLM_COMPRESSION = "llm_compression"
    SMART_TRUNCATE = "smart_truncate"

@dataclass
class ReshapeResult:
    compressed_output: str
    strategy_used: Strategy
    confidence: float
    original_tokens: int = ...
    compressed_tokens: int = ...
    metadata: dict[str, Any] = field(default_factory=dict)

@dataclass
class PerformanceMetrics:
    total_calls: int = ...
    passthrough_count: int = ...
    llm_compression_count: int = ...
    smart_truncate_count: int = ...
    llm_timeout_count: int = ...
    llm_fallback_count: int = ...
    total_processing_time_ms: float = ...
    avg_processing_time_ms: float = ...

def estimate_tokens(text: str, method: str = "approximation") -> int: ...

class OutputReshaper(BaseMembrane):
    metadata_path: str
    organ_name: str
    organ_id: Incomplete
    status: str
    llm_provider: Incomplete
    token_threshold: Incomplete
    truncate_threshold: Incomplete
    max_output_tokens: Incomplete
    llm_timeout: Incomplete
    enable_metrics: Incomplete
    def __init__(
        self,
        llm_provider: Callable[[str], str] | None = None,
        token_threshold: int = ...,
        truncate_threshold: int = ...,
        max_output_tokens: int = ...,
        llm_timeout: float = ...,
        enable_metrics: bool = True,
    ) -> None: ...
    def initialize(self) -> None: ...
    def shutdown(self) -> None: ...
    def reshape(
        self,
        output: str,
        context: dict[str, Any] | None = None,
        force_strategy: Strategy | None = None,
    ) -> ReshapeResult: ...
    def get_metrics(self) -> dict[str, Any]: ...
    def reset_metrics(self) -> None: ...
    def set_llm_provider(self, provider: Callable[[str], str] | None) -> None: ...
    def update_thresholds(
        self,
        token_threshold: int | None = None,
        truncate_threshold: int | None = None,
        max_output_tokens: int | None = None,
        llm_timeout: float | None = None,
    ) -> None: ...

def reshape_output(
    output: str,
    llm_provider: Callable[[str], str] | None = None,
    context: dict[str, Any] | None = None,
    **kwargs: object,
) -> ReshapeResult: ...
def get_reshaper() -> OutputReshaper: ...
