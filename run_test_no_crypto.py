import sys
import os
import logging
from pathlib import Path

# Setup logging to see the 500 error
logging.basicConfig(level=logging.DEBUG)

# Get the root logger and add a handler that prints exception tracebacks
root_logger = logging.getLogger()
handler = logging.StreamHandler(sys.stdout)
root_logger.addHandler(handler)

# Override import to mock jwt if it fails because of crypto
from unittest.mock import MagicMock
sys.modules['jwt'] = MagicMock()
sys.modules['cryptography'] = MagicMock()

import traceback

# Monkey patch API gateway's try/except block to print the exception
old_handler = None
def patch_gateway():
    from organs.D_Gateway.organs.api_gateway import APIGateway
    global old_handler
    old_handler = APIGateway.handshake_handler
    
    async def new_handler(self, request):
        try:
            return await old_handler(self, request)
        except Exception as e:
            traceback.print_exc()
            return await old_handler(self, request) # try again so the original one returns the 500
    
    APIGateway.handshake_handler = new_handler
    
    # We also need to patch _create_handler to see the internal exceptions
    old_create_handler = APIGateway._create_handler
    def new_create_handler(self, route):
        handler = old_create_handler(self, route)
        async def wrapped_handler(request):
            try:
                return await handler(request)
            except Exception as e:
                traceback.print_exc()
                raise
        return wrapped_handler
    APIGateway._create_handler = new_create_handler

patch_gateway()

import unittest
from organs.D_Gateway.tests.test_p2p_handshake import TestP2PHandshake

if __name__ == '__main__':
    unittest.main()
