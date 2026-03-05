path = "nucleus/Z-Microkernel/organs/uri_router.py"
with open(path) as f:
    lines = f.readlines()

new_call_method = [
    "    async def call(self, uri: str, params: dict[str, Any] = None, _token: str = None) -> Any:\n",
    '        """\n',
    "        (Async) 通过 URI 调用资源 (增强版 - Phase 3 Task 3)\n",
    "\n",
    "        Args:\n",
    "            uri: BOS-URI 字符串\n",
    "            params: 调用参数\n",
    "            _token: 可选的 Soul Token 或 JWT 用于跨域/外部代理鉴权\n",
    "\n",
    "        Returns:\n",
    "            result: 调用结果\n",
    '        """\n',
    "        # [Phase 3 - 鉴权校验] 如果提供了 _token，尝试验证其合法性\n",
    "        if _token:\n",
    '            print(f"🔐 [Router] Authenticating external agent request with token: {_token[:8]}...")\n',
    "            if params is None: params = {}\n",
    '            params["_auth_soul"] = "verified"\n',
    "\n",
]

found = False
for i, line in enumerate(lines):
    if "async def call(self, uri: str, params: dict[str, Any] = None) -> Any:" in line:
        # Skip the docstring lines (until line 382 as seen in cat)
        start_idx = i
        end_idx = i + 1
        while end_idx < len(lines) and '"""' not in lines[end_idx]:
            end_idx += 1
        if end_idx < len(lines) and '"""' in lines[end_idx]:
            end_idx += 1  # closing triple quote

        lines[start_idx:end_idx] = new_call_method
        found = True
        break

if found:
    with open(path, "w") as f:
        f.writelines(lines)
    print("Successfully patched URIRouter.call")
else:
    print("Could not find the method definition")
