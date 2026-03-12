"""
---
Type: Core Component
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md
Layer: L0
Constraint: "[!!] CROSS_DOMAIN_COMMUNICATION_BUS_CLIENT"
Summary: 'DomainBusClient — The domain communication bus client of the microkernel'
Tags:
- communication
- bus
- client
- domain
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Domain Bus Client ≡ Client
# 内涵 ≝ {Domain, Bus, Client}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, DomainBusClient)}
# 功能 ⊢ {Domain_Bus, Bus_Client, Client_Init}
# =============================================================================
# 🚌 DomainBusClient - The domain communication bus client
# Purpose: Facilitate cross-domain communication in the microkernel
import json
import logging
import os
import socket
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass
from enum import Enum
from typing import Any

_log = logging.getLogger(__name__)
if "BOS_ROOT" in os.environ:
    pass

# Import Interface
if "BOS_ROOT" in os.environ:
    import os
    import sys

    _bos_root = os.environ.get("BOS_ROOT", "")
    if _bos_root:
        sys.path.insert(0, _bos_root)
else:
    import os
    import sys

    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../../")))

import logging

from nucleus.interfaces import IOrgan

_log = logging.getLogger(__name__)



class MessageType(Enum):
    """Types of messages that can be sent via the domain bus"""

    REQUEST = "request"
    RESPONSE = "response"
    EVENT = "event"
    COMMAND = "command"


@dataclass
class BusMessage:
    """A message on the domain bus"""

    msg_id: str
    msg_type: MessageType
    source_domain: str
    target_domain: str
    operation: str
    payload: dict[str, Any]
    timestamp: float = time.time()
    correlation_id: str | None = None
    timeout: float | None = None


class DomainBusClient(IOrgan):
    """
    The domain communication bus client of the microkernel.

    Responsibilities:
    - Send messages between domains
    - Receive messages from other domains
    - Manage connections to the domain bus
    - Handle message routing and correlation
    """

    def __init__(self, config: dict[str, any] | None = None):
        """
        Initialize the DomainBusClient.

        Args:
            config: Optional configuration dictionary
        """
        self.metadata_path = "nucleus/Z-Microkernel/core/domain_bus_client.py"
        self.organ_name = "DomainBusClient"
        self.organ_id = f"DBC-{id(self):x}"
        self.status = "INITIALIZING"

        # Configuration
        self.config = config or {}
        self.bus_address = self.config.get("bus_address", "localhost")
        self.bus_port = self.config.get("bus_port", 8888)
        self.domain_id = self.config.get("domain_id", "default")
        self.response_timeout = self.config.get("response_timeout", 30.0)

        # Message handlers
        self.message_handlers: dict[str, Callable[[BusMessage], Any]] = {}

        # Pending requests
        self.pending_requests: dict[str, threading.Condition] = {}
        self.pending_responses: dict[str, BusMessage] = {}

        # Socket connection
        self.socket: socket.socket | None = None
        self.receive_thread: threading.Thread | None = None
        self.running = False
        self.receive_lock = threading.Lock()

        # Initialize
        self.initialize()

    def initialize(self) -> None:
        """Initialize the domain bus client."""
        self._connect_to_bus()
        self.status = "ACTIVE"
        _log.info("[DomainBusClient] {self.organ_id} initialized")

    def shutdown(self) -> None:
        """Shutdown the domain bus client."""
        self.running = False
        if self.receive_thread and self.receive_thread.is_alive():
            self.receive_thread.join()
        if self.socket:
            self.socket.close()
        self.status = "SHUTDOWN"
        _log.info("[DomainBusClient] {self.organ_id} shutdown")

    def _connect_to_bus(self) -> bool:
        """Connect to the domain bus server."""
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.connect((self.bus_address, self.bus_port))
            self.socket.setblocking(False)  # Non-blocking for receive thread

            # Start receive thread
            self.running = True
            self.receive_thread = threading.Thread(target=self._receive_messages, daemon=True)
            self.receive_thread.start()

            return True
        except Exception as e:  # noqa: BLE001
            _log.info(
                f"[DomainBusClient] Failed to connect to bus at {self.bus_address}:{self.bus_port} - {e}"
            )
            return False

    def _receive_messages(self) -> None:
        """Receive messages from the bus in a separate thread."""
        while self.running:
            try:
                # Small timeout to allow checking running flag
                ready = socket.select([self.socket], [], [], 0.1)
                if ready[0]:
                    data = self.socket.recv(4096)
                    if not data:
                        # Disconnected
                        _log.info("[DomainBusClient] Disconnected from bus")
                        break

                    # Parse message
                    message_str = data.decode("utf-8").strip()
                    if message_str:
                        # Handle multiple messages that might come in one recv
                        for msg_line in message_str.split("\n"):
                            if msg_line.strip():
                                try:
                                    msg_data = json.loads(msg_line)
                                    message = BusMessage(
                                        msg_id=msg_data["msg_id"],
                                        msg_type=MessageType(msg_data["msg_type"]),
                                        source_domain=msg_data["source_domain"],
                                        target_domain=msg_data["target_domain"],
                                        operation=msg_data["operation"],
                                        payload=msg_data["payload"],
                                        timestamp=msg_data.get("timestamp", time.time()),
                                        correlation_id=msg_data.get("correlation_id"),
                                        timeout=msg_data.get("timeout"),
                                    )

                                    self._handle_received_message(message)
                                except json.JSONDecodeError:
                                    _log.info("[DomainBusClient] Invalid JSON received: {msg_line}")
                                except Exception:  # noqa: BLE001
                                    _log.info("[DomainBusClient] Error processing message: {e}")
            except BlockingIOError:
                # No data available, continue
                time.sleep(0.01)
            except Exception:  # noqa: BLE001
                if self.running:  # Only print error if not shutting down intentionally
                    _log.info("[DomainBusClient] Error receiving messages: {e}")
                break

    def _handle_received_message(self, message: BusMessage) -> None:
        """Handle a received message."""
        with self.receive_lock:
            if message.msg_type == MessageType.RESPONSE and message.correlation_id:
                # This is a response to a request we made
                if message.correlation_id in self.pending_requests:
                    self.pending_responses[message.correlation_id] = message
                    condition = self.pending_requests[message.correlation_id]
                    with condition:
                        condition.notify_all()
            else:
                # This is an incoming request/command/event for our domain
                if message.target_domain == self.domain_id or message.target_domain == "*":
                    handler_key = f"{message.operation}"
                    if handler_key in self.message_handlers:
                        try:
                            # Execute handler in separate thread to avoid blocking receiver
                            handler_thread = threading.Thread(
                                target=self.message_handlers[handler_key],
                                args=(message,),
                                daemon=True,
                            )
                            handler_thread.start()
                        except Exception as e:  # noqa: BLE001
                            _log.info(
                                f"[DomainBusClient] Error executing handler for {handler_key}: {e}"
                            )
                    else:
                        _log.info("[DomainBusClient] No handler for operation: {handler_key}")

    def register_handler(self, operation: str, handler: Callable[[BusMessage], Any]) -> None:
        """Register a handler for incoming messages with the specified operation."""
        self.message_handlers[operation] = handler

    def unregister_handler(self, operation: str) -> None:
        """Unregister a handler for the specified operation."""
        if operation in self.message_handlers:
            del self.message_handlers[operation]

    def send_message(
        self, target_domain: str, operation: str, payload: dict[str, Any]
    ) -> BusMessage | None:
        """Send a message to another domain."""
        if not self.socket:
            _log.info("[DomainBusClient] Not connected to bus")
            return None

        msg_id = f"{self.domain_id}_{int(time.time() * 1000000)}"
        message = BusMessage(
            msg_id=msg_id,
            msg_type=MessageType.REQUEST,
            source_domain=self.domain_id,
            target_domain=target_domain,
            operation=operation,
            payload=payload,
        )

        try:
            message_json = (
                json.dumps(
                    {
                        "msg_id": message.msg_id,
                        "msg_type": message.msg_type.value,
                        "source_domain": message.source_domain,
                        "target_domain": message.target_domain,
                        "operation": message.operation,
                        "payload": message.payload,
                        "timestamp": message.timestamp,
                    }
                )
                + "\n"
            )

            self.socket.sendall(message_json.encode("utf-8"))
            return message
        except Exception:  # noqa: BLE001
            _log.info("[DomainBusClient] Error sending message: {e}")
            return None

    def send_request(
        self,
        target_domain: str,
        operation: str,
        payload: dict[str, Any],
        timeout: float | None = None,
    ) -> dict[str, Any] | None:
        """Send a request and wait for a response."""
        message = self.send_message(target_domain, operation, payload)
        if not message:
            return None

        # Set up for response
        correlation_id = message.msg_id
        condition = threading.Condition()
        self.pending_requests[correlation_id] = condition

        try:
            with condition:
                # Wait for response
                condition.wait(timeout=timeout or self.response_timeout)

                if correlation_id in self.pending_responses:
                    response = self.pending_responses[correlation_id]
                    del self.pending_responses[correlation_id]
                    return response.payload
                else:
                    _log.info("[DomainBusClient] Timeout waiting for response to {correlation_id}")
                    return None
        finally:
            # Clean up
            if correlation_id in self.pending_requests:
                del self.pending_requests[correlation_id]

    def send_event(self, target_domain: str, operation: str, payload: dict[str, Any]) -> bool:
        """Send an event that doesn't expect a response."""
        message = BusMessage(
            msg_id=f"evt_{self.domain_id}_{int(time.time() * 1000000)}",
            msg_type=MessageType.EVENT,
            source_domain=self.domain_id,
            target_domain=target_domain,
            operation=operation,
            payload=payload,
        )

        try:
            message_json = (
                json.dumps(
                    {
                        "msg_id": message.msg_id,
                        "msg_type": message.msg_type.value,
                        "source_domain": message.source_domain,
                        "target_domain": message.target_domain,
                        "operation": message.operation,
                        "payload": message.payload,
                        "timestamp": message.timestamp,
                    }
                )
                + "\n"
            )

            self.socket.sendall(message_json.encode("utf-8"))
            return True
        except Exception:  # noqa: BLE001
            _log.info("[DomainBusClient] Error sending event: {e}")
            return False

    def broadcast_event(self, operation: str, payload: dict[str, Any]) -> bool:
        """Broadcast an event to all domains."""
        return self.send_event("*", operation, payload)

    def get_status(self) -> dict[str, Any]:
        """Get the status of the domain bus client."""
        return {
            "status": self.status,
            "connected": self.socket is not None,
            "domain_id": self.domain_id,
            "bus_address": self.bus_address,
            "bus_port": self.bus_port,
            "handlers_registered": len(self.message_handlers),
            "pending_requests": len(self.pending_requests),
            "timestamp": time.time(),
        }


def get_domain_bus_client(config: dict[str, any] | None = None) -> DomainBusClient:
    """Get a DomainBusClient instance."""
    return DomainBusClient(config)
