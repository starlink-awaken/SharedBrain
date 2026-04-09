import socket
import threading
from collections.abc import Callable as Callable
from dataclasses import dataclass
from enum import Enum
from typing import Any

from _typeshed import Incomplete

from nucleus.Z_Spore.interfaces import IOrgan as IOrgan

class MessageType(Enum):
    REQUEST = "request"
    RESPONSE = "response"
    EVENT = "event"
    COMMAND = "command"

@dataclass
class BusMessage:
    msg_id: str
    msg_type: MessageType
    source_domain: str
    target_domain: str
    operation: str
    payload: dict[str, Any]
    timestamp: float = ...
    correlation_id: str | None = ...
    timeout: float | None = ...

class DomainBusClient(IOrgan):
    metadata_path: str
    organ_name: str
    organ_id: Incomplete
    status: str
    config: Incomplete
    bus_address: Incomplete
    bus_port: Incomplete
    domain_id: Incomplete
    response_timeout: Incomplete
    message_handlers: dict[str, Callable[[BusMessage], Any]]
    pending_requests: dict[str, threading.Condition]
    pending_responses: dict[str, BusMessage]
    socket: socket.socket | None
    receive_thread: threading.Thread | None
    running: bool
    receive_lock: Incomplete
    def __init__(self, config: dict[str, Any] | None = None) -> None: ...
    def initialize(self) -> None: ...
    def shutdown(self) -> None: ...
    def register_handler(self, operation: str, handler: Callable[[BusMessage], Any]) -> None: ...
    def unregister_handler(self, operation: str) -> None: ...
    def send_message(
        self, target_domain: str, operation: str, payload: dict[str, Any]
    ) -> BusMessage | None: ...
    def send_request(
        self,
        target_domain: str,
        operation: str,
        payload: dict[str, Any],
        timeout: float | None = None,
    ) -> dict[str, Any] | None: ...
    def send_event(self, target_domain: str, operation: str, payload: dict[str, Any]) -> bool: ...
    def broadcast_event(self, operation: str, payload: dict[str, Any]) -> bool: ...
    def get_status(self) -> dict[str, Any]: ...

def get_domain_bus_client(config: dict[str, Any] | None = None) -> DomainBusClient: ...
