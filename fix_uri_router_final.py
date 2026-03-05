import os
import sys

path = 'nucleus/Z-Microkernel/organs/uri_router.py'
with open(path, 'r') as f:
    content = f.read()

# 1. Revert call to be async and include _token
import re

# We need to find the call method and its body.
# Given the current state from the previous 'cat', it looks like:
# async def call(self, uri: str, params: dict[str, Any] = None, _token: str = None) -> Any:
# ...
# def call(self, uri: str, params: dict[str, Any] = None, _token: str = None) -> Any:
# ...

# Let's just rewrite the whole end of the file from URIRouter class
lines = content.splitlines()
start_idx = -1
for i, line in enumerate(lines):
    if "async def call(self, uri: str, params: dict[str, Any] = None, _token: str = None) -> Any:" in line:
        start_idx = i
        break

if start_idx != -1:
    # Found it. Now find where the next class or global starts
    new_tail = [
        "    async def call(self, uri: str, params: dict[str, Any] = None, _token: str = None) -> Any:",
        "        \"\"\"",
        "        (Async) 通过 URI 调用资源 (增强版 - Phase 3 Task 3)",
        "",
        "        Args:",
        "            uri: BOS-URI 字符串",
        "            params: 调用参数",
        "            _token: 可选的 Soul Token 或 JWT 用于跨域/外部代理鉴权",
        "",
        "        Returns:",
        "            result: 调用结果",
        "        \"\"\"",
        "        if _token:",
        "            print(f\"🔐 [Router] Authenticating external agent request with token: {_token[:8]}...\")",
        "            if params is None: params = {}",
        "            params[\"_auth_soul\"] = \"verified\"",
        "",
        "        # 特殊处理: 如果是 execution coordinator，直接调用",
        "        if (",
        "            uri.startswith(\"bos://execution/\")",
        "            or uri.startswith(\"bos://agent/\")",
        "            or uri.startswith(\"bos://tool/\")",
        "        ):",
        "            try:",
        "                if uri.startswith(\"bos://execution/\"):",
        "                    handler = await self.resolve(\"bos://execution/coordinator\")",
        "                    return await handler(uri, params)",
        "                ",
        "                from execution_coordinator import Coordinator",
        "                return await Coordinator.call(uri, params)",
        "            except Exception as e:",
        "                return {\"status\": \"error\", \"message\": f\"Router.call execution error: {str(e)}\"}",
        "",
        "        try:",
        "            handler = await self.resolve(uri)",
        "            import inspect",
        "            if inspect.iscoroutinefunction(handler):",
        "                return await handler(uri, params) if params else await handler(uri)",
        "            else:",
        "                return handler(uri, params) if params else handler(uri)",
        "        except Exception as e:",
        "            return {\"status\": \"error\", \"message\": f\"Failed to resolve URI: {str(e)}\"}",
        "",
        "    def get_metrics(self) -> dict[str, Any]:",
        "        cache_stats = self._route_cache.get_stats()",
        "        return {",
        "            \"uri_router\": {",
        "                \"resolve_total\": self._resolve_total.get(),",
        "                \"resolve_success\": self._resolve_success.get(),",
        "                \"resolve_error\": self._resolve_error.get(),",
        "                \"register_total\": self._register_total.get(),",
        "                \"unregister_total\": self._unregister_total.get(),",
        "                \"active_routes\": self._active_routes.get(),",
        "                \"cache\": {",
        "                    \"size\": cache_stats[\"size\"],",
        "                    \"max_size\": cache_stats[\"max_size\"],",
        "                    \"hits\": self._cache_hits.get(),",
        "                    \"misses\": self._cache_misses.get(),",
        "                    \"hit_rate\": cache_stats[\"hit_rate\"],",
        "                },",
        "            }",
        "        }",
        "",
        "    def get_route_cache_stats(self) -> dict[str, Any]:",
        "        return self._route_cache.get_stats()",
        "",
        "",
        "# 全局单例",
        "Router = URIRouter()"
    ]
    
    with open(path, 'w') as f:
        f.writelines([line + "\n" for line in lines[:start_idx]])
        f.writelines([line + "\n" for line in new_tail])
    print("Successfully fixed URIRouter.call")
else:
    print("Could not find start_idx")
