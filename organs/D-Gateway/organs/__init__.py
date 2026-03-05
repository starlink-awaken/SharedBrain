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

from .auth_models import (
    TokenType,
    GrantType,
    OAuth2Client,
    OAuth2Token,
    AuthenticatedUser,
    JWTClaims,
    AuthenticationError,
    AuthorizationError,
    TokenRevokedError,
    TokenExpiredError,
    InvalidTokenError,
)

from .oauth2_server import (
    OAuth2Server,
    get_oauth2_server,
)

from .rate_limiter import (
    RateLimitConfig,
    TokenBucket,
    RateLimiter,
    get_rate_limiter,
)

from .api_gateway import (
    HTTPMethod,
    APIRoute,
    APIRequest,
    APIResponse,
    APIGateway,
    get_api_gateway,
)

from .ws_server import (
    WebSocketConnection,
    WebSocketEvent,
    WSServer,
    get_ws_server,
)

from .integrations import (
    GitHubWebhookHandler,
    SlackBotHandler,
    IntegrationHub,
    get_integration_hub,
)

__all__ = [
    # Auth models
    'TokenType',
    'GrantType',
    'OAuth2Client',
    'OAuth2Token',
    'AuthenticatedUser',
    'JWTClaims',
    'AuthenticationError',
    'AuthorizationError',
    'TokenRevokedError',
    'TokenExpiredError',
    'InvalidTokenError',

    # OAuth2 server
    'OAuth2Server',
    'get_oauth2_server',

    # Rate limiter
    'RateLimitConfig',
    'TokenBucket',
    'RateLimiter',
    'get_rate_limiter',

    # API Gateway
    'HTTPMethod',
    'APIRoute',
    'APIRequest',
    'APIResponse',
    'APIGateway',
    'get_api_gateway',

    # WebSocket server
    'WebSocketConnection',
    'WebSocketEvent',
    'WSServer',
    'get_ws_server',

    # Integrations
    'GitHubWebhookHandler',
    'SlackBotHandler',
    'IntegrationHub',
    'get_integration_hub',
]

__version__ = '1.0.0'
