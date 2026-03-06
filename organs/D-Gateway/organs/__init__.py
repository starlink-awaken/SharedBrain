from .api_gateway import (
from .auth_models import (
from .integrations import (
from .oauth2_server import (
from .rate_limiter import (
from .ws_server import (
_log = logging.getLogger(__name__)

# =============================================================================
# D-Gateway Module
# =============================================================================
# D-Gateway: OAuth2/JWT Authentication, API Gateway, WebSocket Server
# =============================================================================

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Summary: 'D-Gateway: External API Gateway for SharedBrain'
---

D-Gateway provides:
- OAuth2/JWT authentication server
- RESTful API gateway with middleware
- WebSocket server for real-time events
- Rate limiting with token bucket algorithm
- External service integrations (GitHub, Slack)

Example usage:
    from organs.D_Gateway.organs import (
import logging
        OAuth2Server,
        APIGateway,
        WSServer,
        RateLimiter,
        APIRoute,
        HTTPMethod
    )

    # Create OAuth2 server
    oauth = OAuth2Server(jwt_secret="your-secret-key")

    # Create rate limiter
    rate_limiter = RateLimiter()

    # Create API gateway
    gateway = APIGateway(oauth, rate_limiter)

    # Register routes
    gateway.register_route(APIRoute(
        path="/api/v1/status",
        methods=[HTTPMethod.GET],
        handler=status_handler,
        auth_required=False
    ))
"""

    APIGateway,
    APIRequest,
    APIResponse,
    APIRoute,
    HTTPMethod,
    get_api_gateway,
)
    AuthenticatedUser,
    AuthenticationError,
    AuthorizationError,
    GrantType,
    InvalidTokenError,
    JWTClaims,
    OAuth2Client,
    OAuth2Token,
    TokenExpiredError,
    TokenRevokedError,
    TokenType,
)
    GitHubWebhookHandler,
    IntegrationHub,
    SlackBotHandler,
    get_integration_hub,
)
    OAuth2Server,
    get_oauth2_server,
)
    RateLimitConfig,
    RateLimiter,
    TokenBucket,
    get_rate_limiter,
)
    WebSocketConnection,
    WebSocketEvent,
    WSServer,
    get_ws_server,
)

__all__ = [
    # Auth models
    "TokenType",
    "GrantType",
    "OAuth2Client",
    "OAuth2Token",
    "AuthenticatedUser",
    "JWTClaims",
    "AuthenticationError",
    "AuthorizationError",
    "TokenRevokedError",
    "TokenExpiredError",
    "InvalidTokenError",
    # OAuth2 server
    "OAuth2Server",
    "get_oauth2_server",
    # Rate limiter
    "RateLimitConfig",
    "TokenBucket",
    "RateLimiter",
    "get_rate_limiter",
    # API Gateway
    "HTTPMethod",
    "APIRoute",
    "APIRequest",
    "APIResponse",
    "APIGateway",
    "get_api_gateway",
    # WebSocket server
    "WebSocketConnection",
    "WebSocketEvent",
    "WSServer",
    "get_ws_server",
    # Integrations
    "GitHubWebhookHandler",
    "SlackBotHandler",
    "IntegrationHub",
    "get_integration_hub",
]

__version__ = "1.0.0"
