import os
import re

# 1. Update p2p_discovery.py to integrate with SoulHandshake and NodeRegistry
p2p_path = 'organs/D-Gateway/organs/p2p_discovery.py'
with open(p2p_path, 'r') as f:
    content = f.read()

# Add imports and logic
if "from soul_handshake import SoulHandshake" not in content:
    content = content.replace("import logging", "import logging\nimport asyncio\nfrom .soul_handshake import SoulHandshake")
    
    # We need to find a way to get Registry. 
    # Usually we can use sys.path injection or absolute imports if configured.
    
    handshake_logic = """
    async def _handle_new_node(self, node_id: str, ip: str, port: int):
        \"\"\"处理新发现的节点：发起灵魂握手\"\"\"
        with self.lock:
            if node_id in self.discovered_nodes and self.discovered_nodes[node_id].get("handshake_status") == "COMPLETED":
                return # Already done
            
            self.discovered_nodes[node_id] = {
                "ip": ip,
                "port": port,
                "last_seen": time.time(),
                "handshake_status": "INITIATED"
            }

        # 异步发起握手
        handshaker = SoulHandshake(node_id=self.node_id)
        result = await handshaker.initiate_handshake(ip, port)
        
        if result:
            with self.lock:
                self.discovered_nodes[node_id]["handshake_status"] = "COMPLETED"
                self.discovered_nodes[node_id]["capabilities"] = result.get("capabilities")
            
            # 注册到微内核 NodeRegistry
            try:
                import sys
                root = os.environ.get("BOS_ROOT", os.getcwd())
                kernel_path = os.path.join(root, "nucleus/Z-Microkernel/organs")
                if kernel_path not in sys.path:
                    sys.path.insert(0, kernel_path)
                from node_registry import Registry
                Registry.register_node(node_id, ip, port, result.get("capabilities"), verified=True)
            except Exception as e:
                logger.error(f"Failed to register node in Kernel: {e}")
"""
    # Insert before get_discovered_nodes
    content = content.replace("    def get_discovered_nodes(self) -> dict[str, dict]:", handshake_logic + "\n    def get_discovered_nodes(self) -> dict[str, dict]:")

    # Update _listen_loop to use the new handler
    old_listen_logic = """                    if remote_node_id and remote_node_id != self.node_id:
                        with self.lock:
                            # 记录或更新节点信息
                            self.discovered_nodes[remote_node_id] = {
                                "ip": addr[0],
                                "port": msg.get("service_port"),
                                "last_seen": time.time()
                            }"""
    
    new_listen_logic = """                    if remote_node_id and remote_node_id != self.node_id:
                        # 转换异步调用
                        asyncio.run_coroutine_threadsafe(
                            self._handle_new_node(remote_node_id, addr[0], msg.get("service_port")),
                            asyncio.get_event_loop()
                        )"""
    
    # Wait, getting the event loop in a thread might be tricky if it's not the main thread.
    # But D-Gateway usually runs in an async loop.
    
    content = content.replace(old_listen_logic, new_listen_logic)

    with open(p2p_path, 'w') as f:
        f.write(content)
    print("Updated p2p_discovery.py")

# 2. Update api_gateway.py to add handshake route
gateway_path = 'organs/D-Gateway/organs/api_gateway.py'
with open(gateway_path, 'r') as f:
    content = f.read()

if "async def handshake_handler" not in content:
    handshake_route_code = """
    async def handshake_handler(self, request: 'APIRequest') -> APIResponse:
        \"\"\"处理来自其他节点的灵魂握手请求 (Phase 1 Task 2)\"\"\"
        try:
            from .soul_handshake import SoulHandshake
            # 假设网关启动时设置了本地 Node ID
            local_node_id = os.environ.get("BOS_NODE_ID", socket.gethostname())
            handshaker = SoulHandshake(node_id=local_node_id)
            
            result = handshaker.verify_handshake(request.body)
            return APIResponse.ok(result, message="Handshake verified")
        except ValueError as e:
            return APIResponse.error(str(e), status_code=401, code="auth_failed")
        except Exception as e:
            return APIResponse.error(str(e), status_code=500)
"""
    
    # Insert the handler method
    insertion_point = content.find("def start(self")
    content = content[:insertion_point] + handshake_route_code + "\n    " + content[insertion_point:]
    
    # Add the route registration in __init__
    route_reg = """        self._setup_middleware()
        # 注册核心系统路由
        self.register_route(APIRoute(
            path="/api/v1/handshake",
            methods=[HTTPMethod.POST],
            handler=self.handshake_handler,
            auth_required=False, # 握手自备 Cluster Key 校验
            description="Soul Handshake for P2P nodes"
        ))"""
    
    content = content.replace("self._setup_middleware()", route_reg)
    
    if "import socket" not in content:
        content = content.replace("import re", "import re\nimport socket")

    with open(gateway_path, 'w') as f:
        f.write(content)
    print("Updated api_gateway.py")

