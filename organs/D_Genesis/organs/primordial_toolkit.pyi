from pathlib import Path
from typing import Any

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane


class PrimordialSoil(BaseMembrane):
    root: Path
    cognitive_queue: list[tuple[str, str]]

    def __init__(self, root_dir: str | Path | None = None) -> None: ...
    def set_root(self, root_path: str | Path) -> None: ...
    def get_node_metadata(self, rel_path: str | Path) -> dict[str, Any]: ...
    def write_hifi_node(
        self,
        rel_path: str | Path,
        body_content: str,
        metadata: dict[str, Any],
        defer_cognition: bool = False,
    ) -> bool: ...
    def flush_cognitive_queue(self) -> None: ...
    def validate_authority_chain(self, rel_path: str | Path) -> dict[str, Any]: ...
    def heal_authority_chains(
        self, scope_dir: str = "Z-Core", dry_run: bool = True
    ) -> list[tuple[str, str, str]]: ...


Toolkit: PrimordialSoil
