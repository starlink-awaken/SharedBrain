from _typeshed import Incomplete

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane as BaseMembrane

class BaseMembrane:
    def __init__(self, *args, **kwargs) -> None: ...

class ArchetypeDistiller(BaseMembrane):
    root: Incomplete
    archetype_base: Incomplete
    def __init__(self, root_dir=None) -> None: ...
    def distill(self, source_rel_path, target_cat): ...

Distiller: Incomplete
