from _typeshed import Incomplete

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

from .role_cache import RoleCache as RoleCache
from .role_profile import Permissions as Permissions
from .role_profile import Personality as Personality
from .role_profile import RoleProfile as RoleProfile
from .role_profile import RoleState as RoleState
from .role_profile import RoleType as RoleType
from .role_storage import RoleStorage as RoleStorage
from .role_storage import RoleStorageError as RoleStorageError

class BaseMembrane:
    def __init__(self, metadata_path: str = "unknown", **kwargs: object) -> None: ...
    def validate_internal_state(self) -> bool: ...

class RoleManagerError(Exception): ...
class RoleNotFoundError(RoleManagerError): ...
class ValidationError(RoleManagerError): ...

class RoleManager(BaseMembrane):
    storage: Incomplete
    cache: Incomplete
    def __init__(self, db_path: str, cache_size: int = 100) -> None: ...
    def validate_internal_state(self) -> bool: ...
    def create_role(
        self,
        name: str,
        role_type: RoleType,
        personality: dict,
        permissions: dict,
        metadata: dict = None,
    ) -> str: ...
    def get_role(self, role_id: str) -> RoleProfile | None: ...
    def update_role(self, role_id: str, updates: dict) -> bool: ...
    def delete_role(self, role_id: str) -> bool: ...
    def list_roles(
        self,
        role_type: RoleType | None = None,
        status: str = "active",
        limit: int = 100,
        offset: int = 0,
    ) -> list[RoleProfile]: ...
    def search_roles(self, query: str, limit: int = 100) -> list[RoleProfile]: ...
