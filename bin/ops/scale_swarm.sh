#!/bin/bash

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# 内涵: 集群扩容与调度管理脚本
# 外延: Worker进程启动、物理隔离、日志记录、生命周期管理
# 功能: 清理旧进程、启动多层Worker(Claude/Kiro/Gemini等)、日志落盘
# =============================================================================

# 🚀 B-OS Swarm Scaler v1.5 (Anatomy Edition)
# 职责: 使用解剖学路径启动 Worker，确保物理隔离与精准调度。

WORKSPACE=$(pwd)
export BOS_ROOT=$WORKSPACE
# 设置全量 PYTHONPATH，包含所有新分层路径
export PYTHONPATH=$WORKSPACE/nucleus/Z-Microkernel/organs:$WORKSPACE/organs/D-Genesis/organs:$WORKSPACE/organs/D-Economy/organs:$WORKSPACE/organs/D-Memory/organs:$WORKSPACE/organs/D-Immunity/organs:$WORKSPACE/organs/D-Execution/organs

cleanup_bos() {
    echo "🧹 正在执行解剖学级物理清场..."
    pkill -f "$WORKSPACE/nucleus/Z-Microkernel/organs/" || true
    pkill -f "$WORKSPACE/bin/ops/run_bos.py" || true
}

cleanup_bos
mkdir -p support/logs

echo "🌪️ 正在启动算力风暴 (解剖分层模式)..."

# 启动 Worker (指向 nucleus 内部的实际位置)
python3 -u "$WORKSPACE/nucleus/Z-Microkernel/organs/claude_worker.py" > "support/analysis/logs/claude_worker_1.log" 2>&1 &
python3 -u "$WORKSPACE/nucleus/Z-Microkernel/organs/claude_worker.py" > "support/analysis/logs/claude_worker_2.log" 2>&1 &
python3 -u "$WORKSPACE/nucleus/Z-Microkernel/organs/kiro_adapter.py" > "support/analysis/logs/kiro_worker_1.log" 2>&1 &
python3 -u "$WORKSPACE/nucleus/Z-Microkernel/organs/opencode_worker.py" > "support/analysis/logs/opencode_worker_1.log" 2>&1 &
python3 -u "$WORKSPACE/nucleus/Z-Microkernel/organs/gemini_worker.py" > "support/analysis/logs/gemini_worker_1.log" 2>&1 &
python3 -u "$WORKSPACE/nucleus/Z-Microkernel/organs/copilot_worker.py" > "support/analysis/logs/copilot_worker_1.log" 2>&1 &

echo -e "\n✨ 利维坦集群已在 [Nucleus] 层上线。日志记录于 [Support/Logs]。"
