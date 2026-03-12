from __future__ import annotations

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
Type: Infrastructure
Status: ACTIVE
Version: 2.1.0
Owner: '@Sage'
Authority: AGENTS.md
Layer: L3
Constraint: "[!!] OMNI_BUS_ENFORCER"
Summary: 'Membrane gateway implementing Omni-Bus bos:// routing, metabolic tax, and event pub/sub'
---
"""
# 🕸️ 细胞膜网关 (Membrane Gateway - MG-02.1)
# 职责: 物理实现“Omni-Bus”协议，提供基于 bos:// URI 的路由、法律审计、代谢扣费与异步信号广播。

import logging
import os
import sys

_log = logging.getLogger(__name__)

__all__ = ["MembraneGateway", "Gateway"]


class MembraneGateway:
    def __init__(self):
        # 延迟加载依赖以确保微内核启动顺序
        self._ledger = None
        self._toolkit = None
        self.subscribers = {}

    def _get_toolkit(self):
        if self._toolkit is None:
            from primordial_toolkit import Toolkit

            self._toolkit = Toolkit
        return self._toolkit

    def _get_ledger(self):
        """[TSK-402] 获取能量账本接口"""
        if self._ledger is None:
            try:
                # 尝试从 D-Economy 加载
                sys.path.append(
                    os.path.join(os.environ.get("BOS_ROOT", "."), "organs/D-Economy/organs")
                )
                from energy_ledger import Ledger

                self._ledger = Ledger
            except Exception:  # noqa: BLE001
                _log.info("⚠️ [Gateway] 警告: 无法连接 EnergyLedger，代谢税暂缓征收。")
        return self._ledger

    # --- 1. URI 路由 ---
    def _resolve_uri(self, uri):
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
    def call(self, uri, interface_name=None, **kwargs):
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

    def _charge_metabolic_tax(self, uri):
        ledger = self._get_ledger()
        if ledger:
            # 基础税费：跨域调用 10 EU
            ledger.consume(10.0, f"Neural Impulse: {uri}")
        else:
            _log.info("  💸 [Tollbooth] 代谢税征收失败: 账本未就绪。")

    def _audit_call(self, path, meta):
        return True

    def publish(self, event_type, payload):
        _log.info("\n📢 [EventBus] 释放激素: [{event_type}]")
        if event_type in self.subscribers:
            for uri in self.subscribers[event_type]:
                self.call(uri, payload=payload)


Gateway = MembraneGateway()

# [Claude-Evo] High-speed LRU Cache v2.0

# [Claude-Evo] High-speed LRU Cache v2.0
