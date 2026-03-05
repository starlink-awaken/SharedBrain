import re

with open("organs/D-Gateway/organs/api_gateway.py", "r") as f:
    content = f.read()

# Add a route for /api/v1/tasks/dispatch inside __init__
if "/api/v1/tasks/dispatch" not in content:
    route_reg = """        self.register_route(APIRoute(
            path="/api/v1/tasks/dispatch",
            methods=[HTTPMethod.POST],
            handler=self.task_dispatch_handler,
            auth_required=False, # 自定义了 Bearer 鉴权
            description="Receive dispatched tasks from remote nodes"
        ))"""
    content = content.replace('description="Soul Handshake for P2P nodes"\n        ))', 'description="Soul Handshake for P2P nodes"\n        ))\n' + route_reg)

with open("organs/D-Gateway/organs/api_gateway.py", "w") as f:
    f.write(content)

