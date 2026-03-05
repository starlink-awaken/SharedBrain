import os
import sys
import unittest
from pathlib import Path

BOS_ROOT = Path(os.getcwd())
sys.path.insert(0, str(BOS_ROOT))
sys.path.insert(0, str(BOS_ROOT / "nucleus/Z-Microkernel/organs"))

from uri_router import URIRouter


class TestURIRouterToken(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.router = URIRouter()

        async def dummy_handler(uri, params=None):
            return {"status": "success", "echo": params}

        self.router.register("test", "dummy", dummy_handler)

    async def test_call_with_token(self):
        # external agent calling with a Soul token
        # use correct format: bos://domain/resource/action
        res = await self.router.call(
            "bos://test/dummy/action", {"data": "hello"}, _token="soul-xyz-12345"
        )

        self.assertEqual(res["status"], "success")
        self.assertIn("_auth_soul", res["echo"])
        self.assertEqual(res["echo"]["_auth_soul"], "verified")


if __name__ == "__main__":
    unittest.main()
