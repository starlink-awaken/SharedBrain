"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# 内涵: 真实算力消化机制集成测试
# 外延: LLM调用、DAG拆解、拓扑验证、实际运行
# 功能: 测试真实LLM集成、验证复杂意图拆解、检查任务依赖拓扑
# =============================================================================
import os
import sys
from pathlib import Path

# --- 🚀 B-OS 环境神经接驳 ---
BOS_ROOT = Path(os.getcwd())
sys.path.append(os.path.join(BOS_ROOT, "nucleus/Z-Microkernel/organs"))
sys.path.append(os.path.join(BOS_ROOT, "organs/D-Execution/organs"))

from intent_digestor import Digestor


def run_real_digestion():
    print("🔥 [Real-World Test] 启动真实算力进行复杂意图研磨...")

    # 建立一个复杂的、模糊的意图
    raw_intent = "建立一套自动化的单元测试覆盖率监控系统，并与能量奖励挂钩"

    # 摄入
    root = Digestor.ingest(raw_intent)
    print(f"🍽️  意图摄入成功: {root.id}")

    # 真实消化 (强制使用 LLM)
    # 注意：这会真实调用本地 127.0.0.1:11434 的 Ollama
    sub_particles = Digestor.digest(root, use_llm=True)

    print("\n📊 [Result] 利维坦拆解出的任务拓扑 (DAG):")
    for i, p in enumerate(sub_particles):
        deps_str = ", ".join(p.dependencies) if p.dependencies else "None"
        print(f"  [{i}] {p.id}: {p.intent}")
        print(f"      能力需求: {p.required_capabilities}")
        print(f"      预估能量: {p.estimated_eu} EU")
        print(f"      依赖项: {deps_str}")


if __name__ == "__main__":
    run_real_digestion()
