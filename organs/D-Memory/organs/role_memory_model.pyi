from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any

class MemoryType(Enum):
    WORKING = 'working'
    EPISODIC = 'episodic'
    SEMANTIC = 'semantic'
    PROCEDURAL = 'procedural'

@dataclass
class MemoryItem:
    memory_id: str
    role_id: str
    type: MemoryType
    content: Any
    created_at: datetime
    updated_at: datetime
    metadata: dict[str, Any] = field(default_factory=dict)
    def to_dict(self) -> dict[str, Any]: ...
    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> MemoryItem: ...

@dataclass
class RoleMemoryContext:
    role_id: str
    working_memory: list[MemoryItem] = field(default_factory=list)
    recent_episodic: list[MemoryItem] = field(default_factory=list)
    relevant_semantic: list[MemoryItem] = field(default_factory=list)
    active_procedural: list[MemoryItem] = field(default_factory=list)
    def to_dict(self) -> dict[str, Any]: ...
