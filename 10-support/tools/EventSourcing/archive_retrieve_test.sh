#!/usr/bin/env bash
# Tools/EventSourcing/archive_retrieve_test.sh
# Event Sourcing 归档/检索测试脚本
# 用途: 写入样本事件、进行archive、再retrieve多次，测量检索延迟P95
set -euo pipefail

# 默认参数
EVENTS=1000
RUNID="run$(date +%s)"
OUT_DIR="Systems/EventSourcing"
mkdir -p "$OUT_DIR"
RETRIEVE_ITERATIONS=100

# 参数解析
while [ $# -gt 0 ]; do
  case "$1" in
    --events)
      EVENTS="$2"
      shift 2
      ;;
    --run-id)
      RUNID="$2"
      shift 2
      ;;
    --iterations)
      RETRIEVE_ITERATIONS="$2"
      shift 2
      ;;
    *)
      echo "Unknown option: $1"
      echo "Usage: $0 --events <count> --run-id <id> --iterations <count>"
      exit 2
      ;;
  esac
done

LOG="$OUT_DIR/archive_retrieve_${RUNID}.log"
REPORT="$OUT_DIR/archive_retrieve_report_${RUNID}.json"

echo "========================================" > "$LOG"
echo "Event Sourcing Archive/Retrieve Test" >> "$LOG"
echo "========================================" >> "$LOG"
echo "Run ID: $RUNID" >> "$LOG"
echo "Events to write: $EVENTS" >> "$LOG"
echo "Retrieve iterations: $RETRIEVE_ITERATIONS" >> "$LOG"
echo "Start time: $(date --iso-8601=seconds 2>/dev/null || date +%Y-%m-%dT%H:%M:%S)" >> "$LOG"
echo "========================================" >> "$LOG"
echo "" >> "$LOG"

# Phase 1: 写入事件
echo "[PHASE 1] Writing events..." >> "$LOG"
WRITE_START=$(date +%s%3N 2>/dev/null || date +%s)

# 创建临时事件存储文件
EVENT_FILE="$OUT_DIR/events_${RUNID}.jsonl"
> "$EVENT_FILE"  # 清空文件

for i in $(seq 1 $EVENTS); do
    # 生成样本事件
    cat >> "$EVENT_FILE" <<EOF
{"id":"evt_${RUNID}_${i}","timestamp":"$(date --iso-8601=seconds 2>/dev/null || date +%Y-%m-%dT%H:%M:%S)","actor":"@TestAgent","action":"test_action","target":"test_target","layer":"L4","category":"execution","severity":"info"}
EOF
done

WRITE_END=$(date +%s%3N 2>/dev/null || date +%s)
WRITE_DURATION=$((WRITE_END - WRITE_START))

echo "  - Wrote $EVENTS events to $EVENT_FILE" >> "$LOG"
echo "  - Write duration: ${WRITE_DURATION}ms" >> "$LOG"
FILE_SIZE=$(du -h "$EVENT_FILE" | awk '{print $1}')
echo "  - File size: $FILE_SIZE" >> "$LOG"

# Phase 2: 归档（压缩）
echo "" >> "$LOG"
echo "[PHASE 2] Archiving events..." >> "$LOG"
ARCHIVE_START=$(date +%s%3N 2>/dev/null || date +%s)

ARCHIVE_FILE="$OUT_DIR/events_${RUNID}_archived.tar.gz"
tar -czf "$ARCHIVE_FILE" "$EVENT_FILE" 2>>"$LOG"

ARCHIVE_END=$(date +%s%3N 2>/dev/null || date +%s)
ARCHIVE_DURATION=$((ARCHIVE_END - ARCHIVE_START))

ARCHIVE_SIZE=$(du -h "$ARCHIVE_FILE" | awk '{print $1}')
COMPRESSION_RATIO=$(awk "BEGIN {printf \"%.2f\", (1 - $(stat -f%z "$ARCHIVE_FILE" 2>/dev/null || stat -c%s "$ARCHIVE_FILE") / $(stat -f%z "$EVENT_FILE" 2>/dev/null || stat -c%s "$EVENT_FILE")) * 100}")

echo "  - Archive file: $ARCHIVE_FILE" >> "$LOG"
echo "  - Archive size: $ARCHIVE_SIZE" >> "$LOG"
echo "  - Compression ratio: ${COMPRESSION_RATIO}%" >> "$LOG"
echo "  - Archive duration: ${ARCHIVE_DURATION}ms" >> "$LOG"

# Phase 3: 检索测试（多次）
echo "" >> "$LOG"
echo "[PHASE 3] Retrieve test ($RETRIEVE_ITERATIONS iterations)..." >> "$LOG"

RETRIEVE_TIMES=()
for i in $(seq 1 $RETRIEVE_ITERATIONS); do
    # 解压并读取随机事件
    RETRIEVE_START=$(date +%s%3N 2>/dev/null || date +%s)
    
    # 模拟检索（实际场景应该是查询特定事件）
    RANDOM_LINE=$((RANDOM % EVENTS + 1))
    tar -xzf "$ARCHIVE_FILE" -O 2>>"$LOG" | sed -n "${RANDOM_LINE}p" > /dev/null 2>&1
    
    RETRIEVE_END=$(date +%s%3N 2>/dev/null || date +%s)
    RETRIEVE_TIME=$((RETRIEVE_END - RETRIEVE_START))
    RETRIEVE_TIMES+=($RETRIEVE_TIME)
done

# 计算统计数据
RETRIEVE_TIMES_SORTED=($(printf '%s\n' "${RETRIEVE_TIMES[@]}" | sort -n))
RETRIEVE_MIN=${RETRIEVE_TIMES_SORTED[0]}
RETRIEVE_MAX=${RETRIEVE_TIMES_SORTED[$((RETRIEVE_ITERATIONS - 1))]}

# 计算平均值
RETRIEVE_SUM=0
for time in "${RETRIEVE_TIMES[@]}"; do
    RETRIEVE_SUM=$((RETRIEVE_SUM + time))
done
RETRIEVE_AVG=$((RETRIEVE_SUM / RETRIEVE_ITERATIONS))

# 计算P50, P95, P99
P50_INDEX=$(((RETRIEVE_ITERATIONS * 50) / 100))
P95_INDEX=$(((RETRIEVE_ITERATIONS * 95) / 100))
P99_INDEX=$(((RETRIEVE_ITERATIONS * 99) / 100))

RETRIEVE_P50=${RETRIEVE_TIMES_SORTED[$P50_INDEX]}
RETRIEVE_P95=${RETRIEVE_TIMES_SORTED[$P95_INDEX]}
RETRIEVE_P99=${RETRIEVE_TIMES_SORTED[$P99_INDEX]}

echo "  - Retrieve iterations: $RETRIEVE_ITERATIONS" >> "$LOG"
echo "  - Min latency: ${RETRIEVE_MIN}ms" >> "$LOG"
echo "  - Max latency: ${RETRIEVE_MAX}ms" >> "$LOG"
echo "  - Avg latency: ${RETRIEVE_AVG}ms" >> "$LOG"
echo "  - P50 latency: ${RETRIEVE_P50}ms" >> "$LOG"
echo "  - P95 latency: ${RETRIEVE_P95}ms" >> "$LOG"
echo "  - P99 latency: ${RETRIEVE_P99}ms" >> "$LOG"

# 评估是否满足 SLA (P95 < 100ms)
SLA_THRESHOLD=100
SLA_STATUS="UNKNOWN"

if [ "$RETRIEVE_P95" -le "$SLA_THRESHOLD" ]; then
    echo "  - ✅ SLA met: P95 ${RETRIEVE_P95}ms ≤ ${SLA_THRESHOLD}ms" >> "$LOG"
    SLA_STATUS="MET"
else
    echo "  - ⚠️  SLA not met: P95 ${RETRIEVE_P95}ms > ${SLA_THRESHOLD}ms" >> "$LOG"
    echo "  - Note: Consider submitting alternative SLA proposal" >> "$LOG"
    SLA_STATUS="NOT_MET"
fi

# 清理临时文件
echo "" >> "$LOG"
echo "[CLEANUP] Removing temporary files..." >> "$LOG"
rm -f "$EVENT_FILE"
echo "  - Removed: $EVENT_FILE" >> "$LOG"
echo "  - Kept: $ARCHIVE_FILE (for verification)" >> "$LOG"

# 生成报告
echo "" >> "$LOG"
echo "========================================" >> "$LOG"
echo "Test Summary" >> "$LOG"
echo "========================================" >> "$LOG"
echo "Events written: $EVENTS" >> "$LOG"
echo "Archive size: $ARCHIVE_SIZE (${COMPRESSION_RATIO}% compression)" >> "$LOG"
echo "Retrieve P95: ${RETRIEVE_P95}ms" >> "$LOG"
echo "SLA Status: $SLA_STATUS" >> "$LOG"
echo "========================================" >> "$LOG"

# 生成 JSON 报告
cat > "$REPORT" <<EOF
{
  "run_id": "$RUNID",
  "test_date": "$(date --iso-8601=seconds 2>/dev/null || date +%Y-%m-%dT%H:%M:%S)",
  "events": {
    "count": $EVENTS,
    "write_duration_ms": $WRITE_DURATION,
    "file_size": "$FILE_SIZE"
  },
  "archive": {
    "file": "$ARCHIVE_FILE",
    "size": "$ARCHIVE_SIZE",
    "compression_ratio_percent": $COMPRESSION_RATIO,
    "archive_duration_ms": $ARCHIVE_DURATION
  },
  "retrieve": {
    "iterations": $RETRIEVE_ITERATIONS,
    "latency_ms": {
      "min": $RETRIEVE_MIN,
      "max": $RETRIEVE_MAX,
      "avg": $RETRIEVE_AVG,
      "p50": $RETRIEVE_P50,
      "p95": $RETRIEVE_P95,
      "p99": $RETRIEVE_P99
    },
    "sla": {
      "threshold_ms": $SLA_THRESHOLD,
      "status": "$SLA_STATUS"
    }
  }
}
EOF

echo ""
echo "========================================"
echo "Event Sourcing Archive/Retrieve Test Complete"
echo "========================================"
echo "Run ID: $RUNID"
echo "----------------------------------------"
echo "Events: $EVENTS"
echo "Archive size: $ARCHIVE_SIZE (${COMPRESSION_RATIO}% compression)"
echo "----------------------------------------"
echo "Retrieve latency:"
echo "  Min: ${RETRIEVE_MIN}ms"
echo "  Avg: ${RETRIEVE_AVG}ms"
echo "  P95: ${RETRIEVE_P95}ms"
echo "  Max: ${RETRIEVE_MAX}ms"
echo "----------------------------------------"
echo "SLA Status: $SLA_STATUS (P95 threshold: ${SLA_THRESHOLD}ms)"
echo "----------------------------------------"
echo "Log: $LOG"
echo "Report: $REPORT"
echo "Archive: $ARCHIVE_FILE"
echo "========================================"

# 返回适当的退出码
if [ "$SLA_STATUS" = "MET" ]; then
    exit 0
else
    exit 1
fi
