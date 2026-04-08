# ---
# domain: nucleus
# layer: Z-Microkernel
# facade_type: interface_facade
# status: active
# ---
"""
Facade for nucleus.interfaces exports.

This module provides a stable import path for internal components
that need to access interfaces without directly importing from
nucleus.interfaces, maintaining layer isolation.

ARCH-DEBT(TRK-BOS-URI): 此 facade 的所有 export 暂通过直接 import 提供，待 BOS-URI 接口协议稳定后迁移至 bos://kernel/interfaces/* 路由。
"""

from __future__ import annotations

from . import (
    ActionType as ActionType,
)
from . import (
    AgentCard as AgentCard,
)
from . import (
    BosError as BosError,
)
from . import (
    EntityNotFoundError as EntityNotFoundError,
)
from . import (
    ErrorCatalog as ErrorCatalog,
)
from . import (
    ErrorDomain as ErrorDomain,
)
from . import (
    ErrorSeverity as ErrorSeverity,
)
from . import (
    IBlobProvider as IBlobProvider,
)
from . import (
    IMemory as IMemory,
)
from . import (
    IOrgan as IOrgan,
)
from . import (
    IRelationalProvider as IRelationalProvider,
)
from . import (
    IRole as IRole,
)
from . import (
    ISecurity as ISecurity,
)
from . import (
    ISynapseWorker as ISynapseWorker,
)
from . import (
    IWorker as IWorker,
)
from . import (
    MessageEnvelope as MessageEnvelope,
)
from . import (
    Permission as Permission,
)
from . import (
    Receipt as Receipt,
)
from . import (
    Role as Role,
)
from . import (
    SoulSchema as SoulSchema,
)
from . import (
    TransactionFailedError as TransactionFailedError,
)

__all__ = [
    "IOrgan",
    "IWorker",
    "IMemory",
    "ISecurity",
    "ActionType",
    "IRole",
    "Role",
    "SoulSchema",
    "Permission",
    "BosError",
    "EntityNotFoundError",
    "TransactionFailedError",
    "ErrorCatalog",
    "ErrorDomain",
    "ErrorSeverity",
    "IBlobProvider",
    "IRelationalProvider",
    "ISynapseWorker",
    "AgentCard",
    "MessageEnvelope",
    "Receipt",
]
