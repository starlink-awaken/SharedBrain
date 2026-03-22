from dataclasses import dataclass
from typing import Any

from _typeshed import Incomplete

ROLE_DB: Incomplete
MEMORY_DB: Incomplete
PERMS_DB: Incomplete

@dataclass(frozen=True)
class GenesisRuntime:
    long_term_binding_cls: type[Any]
    message_broker_cls: type[Any]
    role_permission_manager_cls: type[Any]
    role_manager_cls: type[Any]
    role_type_enum: Any
    memory_type_enum: Any
    role_memory_manager_cls: type[Any]
    action_enum: Any
    role_policy_cls: type[Any]
    role_worker_mapper_cls: type[Any]
    worker_abstract_cls: type[Any]
    worker_status_enum: Any
    worker_type_enum: Any
    worker_registry_cls: type[Any]

def bootstrap_myself() -> None: ...
def create_rhodes_role(
    role_mgr: Any, mem_mgr: Any, perm_mgr: Any, runtime: GenesisRuntime
) -> str: ...
def main() -> None: ...
