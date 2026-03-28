from typing import Any

from _typeshed import Incomplete

from nucleus.Z_Spore.interfaces.role import Role as Role
from nucleus.Z_Microkernel.organs.paths import ProjectPaths as ProjectPaths
from nucleus.Z_Microkernel.utilities.sqlite_utils import managed_connection as managed_connection

class SessionManager:
    storage_path: Incomplete
    def __init__(self, storage_path: str | None = None) -> None: ...
    def create_session(self, soul_data: dict[str, Any]) -> str: ...
    def get_current_role(self, session_id: str) -> Role | None: ...
    def update_session_trait(self, session_id: str, trait_key: str, value: Any): ...
