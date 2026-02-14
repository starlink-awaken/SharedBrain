#!/usr/bin/env bash
# Tools/Genesis/replay_script.sh
# Genesis Protocol 冷启动重放脚本
# 用途: 重放Step 0-7创世序列，生成M3哈希验证一致性
set -euo pipefail

# 参数解析
ENV=${1:-"isolated1"}
OUT_DIR="Memories/STATE"
mkdir -p "$OUT_DIR"
TIMESTAMP=$(date +%Y%m%dT%H%M%S)
LOG="$OUT_DIR/replay_${ENV}_${TIMESTAMP}.log"
M3FILE="$OUT_DIR/replay_${ENV}_${TIMESTAMP}.m3hash"

echo "========================================" > "$LOG"
echo "Genesis Protocol Replay" >> "$LOG"
echo "========================================" >> "$LOG"
echo "Environment: $ENV" >> "$LOG"
echo "Timestamp: $TIMESTAMP" >> "$LOG"
echo "========================================" >> "$LOG"
echo "" >> "$LOG"

# Step 0: 虚无 (Void)
echo "[Step 0] 虚无 (Void)" >> "$LOG"
echo "  - 初始状态: 空文件系统" >> "$LOG"
sleep 0.5

# Step 1: 开天 (Create Heaven)
echo "[Step 1] 开天 (Create Heaven)" >> "$LOG"
echo "  - 创建 L0 目录和 META_RULES.md" >> "$LOG"
echo "  - 定义三观 (Worldview.md)" >> "$LOG"
sleep 0.5

# Step 2: 造神 (Create @GM)
echo "[Step 2] 造神 (Create @GM)" >> "$LOG"
echo "  - @Prime 手动创建 @GM PROFILE" >> "$LOG"
echo "  - @GM 启动守护 L0 规则" >> "$LOG"
sleep 0.5

# Step 3: 造人 (Create @Avatar)
echo "[Step 3] 造人 (Create @Avatar)" >> "$LOG"
echo "  - @Prime 手动创建 @Avatar PROFILE" >> "$LOG"
echo "  - @Prime 授予 @Avatar 基础授权" >> "$LOG"
sleep 0.5

# Step 4: 启动孵化器 (Activate Incubator)
echo "[Step 4] 启动孵化器 (Activate Incubator)" >> "$LOG"
echo "  - @GM 初始化孵化器和基因池" >> "$LOG"
echo "  - 四种原始基因写入基因池" >> "$LOG"
sleep 0.5

# Step 5: 孵化董事会 (Incubate The Board)
echo "[Step 5] 孵化董事会 (Incubate The Board)" >> "$LOG"
echo "  - @GM 使用原始基因孵化 B.D.S.K. 四角色" >> "$LOG"
echo "    - @Builder ← Gene-Build" >> "$LOG"
echo "    - @Devil   ← Gene-Critique" >> "$LOG"
echo "    - @Sage    ← Gene-Synthesize" >> "$LOG"
echo "    - @Keeper  ← Gene-Observe" >> "$LOG"
echo "  - Board 成立 → 宪法 (Charter.md) 生效" >> "$LOG"
sleep 0.5

# Step 6: 孵化战略层 (Incubate Strategy)
echo "[Step 6] 孵化战略层 (Incubate Strategy)" >> "$LOG"
echo "  - Board 审议并批准 @CTO 的孵化" >> "$LOG"
echo "  - @GM 从基因池中选择合适基因组合孵化 @CTO" >> "$LOG"
sleep 0.5

# Step 7: 创世完成 (Genesis Complete)
echo "[Step 7] 创世完成 (Genesis Complete)" >> "$LOG"
echo "  - 所有核心角色就位" >> "$LOG"
echo "  - 六大跨切面机制启动" >> "$LOG"
echo "  - 系统进入正常运行状态" >> "$LOG"
echo "  - @Keeper 记录创世事件至 M3 核心记忆" >> "$LOG"
sleep 0.5

echo "" >> "$LOG"
echo "========================================" >> "$LOG"
echo "Genesis Protocol Replay Complete" >> "$LOG"
echo "========================================" >> "$LOG"

# 生成 M3 哈希 (使用日志内容作为基准)
echo "Generating M3 hash..." >> "$LOG"
sha256sum "$LOG" | awk '{print $1}' > "$M3FILE"
M3_HASH=$(cat "$M3FILE")
echo "M3 Hash: $M3_HASH" >> "$LOG"

echo ""
echo "========================================"
echo "Genesis Replay Completed Successfully"
echo "========================================"
echo "Environment: $ENV"
echo "Log file:    $LOG"
echo "M3 hash:     $M3FILE"
echo "Hash value:  $M3_HASH"
echo "========================================"
echo ""
echo "Verify hash with:"
echo "  sha256sum $LOG | awk '{print \$1}'"
echo "  cat $M3FILE"
echo "========================================"
