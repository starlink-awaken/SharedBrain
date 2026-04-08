from typing import Any

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane


class ConflictMatrixException(Exception): ...


class RoleAssembler(BaseMembrane):
    materials_dir: str

    def __init__(self) -> None: ...
    def assemble_role(self, role_name: str, component_ids: list[str]) -> dict[str, Any]: ...
    def health_check(self) -> dict[str, Any]: ...


global_assembler: RoleAssembler
