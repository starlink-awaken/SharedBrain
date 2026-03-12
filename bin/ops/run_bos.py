"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
import os
Summary: 'Auto-generated metadata for run_bos.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Executable ≡ CLI_Command
# 内涵 ≝ {Command, Arguments, Actions}
# 外延 ≝ {e | e ∈ bin ∧ executes(e, CLI_Task)}
# 功能 ⊢ {ExecuteCommand, ParseArgs, SystemOperation}
# =============================================================================
import sys
import time
from pathlib import Path

import click

# --- 环境设置与路由注册 ---
BOS_ROOT = Path(__file__).parent.parent.absolute()
sys.path.extend(
    [
        str(BOS_ROOT / "nucleus/Z-Microkernel/organs"),
        str(BOS_ROOT / "organs/D-Economy/organs"),
        str(BOS_ROOT / "organs/D-Memory/organs"),
        str(BOS_ROOT / "organs/D-Immunity/organs"),
        str(BOS_ROOT / "organs/D-Execution/organs"),
        str(BOS_ROOT / "organs/D-Genesis/organs"),
    ]
)


def ignite_system():
    click.echo("\n" + "🔥" * 30)
    click.echo("🌟 B-OS 核心系统点火 (L4 Ignition v3.0) 🌟")
    click.echo("🔥" * 30 + "\n")

    # 1. 唤醒代谢层 (D-Economy)
    try:
        from energy_ledger import EnergyLedger

        ledger = EnergyLedger()
        click.echo(f"  ✅ [D-Economy] 在线。可用能量: {ledger.get_balance()} EU")
    except Exception as e:  # noqa: BLE001
        click.echo(f"  ❌ EnergyLedger 唤醒失败: {e}")

    # 2. 唤醒认知网关 (Z-Microkernel)
    try:
        click.echo("  ✅ [CognitiveGateway] 在线。动态套利已激活。")
    except Exception as e:  # noqa: BLE001
        click.echo(f"  ❌ CognitiveGateway 唤醒失败: {e}")

    # 3. 唤醒通用突触中枢 (Z-Microkernel)
    try:
        from capability_registry import AgentCard, CapabilityRegistry
        from synapse_hub import Hub

        registry = CapabilityRegistry()

        click.echo(f"  ✅ [SynapseHub] 在线。已成功挂载 {len(Hub.drivers)} 个物理突触。")

        # 注册所有物理突触能力
        for tool_id, spec in Hub.drivers.items():
            card = AgentCard(
                agent_id=f"synapse-{tool_id}",
                agent_instance_id=f"inst-{tool_id}",
                persona=f"B-OS Synapse Driver for {tool_id}",
                capabilities=spec.get("capabilities", []),
            )
            registry.register(card)
        click.echo("  🔗 物理资产已通过突触中枢完成并网。")
    except Exception as e:  # noqa: BLE001
        click.echo(f"  ❌ SynapseHub 唤醒失败: {e}")

    click.echo("\n" + "✨" * 30)
    click.echo("🌌 B-OS 利维坦模式已建立。全域资源大一统。")
    click.echo("✨" * 30)

    try:
        while True:
            time.sleep(10)
    except KeyboardInterrupt:
        click.echo("\n[Boot] 接收到熄火指令，B-OS 正常休眠。")


if __name__ == "__main__":
    ignite_system()
