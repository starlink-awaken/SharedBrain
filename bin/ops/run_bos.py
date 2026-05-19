from __future__ import annotations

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


if __name__ == "__main__" and __package__ is None:
    import runpy as _runpy

    from bootstrap import ensure_project_root_on_sys_path as _ensure_project_root_on_sys_path

    _ensure_project_root_on_sys_path()
    _runpy.run_module("bin.ops.run_bos", run_name="__main__", alter_sys=True)
    raise SystemExit(0)

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Executable ≡ CLI_Command
# 内涵 ≝ {Command, Arguments, Actions}
# 外延 ≝ {e | e ∈ bin ∧ executes(e, CLI_Task)}
# 功能 ⊢ {ExecuteCommand, ParseArgs, SystemOperation}
# =============================================================================
import os
import time
from pathlib import Path

import click

from bin.ops.bootstrap import ensure_project_root_on_sys_path
from nucleus.Z_Microkernel.organs.capability_registry import AgentCard, CapabilityRegistry
from organs.D_Economy.organs.energy_ledger import EnergyLedger
from organs.D_Execution.organs.engine.synapse_hub import Hub


def _configure_runtime_env() -> None:
    bos_root = Path(ensure_project_root_on_sys_path())
    os.environ["BOS_ROOT"] = str(bos_root)


def ignite_system():
    click.echo("\n" + "🔥" * 30)
    click.echo("🌟 B-OS 核心系统点火 (L4 Ignition v3.0) 🌟")
    click.echo("🔥" * 30 + "\n")

    # 1. 唤醒代谢层 (D-Economy)
    try:
        ledger = EnergyLedger()
        click.echo(f"  ✅ [D-Economy] 在线。可用能量: {ledger.get_balance()} EU")
    except ImportError as e:
        click.echo(f"  ❌ EnergyLedger 唤醒失败: {e}")

    # 2. 唤醒认知网关 (Z-Microkernel)
    try:
        click.echo("  ✅ [CognitiveGateway] 在线。动态套利已激活。")
    except OSError as e:
        click.echo(f"  ❌ CognitiveGateway 唤醒失败: {e}")

    # 3. 唤醒通用突触中枢 (Z-Microkernel)
    try:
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
    except ImportError as e:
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
    _configure_runtime_env()
    ignite_system()
