from pathlib import Path
from typing import Any

from _typeshed import Incomplete

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

class StructuralMerger(BaseMembrane):
    master_root: Incomplete
    def __init__(self, master_root: Path | None = None) -> None: ...
    def merge_staging(self, staging_path: Path) -> dict[str, Any]: ...

Merger: Incomplete
