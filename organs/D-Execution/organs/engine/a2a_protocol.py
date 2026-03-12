"""
---
Type: Module
Status: ACTIVE
Layer: L3
---
"""
from __future__ import annotations

import importlib.util
import json
import logging
import os
import sys
import time
import uuid
from typing import Any

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Microkernel_Component ≡ System_Bus
# 内涵 ≝ {Routing, Scheduling, Communication}
# 外延 ≝ {m | m ∈ Z-Microkernel ∧ orchestrates(m, Communication)}
# 功能 ⊢ {RouteMessages, ScheduleTasks, ManageBus}
# =============================================================================

"""
---
Type: Protocol
Status: ACTIVE
Version: 1.1.0
Owner: '@Claude-Code'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L2
Constraint: "[!!] A2A_JSON_RPC_STRICT"
Summary: "A2A Swarm Protocol with SynapseRouter bridge for unified envelope routing"
---
"""
# 📨 A2A 集群通讯协议 (Agent-to-Agent Swarm Protocol)
# 职责: 执行《A2A 异步 JSON-RPC 路由协议 v1.0》。管理 Agent 间消息封装、税费代扣与动态路由。

_log = logging.getLogger(__name__)
# 必须继承基础物理沙盒膜
try:
    from base_membrane import BaseMembrane
except ImportError:
    sys.path.append(os.path.join(os.getcwd(), "nucleus/Z-Microkernel/organs"))
    from base_membrane import BaseMembrane


# 异常定义
class A2AProtocolError(Exception):
    pass


class AuthError(A2AProtocolError):
    pass


class RoutingError(A2AProtocolError):
    pass


class A2AProtocol(BaseMembrane):
    """B-OS 集群通讯的物理协议层。

    负责将 Agent 的逻辑请求封装为 JSON-RPC 帧，并对接能量与注册中心。
    """

    def __init__(self):
        super().__init__(metadata_path="Z-Microkernel/organs/a2a_protocol.py")
        self.version = "1.0.0"

        # 懒加载器官，避免初始化顺序死锁
        self._energy_ledger = None
        self._registry = None

        # 消息追踪 (简单的内存记录，用于统计)
        self._msg_count = 0
        self._error_count = 0

        self.initialize()

    def _get_energy_ledger(self):
        if not self._energy_ledger:
            try:
                import sys

                sys.path.append(os.path.join(os.getcwd(), "organs/D-Economy/organs"))
                from energy_ledger import EnergyLedger

                self._energy_ledger = EnergyLedger()
            except (TypeError, ValueError, AttributeError):
                _log.info("[!] A2A failed to load EnergyLedger: {e}")
        return self._energy_ledger

    def _get_registry(self):
        if not self._registry:
            try:
                import sys

                sys.path.append(os.path.join(os.getcwd(), "nucleus/Z-Microkernel/organs"))
                from capability_registry import CapabilityRegistry

                self._registry = CapabilityRegistry()
            except (TypeError, ValueError, AttributeError):
                _log.info("[!] A2A failed to load CapabilityRegistry: {e}")
        return self._registry
        if not self._energy_ledger:
            try:
                sys.path.append(os.path.join(os.getcwd(), "organs/D-Economy/organs"))
                spec = importlib.util.spec_from_file_location(
                    "energy_ledger", "organs/D-Economy/organs/energy_ledger.py"
                )
                mod = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(mod)
                self._energy_ledger = mod.EnergyLedger()
            except (TypeError, ValueError, AttributeError):
                _log.info("[!] A2A failed to load EnergyLedger: {e}")
        return self._energy_ledger

    def _get_registry(self):
        if not self._registry:
            try:
                sys.path.append(os.path.join(os.getcwd(), "nucleus/Z-Microkernel/organs"))
                spec = importlib.util.spec_from_file_location(
                    "capability_registry", "nucleus/Z-Microkernel/organs/capability_registry.py"
                )
                mod = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(mod)
                self._registry = mod.CapabilityRegistry()
            except (TypeError, ValueError, AttributeError):
                _log.info("[!] A2A failed to load CapabilityRegistry: {e}")
        return self._registry

    def initialize(self) -> None:
        """初始化 A2A 协议栈连接。"""
        # 确保基础环境可用
        pass

    def _deduct_tax(self, agent_id: str, operation: str) -> bool:
        """从能量账本扣除操作税。"""
        ledger = self._get_energy_ledger()
        if not ledger:
            return True  # 如果账本挂了，暂时允许通过（根据系统级降级策略）
        try:
            # A2A 操作标准税
            ledger.deduct_eu(agent_id, f"A2A_{operation}", ref_id=f"MSG_{int(time.time())}")
            return True
        except (TypeError, ValueError, AttributeError) as e:
            _log.error("%s: %s", type(e).__name__, e)
            return False

    def send_request(
        self, from_agent: str, to_agent: str, method: str, params: dict[str, Any]
    ) -> dict[str, Any]:
        """发起 A2A 请求（封装 JSON-RPC 2.0）。"""
        # 1. 扣税 (A2A_REQUEST)
        if not self._deduct_tax(from_agent, "REQUEST"):
            raise AuthError("Insufficient EU for A2A communication.")

        msg_id = str(uuid.uuid4())
        frame = {
            "jsonrpc": "2.0",
            "id": msg_id,
            "method": method,
            "params": params,
            "metadata": {
                "sender": from_agent,
                "receiver": to_agent,
                "timestamp": time.time(),
                "version": self.version,
            },
        }

        self._msg_count += 1
        # 在物理层，实际发送应由底层 transport 或 MCP 路由完成
        # 这里返回封装好的帧供上层调度
        return frame

    def send_response(
        self,
        from_agent: str,
        request_id: str,
        result: Any | None = None,
        error: dict | None = None,
    ) -> dict[str, Any]:
        """发起 A2A 响应。"""
        # 响应通常免税，或计入请求方预支（Kiro 协议 v1.0）
        frame = {
            "jsonrpc": "2.0",
            "id": request_id,
            "metadata": {"sender": from_agent, "timestamp": time.time(), "version": self.version},
        }
        if error:
            frame["error"] = error
            self._error_count += 1
        else:
            frame["result"] = result

        return frame

    def send_notification(
        self, from_agent: str, method: str, params: dict[str, Any]
    ) -> dict[str, Any]:
        """发起 A2A 通知（无 ID，无响应）。"""
        if not self._deduct_tax(from_agent, "NOTIFICATION"):
            raise AuthError("Insufficient EU for A2A notification.")

        frame = {
            "jsonrpc": "2.0",
            "method": method,
            "params": params,
            "metadata": {"sender": from_agent, "timestamp": time.time(), "version": self.version},
        }
        return frame

    def handle_incoming_message(self, raw_frame: str | dict) -> dict[str, Any]:
        """解析并校验入站消息。"""
        try:
            if isinstance(raw_frame, str):
                frame = json.loads(raw_frame)
            else:
                frame = raw_frame

            # 基础协议校验
            if frame.get("jsonrpc") != "2.0":
                raise A2AProtocolError("Invalid JSON-RPC version.")

            return frame
        except (json.JSONDecodeError, OSError) as e:
            self._error_count += 1
            raise A2AProtocolError(f"Message corruption: {e}") from e

    def route_to_agent(self, request_frame: dict[str, Any]) -> str:
        """基于 CapabilityRegistry 进行动态路由。

        如果 receiver 为 'auto', 则寻找最匹配的 Agent。
        优先通过 SynapseRouter 路由；降级为 CapabilityRegistry。
        """
        meta = request_frame.get("metadata", {})
        receiver = meta.get("receiver")

        if receiver and receiver != "auto":
            return receiver  # 点对点直连

        # 优先走 SynapseRouter（统一 MessageEnvelope 路由层）
        envelope = self.frame_to_envelope(request_frame)
        success, result = self._route_via_synapse(envelope)
        if success:
            return result if isinstance(result, str) else request_frame.get("id", "routed")

        # 降级: CapabilityRegistry 撮合
        registry = self._get_registry()
        if not registry:
            raise RoutingError("CapabilityRegistry unavailable.")

        required = [request_frame.get("method")]
        from capability_registry import TaskRequest  # noqa: PLC0415

        req = TaskRequest(
            task_id=request_frame.get("id", "tmp"), required_capabilities=required, priority=2
        )

        best_inst = registry.find_best_agent(req)
        if not best_inst:
            raise RoutingError(f"No available agents for capability: {required}")

        return best_inst

    def frame_to_envelope(self, frame: dict[str, Any]) -> Any:
        """将 A2A JSON-RPC 帧转换为 MessageEnvelope（供 SynapseRouter 使用）。

        返回 MessageEnvelope 实例，或在无法导入时返回 None。
        """
        try:
            from nucleus.interfaces.synapse import MessageEnvelope
        except ImportError:
            try:
                from synapse import MessageEnvelope  # type: ignore[no-redef]
            except ImportError:
                return None

        meta = frame.get("metadata", {})
        return MessageEnvelope(
            id=frame.get("id", str(uuid.uuid4())),
            source=meta.get("sender", ""),
            target=meta.get("receiver", ""),
            type="COMMAND",
            payload={"method": frame.get("method", ""), "params": frame.get("params", {})},
            eu_budget=meta.get("eu_budget", 0.0),
        )

    def _route_via_synapse(self, envelope: Any) -> tuple[bool, Any]:
        """尝试通过 SynapseRouter 路由 MessageEnvelope。

        Returns:
            (success, result): success=True 时 result 为路由结果。
        """
        if envelope is None:
            return False, None
        try:
            from synapse_router import get_synapse_router

            router = get_synapse_router()
            return router.route(envelope)
        except (ImportError, AttributeError, RuntimeError) as exc:
            _log.debug("SynapseRouter unavailable, falling back: %s", exc)
            return False, None

    def fanout(
        self,
        from_agent: str,
        targets: list[str],
        method: str,
        params: dict[str, Any],
        timeout_per_agent: float = 30.0,
    ) -> list[tuple[str, bool, Any]]:
        """Deliver a message to all *targets* in parallel.

        Each target gets its own independent send_request call executed
        concurrently via a thread pool.  Errors are captured per-target —
        one failing agent never prevents the others from receiving the message.

        Args:
            from_agent:          Sender identity (passed through to send_request).
            targets:             List of recipient agent IDs.
            method:              JSON-RPC method name.
            params:              Method parameters (shared across all targets).
            timeout_per_agent:   Per-target send timeout in seconds (best-effort;
                                 enforced on the as_completed wait).

        Returns:
            List of ``(agent_id, success, response_or_error)`` tuples — one per
            target, in completion order.  ``success`` is False when an exception
            was raised; ``response_or_error`` is then a string representation of
            the exception.  Never raises.
        """
        import concurrent.futures

        results: list[tuple[str, bool, Any]] = []

        if not targets:
            return results

        def _send_one(target: str) -> tuple[str, bool, Any]:
            try:
                resp = self.send_request(from_agent, target, method, params)
                return (target, True, resp)
            except Exception as exc:  # noqa: BLE001
                _log.warning("fanout: send to %s failed: %s", target, exc)
                return (target, False, str(exc))

        max_workers = min(len(targets), 16)
        with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as pool:
            futures = {pool.submit(_send_one, t): t for t in targets}
            for fut in concurrent.futures.as_completed(
                futures, timeout=timeout_per_agent + 5
            ):
                results.append(fut.result())

        return results

    def get_stats(self) -> dict[str, Any]:
        return {
            "total_messages": self._msg_count,
            "total_errors": self._error_count,
            "protocol_version": self.version,
        }

    def validate_internal_state(self) -> bool:
        # A2A 是无状态协议层，主要校验依赖项
        return self._get_energy_ledger() is not None and self._get_registry() is not None


if __name__ == "__main__":
    pass
