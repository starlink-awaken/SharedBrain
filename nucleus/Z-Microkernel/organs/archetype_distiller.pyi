from typing import Any

from _typeshed import Incomplete

from nucleus.Z_Microkernel.membrane.base_membrane import BaseMembrane as BaseMembrane

class ArchetypeDistiller(BaseMembrane):
    root: Incomplete
    archetype_base: Incomplete
    def __init__(self, root_dir: str | None = None) -> None: ...
    def distill(self, source_rel_path: str, target_cat: str) -> Any: ...

Distiller: Incomplete
