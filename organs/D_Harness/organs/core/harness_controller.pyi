from collections.abc import Callable as Callable
from typing import Any

from _typeshed import Incomplete

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
from organs.D_Execution.organs.model_validator import ValidationResult as ValidationResult
from organs.D_Execution.organs.snapshot_manager import SnapshotInfo as SnapshotInfo

BOS_ROOT: Incomplete

class HarnessController(BaseMembrane):
    metadata_path: str
    version: str
    status: str
    config: Incomplete
    tool_dispatcher: Incomplete
    output_reshaper: Incomplete
    snapshot_manager: Incomplete
    model_validator: Incomplete
    metrics: Incomplete
    logger: Incomplete
    def __init__(
        self,
        config_path: str | None = None,
        snapshot_base_dir: str | None = None,
        enable_metrics: bool = True,
        enable_logging: bool = True,
    ) -> None: ...
    def call_tool(
        self,
        tool_id: str,
        action: str,
        params: dict[str, Any] | None = None,
        reshape_output: bool = True,
        max_output_tokens: int = 2000,
    ) -> dict[str, Any]: ...
    def create_snapshot(
        self, source_path: str, metadata: dict[str, Any] | None = None
    ) -> SnapshotInfo: ...
    def rollback(
        self, snapshot_id: str, target_path: str | None = None, force: bool = False
    ) -> dict[str, Any]: ...
    def validate_model(
        self, model_path: str, model_id: str, expected_hash: str | None = None
    ) -> ValidationResult: ...
    def reshape_output(self, output: str, force_strategy: str | None = None) -> ReshapeResult: ...
    def health_check(self) -> dict[str, Any]: ...
    def get_stats(self) -> dict[str, Any]: ...
    def shutdown(self) -> None: ...

def get_harness_controller(
    config_path: str | None = None, snapshot_base_dir: str | None = None
) -> HarnessController: ...
def reset_harness_controller() -> None: ...
def call_tool(
    tool_id: str, action: str, params: dict[str, Any] | None = None, **kwargs: object
) -> dict[str, Any]: ...
def create_snapshot(source_path: str, **kwargs: object) -> SnapshotInfo: ...
def rollback(snapshot_id: str, **kwargs: object) -> dict[str, Any]: ...
def validate_model(model_path: str, model_id: str, **kwargs: object) -> ValidationResult: ...
def reshape_output(output: str, **kwargs: object) -> ReshapeResult: ...
