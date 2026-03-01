import os
import shutil
import sys
from pathlib import Path

def genesis_reboot():
    # 强制获取项目根目录 (BOS_ROOT)
    # 如果未设置，假设当前工作目录的父目录或当前目录
    WORKSPACE = Path(os.environ.get("BOS_ROOT", os.getcwd()))
    
    # 核心路径定义
    SPORE_ROOT = WORKSPACE / "nucleus/Z-Spore"
    
    print("\n" + "🌀"*40)
    print("🌌 [Z-Spore] 正在启动解剖学架构自举 (Genesis Cycle v5.0)...")
    print("🌀"*40 + "\n")

    # 1. 引擎神经接驳 (SSOT Mapping)
    # 格式: (种子库源路径, 物理执行目标路径)
    engines = [
        # --- 内核层 (Nucleus) ---
        ("init/bootloader.py", "nucleus/Z-Microkernel/organs/bootloader.py"),
        ("engine/env_resolver.py", "nucleus/Z-Microkernel/organs/env_resolver.py"),
        ("engine/llm_adapter.py", "nucleus/Z-Microkernel/organs/llm_adapter.py"),
        ("init/base_membrane.py", "nucleus/Z-Microkernel/organs/base_membrane.py"),
        ("engine/cognitive_bus.py", "nucleus/Z-Microkernel/organs/cognitive_bus.py"),
        ("engine/archetype_distiller.py", "nucleus/Z-Microkernel/organs/archetype_distiller.py"),
        ("engine/membrane_gateway.py", "nucleus/Z-Microkernel/organs/membrane_gateway.py"),
        ("engine/capability_registry.py", "nucleus/Z-Microkernel/organs/capability_registry.py"),
        ("engine/a2a_protocol.py", "nucleus/Z-Microkernel/organs/a2a_protocol.py"),
        ("engine/synapse_hub.py", "nucleus/Z-Microkernel/organs/synapse_hub.py"),
        ("engine/cognitive_gateway.py", "nucleus/Z-Microkernel/organs/cognitive_gateway.py"),
        ("engine/refinement_daemon.py", "nucleus/Z-Microkernel/organs/refinement_daemon.py"),
        ("engine/agent_daemon_base.py", "nucleus/Z-Microkernel/organs/agent_daemon_base.py"),
        ("engine/claude_worker.py", "nucleus/Z-Microkernel/organs/claude_worker.py"),
        ("engine/kiro_adapter.py", "nucleus/Z-Microkernel/organs/kiro_adapter.py"),
        ("engine/opencode_worker.py", "nucleus/Z-Microkernel/organs/opencode_worker.py"),
        ("engine/gemini_worker.py", "nucleus/Z-Microkernel/organs/gemini_worker.py"),
        ("engine/copilot_worker.py", "nucleus/Z-Microkernel/organs/copilot_worker.py"),
        ("engine/leviathan_dashboard.py", "nucleus/Z-Microkernel/organs/leviathan_dashboard.py"),
        ("engine/compute_harvester.py", "nucleus/Z-Microkernel/organs/compute_harvester.py"),
        
        # --- 器官层 (Organs) ---
        ("engine/primordial_toolkit.py", "organs/D-Genesis/organs/primordial_toolkit.py"),
        ("engine/resource_telemetry.py", "organs/D-Immunity/organs/resource_telemetry.py"),
        ("engine/sync_usage_to_eu.py", "organs/D-Economy/organs/sync_usage_to_eu.py")
    ]
    
    for src, dst in engines:
        src_abs = SPORE_ROOT / src
        dst_abs = WORKSPACE / dst
        
        # 确保目标父目录存在
        os.makedirs(dst_abs.parent, exist_ok=True)
        
        # 清理旧链接
        if dst_abs.exists() or dst_abs.is_symlink():
            dst_abs.unlink()
        
        if src_abs.exists():
            # 使用相对路径建立链接，增强可移植性
            rel_src = os.path.relpath(src_abs, dst_abs.parent)
            dst_abs.symlink_to(rel_src)
            print(f"  🔗 [Link] {dst} -> {src}")
        else:
            print(f"  ⚠️ [Skip] Source missing: {src}")

    print("\n✨ [Z-Spore] 全域解剖学神经接驳完成。系统已实现高保真分层。")

if __name__ == "__main__":
    genesis_reboot()
