from __future__ import annotations
"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: docs/archive/legacy_20260428/demos/AGENTS.md
Layer: L3
---
"""

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Demo Real Execution ≡ Module
# 内涵 ≝ {Demo, Real, Execution}
# 外延 ≝ {e | e ∈ Demos ∧ implements(e, DemoRealExecution)}
# 功能 ⊢ {Demo_Real, Real_Execution, Execution_Init}
# =============================================================================
import asyncio
import importlib.util
import os
from pathlib import Path

bootstrap_path = Path(__file__).with_name("bootstrap.py")
spec = importlib.util.spec_from_file_location("demos_bootstrap", bootstrap_path)
if spec is None or spec.loader is None:
    raise ImportError(f"Cannot load bootstrap helper from {bootstrap_path}")
bootstrap_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bootstrap_module)
ensure_project_root_on_sys_path = bootstrap_module.ensure_project_root_on_sys_path

ensure_project_root_on_sys_path(os.getcwd())

from nucleus.Z_Microkernel.organs.uri_router import Router
from organs.D_Economy.organs.energy_ledger import Ledger


async def run_real_physical_execution():
    print("=" * 60)
    print("⚡ 启动 B-OS 物理微内核路由真实执行演示 ⚡")
    print("=" * 60)

    # 模拟 Daemon 启动时的器官自动注册
    def ledger_handler(uri: str, params: dict):
        if uri.endswith("/balance"):
            return {"status": "success", "data": Ledger.get_balance()}
        elif uri.endswith("/deduct"):
            return Ledger.deduct_eu(
                params.get("agent_id", "TEST_AGENT"),
                "DEMO",
                "demo01",
                params.get("amount", 10.0),
            )
        return {"status": "error", "message": "Unknown action"}

    Router.register("economy", "ledger", ledger_handler)

    # 1. 查看当前的能量余额 (通过直接方法)
    initial_balance = Ledger.get_balance()
    print(f"\n🔋 [D-Economy] 初始化系统能量余额: {initial_balance:,.2f} EU")

    print("\n[1/3] 📡 正在向微内核路由派发读取余额请求...")
    print("      意图目标: bos://economy/ledger/balance")

    # 2. 真实调用 (这会跨过微内核路由)
    result = await Router.call("bos://economy/ledger/balance", {})
    print(f"      ✅ 路由返回: {result}")

    print("\n[2/3] 💸 正在向微内核路由派发扣费请求...")
    print("      意图目标: bos://economy/ledger/deduct (金额: 15.50 EU)")
    deduct_result = await Router.call("bos://economy/ledger/deduct", {"agent_id": "@Creator", "amount": 15.50})
    print(f"      ✅ 路由返回: {deduct_result}")

    # 3. 验证物理世界的影响
    print("\n[3/3] 🔬 验证物理世界影响...")

    # 验证余额是否真实被扣除
    final_balance = Ledger.get_balance()
    print(f"\n🔋 [D-Economy] 物理数据库中的最终能量余额: {final_balance:,.2f} EU")

    if final_balance < initial_balance:
        print(f"  -> 💸 能量代谢正常运转，成功经过路由物理扣除: {initial_balance - final_balance:,.2f} EU")

    print("\n" + "=" * 60)
    print("🎉 真实微内核物理链路验证完成 🎉")
    print("=" * 60)

if __name__ == "__main__":
    asyncio.run(run_real_physical_execution())
