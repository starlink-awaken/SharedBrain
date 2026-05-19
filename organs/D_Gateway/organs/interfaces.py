from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: organs/D-Gateway/AGENTS.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Interfaces ≡ Module
# 内涵 ≝ {Interfaces}
# 外延 ≝ {e | e ∈ D-Gateway ∧ implements(e, Interfaces)}
# 功能 ⊢ {Init_Interfaces, Execute_Interfaces, Validate_Interfaces}
# =============================================================================

"""
---
module: D-Gateway
layer: L2-Gateway
contract: ISynapseWorker
version: 1.0.0
---
Protocol (structural-subtyping) ABCs for all injected D-Gateway dependencies.

These Protocols enable type-safe dependency injection across D-Gateway
components without forcing concrete inheritance.  All Protocols are
``@runtime_checkable`` so ``isinstance()`` guards in __init__ methods can
perform fast structural checks at construction time.
"""

from typing import Protocol, runtime_checkable

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):
    BaseMembrane = object  # type: ignore[misc,assignment]


@runtime_checkable
class IOAuth2Server(Protocol):
    """Protocol for OAuth2 token issuance and validation.

    Concrete implementations: :class:`organs.D_Gateway.organs.oauth2_server.OAuth2Server`
    """

    def validate_token(self, token: str) -> object:
        """Validate a JWT access token and return an AuthenticatedUser.

        Raises:
            TokenRevokedError: Token has been explicitly revoked.
            TokenExpiredError: Token signature is valid but expired.
            InvalidTokenError: Token is malformed or signature is invalid.
        """
        ...

    def issue_token(
        self, client_id: str, client_secret: str, *args: object, **kwargs: object
    ) -> object:
        """Issue a new OAuth2 token for the given client credentials.

        Args:
            client_id: Registered OAuth2 client identifier.
            client_secret: Client secret for authentication.
            *args, **kwargs: Additional arguments (grant_type, scope, etc.)

        Returns:
            OAuth2Token with access_token, refresh_token, and expiry.
        """
        ...

    def list_clients(self) -> list:
        """Return a list of registered OAuth2 client info dicts."""
        ...


@runtime_checkable
class IRateLimiter(Protocol):
    """Protocol for request rate limiting.

    Concrete implementations: :class:`organs.D_Gateway.organs.rate_limiter.RateLimiter`
    """

    def is_allowed(self, client_ip: str, route_path: str, config: object) -> bool:
        """Check whether a request from *client_ip* on *route_path* is within limits.

        Args:
            client_ip:  Client IP address string.
            route_path: Request path string (used as a dimension for per-route limiting).
            config:     :class:`~organs.D_Gateway.organs.rate_limiter.RateLimitConfig`
                        describing the applicable limits.

        Returns:
            ``True`` if the request is allowed, ``False`` if it should be rejected
            with HTTP 429.
        """
        ...


@runtime_checkable
class IFederationRouter(Protocol):
    """Protocol for inter-node federation routing.

    Concrete implementations:
        :class:`organs.D_Gateway.organs.federation_router.FederationRouter`
    """

    def register_node(
        self, node_id: str, endpoint: str, capabilities: list[str] | None = None
    ) -> None:
        """Register or update a remote BOS node.

        Args:
            node_id:      Unique node identifier string.
            endpoint:     HTTP base URL of the remote node (e.g. ``http://host:8080``).
            capabilities: Optional list of capability strings the node exposes.
        """
        ...

    async def route_to_node(self, node_id: str, message: dict) -> dict:
        """Route *message* to the remote node identified by *node_id*.

        Args:
            node_id: Registered node identifier.
            message: JSON-serialisable dict payload (MessageEnvelope or plain dict).

        Returns:
            Receipt dict from the remote node, or an error dict on failure.
        """
        ...

    def unregister_node(self, node_id: str) -> bool:
        """Remove a previously registered node.

        Args:
            node_id: Registered node identifier.

        Returns:
            ``True`` if the node was found and removed, ``False`` otherwise.
        """
        ...


__all__ = ["IOAuth2Server", "IRateLimiter", "IFederationRouter"]
