from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any
from datetime import datetime
from enum import Enum
import json

class MemoryType(Enum):
    """Memory Types based on cognitive science"""
    WORKING = "working"         # Short-term, active context
    EPISODIC = "episodic"       # Events, history, logs
    SEMANTIC = "semantic"       # Facts, knowledge, world model
    PROCEDURAL = "procedural"   # Skills, how-to, functions

@dataclass
class MemoryItem:
    """Base class for a memory item"""
    memory_id: str
    role_id: str
    type: MemoryType
    content: Any
    created_at: datetime
    updated_at: datetime
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict:
        return {
            "memory_id": self.memory_id,
            "role_id": self.role_id,
            "type": self.type.value,
            "content": self.content,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "metadata": self.metadata
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'MemoryItem':
        return cls(
            memory_id=data["memory_id"],
            role_id=data["role_id"],
            type=MemoryType(data["type"]),
            content=data["content"],
            created_at=datetime.fromisoformat(data["created_at"]),
            updated_at=datetime.fromisoformat(data["updated_at"]),
            metadata=data.get("metadata", {})
        )

@dataclass
class RoleMemoryContext:
    """
    Runtime memory context for a role.
    Holds loaded memories.
    """
    role_id: str
    working_memory: List[MemoryItem] = field(default_factory=list)
    recent_episodic: List[MemoryItem] = field(default_factory=list)
    relevant_semantic: List[MemoryItem] = field(default_factory=list)
    active_procedural: List[MemoryItem] = field(default_factory=list)
    
    def to_dict(self) -> Dict:
        return {
            "role_id": self.role_id,
            "working_memory": [m.to_dict() for m in self.working_memory],
            "recent_episodic": [m.to_dict() for m in self.recent_episodic],
            "relevant_semantic": [m.to_dict() for m in self.relevant_semantic],
            "active_procedural": [m.to_dict() for m in self.active_procedural]
        }
