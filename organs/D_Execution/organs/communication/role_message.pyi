from dataclasses import dataclass, field
from enum import Enum
from typing import Any

class MessageType(Enum):
    REQUEST = "request"
    RESPONSE = "response"
    NOTIFICATION = "notification"
    BROADCAST = "broadcast"
    ERROR = "error"

class MessagePriority(Enum):
    LOW = 0
    NORMAL = 1
    HIGH = 2
    CRITICAL = 3

@dataclass
class RoleMessage:
    message_id: str
    sender_role_id: str
    target_role_id: str | None
    type: MessageType
    content: object
    created_at: float
    priority: MessagePriority = ...
    correlation_id: str | None = ...
    metadata: dict[str, Any] = field(default_factory=dict)
    @classmethod
    def create(
        cls,
        sender_id: str,
        content: object,
        target_id: str | None = None,
        msg_type: MessageType = ...,
        priority: MessagePriority = ...,
        correlation_id: str | None = None,
        metadata: dict = None,
    ) -> RoleMessage: ...
    def to_json(self) -> str: ...
    @classmethod
    def from_json(cls, json_str: str) -> RoleMessage: ...
