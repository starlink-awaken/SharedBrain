import sys
from unittest.mock import MagicMock
sys.modules['jwt'] = MagicMock()
sys.modules['cryptography'] = MagicMock()

from organs.D_Gateway.organs.api_gateway import APIGateway
from organs.D_Gateway.organs.oauth2_server import get_oauth2_server
from organs.D_Gateway.organs.rate_limiter import get_rate_limiter
from aiohttp import web

gateway = APIGateway(oauth2_server=get_oauth2_server(), rate_limiter=get_rate_limiter())
app = gateway.get_app()
for route in app.router.routes():
    print(route.method, route.resource.canonical)
