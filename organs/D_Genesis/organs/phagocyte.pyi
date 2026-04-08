from pathlib import Path
from typing import Any

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane


class Phagocyte(BaseMembrane):
    agent_id: str
    config: Any
    toolkit: Any

    def __init__(self, agent_id: str = "@Sage") -> None: ...
    def ingest_legacy_dir(self, legacy_dir_rel: str | Path) -> None: ...
    def digest_file(self, file_path: Path) -> None: ...


Cell: Phagocyte
