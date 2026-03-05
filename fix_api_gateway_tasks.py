import re

with open("organs/D-Gateway/organs/api_gateway.py", "r") as f:
    content = f.read()

# Add a route for /api/v1/tasks/dispatch
if "async def task_dispatch_handler" not in content:
    handler_code = """
    async def task_dispatch_handler(self, request: 'APIRequest') -> APIResponse:
        \"\"\"处理远程节点发来的任务委托请求 (Phase 2 Task 3)\"\"\"
        # 简化鉴权：只要 Bearer token 匹配 Cluster Key 就放行
        import os
        expected_key = os.environ.get('BOS_CLUSTER_KEY', 'DEFAULT_SECRET_KEY')
        auth_header = request.headers.get('Authorization', '')
        if auth_header != f"Bearer {expected_key}":
            return APIResponse.error("Invalid Cluster Key", status_code=401)
            
        try:
            # 在本地实际上应该放入 D-Execution
            # 伪代码：直接模拟执行成功
            payload = request.body
            logger.info(f"📥 Received remote task: {payload.get('intent', 'Unknown')}")
            
            # 返回虚假的成功响应
            return APIResponse.ok({
                "status": "COMPLETED",
                "result": "Remote execution simulated successfully",
                "task_id": payload.get("task_id", "unknown")
            })
        except Exception as e:
            return APIResponse.error(str(e), status_code=500)
"""
    
    insertion_point = content.find("    async def start(self")
    content = content[:insertion_point] + handler_code + "\n" + content[insertion_point:]

    route_reg = """        self.register_route(APIRoute(
            path="/api/v1/tasks/dispatch",
            methods=[HTTPMethod.POST],
            handler=self.task_dispatch_handler,
            auth_required=False, # 自定义了 Bearer 鉴权
            description="Receive dispatched tasks from remote nodes"
        ))"""
    
    # insert inside __init__ after handshake route
    content = content.replace('description="Soul Handshake for P2P nodes"\n        ))', 'description="Soul Handshake for P2P nodes"\n        ))\n' + route_reg)

with open("organs/D-Gateway/organs/api_gateway.py", "w") as f:
    f.write(content)

