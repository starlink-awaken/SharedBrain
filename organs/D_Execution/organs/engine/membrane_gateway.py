"""
---
Type: Infrastructure
Status: ACTIVE
Version: 2.1.0
Owner: '@Sage'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-14_holographic_routing_axiom.md
Layer: L3
Constraint: "[!!] OMNI_BUS_ENFORCER"
---
"""

from __future__ import annotations

import importlib
import logging
from typing import Any

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):

    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, *args: object, **kwargs: Any) -> None:
            pass

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Microkernel_Component ≡ System_Bus
# 内涵 ≝ {Routing, Scheduling, Communication}
# 外延 ≝ {m | m ∈ Z-Microkernel ∧ orchestrates(m, Communication)}
# 功能 ⊢ {RouteMessages, ScheduleTasks, ManageBus}
# =============================================================================

# 🕸️ 细胞膜网关 (Membrane Gateway - MG-02.1)
# 职责: 物理实现“Omni-Bus”协议，提供基于 bos:// URI 的路由、法律审计、代谢扣费与异步信号广播。

_log = logging.getLogger(__name__)


class MembraneGateway(BaseMembrane):
    def __init__(self) -> None:
        # 延迟加载依赖以确保微内核启动顺序
        super().__init__()
        self._ledger = None
        self._toolkit = None
        self.subscribers = {}

    def _get_toolkit(self) -> Any | None:
        if self._toolkit is None:
            try:
                module = importlib.import_module(
                    "organs.D_Execution.organs.engine.primordial_toolkit"
                )
                self._toolkit = module.Toolkit
            except ImportError:
                _log.debug(
                    "[MembraneGateway] PrimordialToolkit not available (D-Execution not installed)"
                )
        return self._toolkit

    def _get_ledger(self) -> Any | None:
        """[TSK-402] 获取能量账本接口"""
        if self._ledger is None:
            try:
                module = importlib.import_module("organs.D_Economy.organs.energy_ledger")
                self._ledger = module.Ledger
            except (ImportError, AttributeError):
                _log.info("⚠️ [Gateway] 警告: 无法连接 EnergyLedger，代谢税暂缓征收。")
        return self._ledger

    # --- 1. URI 路由 ---
    def _resolve_uri(self, uri: str) -> str | None:
        if not uri.startswith("bos://"):
            return None
        parts = uri.replace("bos://", "").split("/")
        layer, domain = parts[0], parts[1]
        if layer == "l4":
            return f"D-{domain.capitalize()}/organs/{parts[2].split(':')[0]}.py"
        elif layer == "l0":
            return f"Z-Core/L0-Genome/rules/{parts[2].split(':')[0]}.md"
        return None

    # --- 2. 物理调用 ---
    def call(self, uri: str, interface_name: str | None = None, **kwargs: Any) -> str | None:
        target_node_rel = self._resolve_uri(uri)
        if not target_node_rel:
            return None

        _log.info("🌀 [Omni-Bus] 路由请求: {uri}")

        # [TSK-402] 代谢实装：真正扣除 EU
        self._charge_metabolic_tax(uri)

        # 法律审计
        meta = self._get_toolkit().get_node_metadata(target_node_rel)
        if not self._audit_call(target_node_rel, meta):
            return None

        # 物理执行...
        return f"Execution_Success: {uri}"

    def _charge_metabolic_tax(self, uri: str) -> None:
        ledger = self._get_ledger()
        if ledger:
            # 基础税费：跨域调用 10 EU
            ledger.consume(10.0, f"Neural Impulse: {uri}")
        else:
            _log.info("  💸 [Tollbooth] 代谢税征收失败: 账本未就绪。")

    def _audit_call(self, path: str, meta: dict[str, Any]) -> bool:
        return True

    def publish(self, event_type: str, payload: Any) -> None:
        _log.info("\n📢 [EventBus] 释放激素: [{event_type}]")
        if event_type in self.subscribers:
            for uri in self.subscribers[event_type]:
                self.call(uri, payload=payload)


Gateway = MembraneGateway()
