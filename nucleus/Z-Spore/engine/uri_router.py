# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Z_Spore_Component ≡ System_Core
# 内涵 ≝ {Bootstrap, Genesis, DNA_Management}
# 外延 ≝ {c | c ∈ Z-Spore ∧ essential(c, System)}
# 功能 ⊢ {InitializeSystem, ManageDNA, BootstrapArchitecture}
# =============================================================================

"""
---
Type: Organ
Status: ACTIVE
Version: 2.0.0
Owner: '@Kiro'
Authority: Z-Spore/dna/R0-ACT-SYS-AX01-14_holographic_routing_axiom.md
Layer: L1
Constraint: "[!!] URI_ROUTER_HOLOGRAPHIC"
---

URI Router - BOS-URI 路由器

职责:
- 解析 BOS-URI
- 路由到对应的 organ
- 返回可调用对象

作者: Kiro (Phase 3 - T3.4)
日期: 2026-03-01
状态: 生产就绪
"""
import sys
from collections.abc import Callable
from typing import Any
import logging

_log = logging.getLogger(__name__)

class URIRouter:
    """BOS-URI 路由器 - 实现全息拓扑路由公理"""



class URIRouter:
    """BOS-URI 路由器 - 实现全息拓扑路由公理"""

    def __init__(self):
        """
        初始化 URI 路由器

        注册所有可路由的 organ 和资源
        """
        self.routes: dict[str, dict[str, Callable]] = {
            "agent": {},
            "tool": {},
            "execution": {},
            "microkernel": {},
        }

        # 自动注册 D-Execution organs
        self._auto_register_execution_organs()

        _log.info("[*] URIRouter initialized")

    def _auto_register_execution_organs(self):
        """自动注册 D-Execution 域的 organs"""
        try:
            sys.path.insert(0, "D-Execution/organs")

            # 注册 ExecutionCoordinator
            from execution_coordinator import Coordinator

            self.register("execution", "coordinator", Coordinator.call)

            # 注册 AgentOrchestrator
            from agent_orchestrator import Orchestrator

            self.register("agent", "orchestrator", Orchestrator)

            # 注册 ToolDispatcher
            from tool_dispatcher import Dispatcher

            self.register("tool", "dispatcher", Dispatcher.call)

            _log.info("[*] D-Execution organs registered")

        except Exception as e:
            _log.info("⚠️ [URIRouter] Failed to auto-register organs: {e}")

    def resolve(self, uri: str) -> Callable | None:
        """
        解析 BOS-URI 并返回可调用对象

        URI 格式: bos://{domain}/{resource}/{action}

        支持的 domain:
        - agent: Agent Workers
        - tool: CLI Tools
        - execution: Execution Coordinator
        - microkernel: Microkernel Organs

        Args:
            uri: BOS-URI 字符串

        Returns:
            callable: 可调用对象 (函数或方法)

        Raises:
            ValueError: URI 格式错误
            KeyError: 资源不存在
        """
        # 验证 URI 格式
        if not uri.startswith("bos://"):
            raise ValueError(f"Invalid URI scheme. Expected 'bos://', got '{uri}'")

        # 解析 URI
        path = uri[6:]  # 移除 'bos://'
        parts = path.split("/")

        if len(parts) < 2:
            raise ValueError(f"Invalid URI format: {uri}. Expected bos://domain/resource[/action]")

        domain = parts[0]
        resource = parts[1]

        # 验证 domain
        if domain not in self.routes:
            raise KeyError(f"Unknown domain: {domain}")

        # 查找资源
        if resource not in self.routes[domain]:
            raise KeyError(f"Resource '{resource}' not found in domain '{domain}'")

        return self.routes[domain][resource]

    def register(self, domain: str, resource: str, handler: Callable) -> None:
        """
        注册新的 URI 处理器

        Args:
            domain: 域名 (如 'agent', 'tool')
            resource: 资源名称 (如 'kiro-cli', 'docker')
            handler: 处理器函数
        """
        if domain not in self.routes:
            self.routes[domain] = {}

        self.routes[domain][resource] = handler
        _log.info("✅ [URIRouter] Registered: bos://{domain}/{resource}")

    def unregister(self, domain: str, resource: str) -> bool:
        """
        注销 URI 处理器

        Args:
            domain: 域名
            resource: 资源名称

        Returns:
            success: 是否成功注销
        """
        if domain not in self.routes:
            return False

        if resource not in self.routes[domain]:
            return False

        del self.routes[domain][resource]
        _log.info("[*] Unregistered: bos://{domain}/{resource}")
        return True

    def list_routes(self) -> dict[str, Any]:
        """
        列出所有已注册的路由

        Returns:
            routes: {
                'agent': [...],
                'tool': [...],
                'execution': [...],
                'microkernel': [...]
            }
        """
        result = {}
        for domain, resources in self.routes.items():
            result[domain] = list(resources.keys())
        return result

    def call(self, uri: str, params: dict[str, Any] = None) -> Any:
        """
        通过 URI 调用资源 (便捷方法)

        Args:
            uri: BOS-URI 字符串
            params: 调用参数

        Returns:
            result: 调用结果
        """
        # 特殊处理: 如果是 execution coordinator，直接调用
        if (
            uri.startswith("bos://execution/")
            or uri.startswith("bos://agent/")
            or uri.startswith("bos://tool/")
        ):
            try:
                from execution_coordinator import Coordinator

                return Coordinator.call(uri, params)
            except Exception as e:
                return {"status": "error", "message": f"Failed to call URI: {str(e)}"}

        # 否则解析并调用
        try:
            handler = self.resolve(uri)
            if params:
                return handler(uri, params)
            else:
                return handler(uri)
        except Exception as e:
            return {"status": "error", "message": f"Failed to resolve URI: {str(e)}"}


# 全局单例
Router = URIRouter()
