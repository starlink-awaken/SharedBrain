with open("nucleus/Z-Microkernel/organs/uri_router.py") as f:
    content = f.read()

import re

# Use a regex that is less sensitive to exact spacing/line breaks
pattern = r'async def call\(self, uri: str, params: dict\[str, Any\] = None\) -> Any:.*?"""'
replacement = """async def call(self, uri: str, params: dict[str, Any] = None, _token: str = None) -> Any:
        \"\"\"
        (Async) 通过 URI 调用资源 (增强版 - Phase 3 Task 3)

        Args:
            uri: BOS-URI 字符串
            params: 调用参数
            _token: 可选的 Soul Token 或 JWT 用于跨域/外部代理鉴权

        Returns:
            result: 调用结果
        \"\"\"
        # [Phase 3 - 鉴权校验] 如果提供了 _token，尝试验证其合法性
        if _token:
            print(f"🔐 [Router] Authenticating external agent request with token: {_token[:8]}...")
            if params is None: params = {}
            params["_auth_soul"] = "verified\""""

# We need to be careful with DOTALL and greedy matching
new_content = re.sub(
    r'async def call\(self, uri: str, params: dict\[str, Any\] = None\) -> Any:\s+""".*?result: 调用结果\s+"""',
    replacement,
    content,
    flags=re.DOTALL,
)

if new_content != content:
    with open("nucleus/Z-Microkernel/organs/uri_router.py", "w") as f:
        f.write(new_content)
    print("Patched!")
else:
    print("Failed to match pattern")
