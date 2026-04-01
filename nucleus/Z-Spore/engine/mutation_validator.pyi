from _typeshed import Incomplete

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane as BaseMembrane

class BaseMembrane:
    def __init__(self, *args, **kwargs) -> None: ...

class MutationValidator(BaseMembrane):
    root: Incomplete
    shadow_root: Incomplete
    def __init__(self, root_dir=None) -> None: ...
    def validate_proposal(self, proposal_dna_path): ...

Validator: Incomplete
