import re

with open("organs/D-Gateway/organs/api_gateway.py", "r") as f:
    content = f.read()

# Add a route for /api/v1/tasks/dispatch inside __init__ if missing
route_reg = """        self.register_route(APIRoute(
            path="/api/v1/tasks/dispatch",
            methods=[HTTPMethod.POST],
            handler=self.task_dispatch_handler,
            auth_required=False, # 自定义了 Bearer 鉴权
            description="Receive dispatched tasks from remote nodes"
        ))"""
        
# Check if it was injected correctly previously
if "/api/v1/tasks/dispatch" not in content or "self.register_route(APIRoute(" not in content.split("/api/v1/tasks/dispatch")[0][-100:]:
    print("Fixing route registration...")
    # Find the handshake route and insert after it
    target = 'description="Soul Handshake for P2P nodes"\n        ))'
    content = content.replace(target, target + '\n\n' + route_reg)
    with open("organs/D-Gateway/organs/api_gateway.py", "w") as f:
        f.write(content)
else:
    print("Route already exists.")
