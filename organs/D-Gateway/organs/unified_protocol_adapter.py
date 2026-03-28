"""
---
Type: Organ
Layer: L3
Domain: D-Gateway
Status: ACTIVE
Version: 1.0.0
Summary: Unified protocol adapter for MCP/HTTP/WebSocket protocols
Authority: D-Gateway/AGENTS.md
---
"""

from __future__ import annotations

import json
import logging
from enum import Enum, auto
from typing import Any, Callable

logger = logging.getLogger(__name__)


class ProtocolType(Enum):
    """Supported protocol types."""
    MCP = auto()
    HTTP = auto()
    WEBSOCKET = auto()


class ProtocolVersion:
    """Protocol version with semver support."""
    
    def __init__(self, major: int, minor: int, patch: int = 0) -> None:
        self.major = major
        self.minor = minor
        self.patch = patch
    
    def __str__(self) -> str:
        return f"{self.major}.{self.minor}.{self.patch}"
    
    def __ge__(self, other: ProtocolVersion) -> bool:
        if self.major != other.major:
            return self.major > other.major
        if self.minor != other.minor:
            return self.minor > other.minor
        return self.patch >= other.patch


class UnifiedProtocolAdapter:
    """Protocol unification layer for MCP/HTTP/WebSocket adapters.
    
    Features:
    1. Protocol auto-detection and routing
    2. Schema validation middleware
    3. Protocol version negotiation
    4. Unified request/response format
    """
    
    CURRENT_VERSION = ProtocolVersion(1, 0, 0)
    MIN_SUPPORTED_VERSION = ProtocolVersion(1, 0, 0)
    
    def __init__(self) -> None:
        self._handlers: dict[ProtocolType, dict[str, Callable]] = {
            ProtocolType.MCP: {},
            ProtocolType.HTTP: {},
            ProtocolType.WEBSOCKET: {},
        }
        self._schema_validators: dict[str, Callable] = {}
        self._middleware_chain: list[Callable] = []
        
    def register_handler(
        self,
        protocol: ProtocolType,
        endpoint: str,
        handler: Callable,
        version: ProtocolVersion | None = None
    ) -> None:
        """Register a protocol handler."""
        key = f"{endpoint}:{version or self.CURRENT_VERSION}"
        self._handlers[protocol][key] = handler
        logger.info("[ProtocolAdapter] Registered %s handler: %s", protocol.name, endpoint)
    
    def register_validator(self, schema_name: str, validator: Callable) -> None:
        """Register a schema validator."""
        self._schema_validators[schema_name] = validator
        
    def add_middleware(self, middleware: Callable) -> None:
        """Add middleware to the processing chain."""
        self._middleware_chain.append(middleware)
    
    def detect_protocol(self, request_data: dict[str, Any]) -> ProtocolType:
        """Auto-detect protocol type from request."""
        if "jsonrpc" in request_data:
            return ProtocolType.MCP
        elif "headers" in request_data and "method" in request_data:
            return ProtocolType.HTTP
        elif "type" in request_data and request_data.get("type") == "websocket":
            return ProtocolType.WEBSOCKET
        
        # Default to HTTP
        return ProtocolType.HTTP
    
    async def route_request(
        self,
        request_data: dict[str, Any],
        protocol_hint: ProtocolType | None = None
    ) -> dict[str, Any]:
        """Route request to appropriate handler."""
        protocol = protocol_hint or self.detect_protocol(request_data)
        
        # Run middleware
        context = {"protocol": protocol, "request": request_data}
        for middleware in self._middleware_chain:
            try:
                context = await middleware(context) if asyncio.iscoroutinefunction(middleware) else middleware(context)
            except Exception as e:
                logger.error("[ProtocolAdapter] Middleware error: %s", str(e))
        
        # Get endpoint
        endpoint = self._extract_endpoint(request_data, protocol)
        version = self._extract_version(request_data)
        
        # Find handler
        handler = self._find_handler(protocol, endpoint, version)
        if not handler:
            return self._error_response(f"No handler for {endpoint}", 404)
        
        # Validate schema if available
        schema_name = request_data.get("schema")
        if schema_name and schema_name in self._schema_validators:
            validator = self._schema_validators[schema_name]
            is_valid = await validator(request_data) if inspect.iscoroutinefunction(validator) else validator(request_data)
            if not is_valid:
                return self._error_response("Schema validation failed", 400)
        
        # Execute handler
        try:
            if inspect.iscoroutinefunction(handler):
                result = await handler(request_data)
            else:
                result = handler(request_data)
            return self._success_response(result, protocol)
        except Exception as e:
            logger.error("[ProtocolAdapter] Handler error: %s", str(e))
            return self._error_response(str(e), 500)
    
    def _extract_endpoint(self, request_data: dict[str, Any], protocol: ProtocolType) -> str:
        """Extract endpoint from request."""
        if protocol == ProtocolType.MCP:
            return request_data.get("method", "")
        elif protocol == ProtocolType.HTTP:
            return request_data.get("path", "/")
        else:
            return request_data.get("action", "")
    
    def _extract_version(self, request_data: dict[str, Any]) -> ProtocolVersion:
        """Extract protocol version from request."""
        version_str = request_data.get("version", "1.0.0")
        parts = version_str.split(".")
        return ProtocolVersion(
            major=int(parts[0]) if len(parts) > 0 else 1,
            minor=int(parts[1]) if len(parts) > 1 else 0,
            patch=int(parts[2]) if len(parts) > 2 else 0
        )
    
    def _find_handler(
        self,
        protocol: ProtocolType,
        endpoint: str,
        version: ProtocolVersion
    ) -> Callable | None:
        """Find appropriate handler for protocol/endpoint/version."""
        handlers = self._handlers[protocol]
        
        # Try exact version match
        key = f"{endpoint}:{version}"
        if key in handlers:
            return handlers[key]
        
        # Try without version
        if endpoint in handlers:
            return handlers[endpoint]
        
        # Try compatible version
        for handler_key, handler in handlers.items():
            if handler_key.startswith(f"{endpoint}:"):
                return handler
        
        return None
    
    def _success_response(self, data: Any, protocol: ProtocolType) -> dict[str, Any]:
        """Build success response."""
        if protocol == ProtocolType.MCP:
            return {"jsonrpc": "2.0", "result": data, "id": 1}
        return {"success": True, "data": data, "version": str(self.CURRENT_VERSION)}
    
    def _error_response(self, message: str, code: int) -> dict[str, Any]:
        """Build error response."""
        return {
            "success": False,
            "error": {"message": message, "code": code},
            "version": str(self.CURRENT_VERSION)
        }


# Import for type hints
import asyncio
import inspect
