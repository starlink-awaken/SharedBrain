import sys
import os
import logging
from pathlib import Path

# Setup logging to see the errors
logging.basicConfig(level=logging.DEBUG)
root_logger = logging.getLogger()
handler = logging.StreamHandler(sys.stdout)
root_logger.addHandler(handler)

# Override import to mock jwt if it fails because of crypto
from unittest.mock import MagicMock
sys.modules['jwt'] = MagicMock()
sys.modules['cryptography'] = MagicMock()

import traceback

def patch_gateway():
    from organs.D_Gateway.organs.api_gateway import APIGateway
    old_handler = APIGateway.task_dispatch_handler
    
    async def new_handler(self, request):
        try:
            return await old_handler(self, request)
        except Exception as e:
            traceback.print_exc()
            raise
    
    APIGateway.task_dispatch_handler = new_handler

patch_gateway()

import run_test_cross_node

if __name__ == '__main__':
    import unittest
    unittest.main(module='run_test_cross_node')
