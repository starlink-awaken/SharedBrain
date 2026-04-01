from enum import StrEnum

class TaskStatus(StrEnum):
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"

class VisionStatus(StrEnum):
    PENDING = "PENDING"
    DECOMPOSED = "DECOMPOSED"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"

class ResourceType(StrEnum):
    FILE = "file"
    MEMORY = "memory"
    WORKSPACE = "workspace"
    AUDIT = "audit"

class ActionType(StrEnum):
    READ = "read"
    WRITE = "write"
    EXECUTE = "execute"
    DELETE = "delete"

class AgentRole(StrEnum):
    ADMIN = "admin"
    DEVELOPER = "developer"
    REVIEWER = "reviewer"
    EXECUTOR = "executor"

class NodeState(StrEnum):
    ONLINE = "ONLINE"
    OFFLINE = "OFFLINE"
    BUSY = "BUSY"
    IDLE = "IDLE"

FEATURE_SWARM_ENABLED: bool
FEATURE_ARENA_ENABLED: bool
FEATURE_SYMPHONY_ENABLED: bool
DEFAULT_DB_TIMEOUT: int
DEFAULT_HTTP_TIMEOUT: int
DEFAULT_ASYNC_TIMEOUT: int
