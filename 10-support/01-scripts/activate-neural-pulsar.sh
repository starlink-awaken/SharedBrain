#!/bin/bash
#
# neural-pulsar startup script
# Activates the Neural Pulsar daemon for system autonomy
#
# Usage: ./activate-neural-pulsar.sh

set -e

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DAEMON_PATH="$ROOT_DIR/08-infrastructure/02-systems/pao/neural-pulsar-daemon.py"
LOG_DIR="$ROOT_DIR/08-infrastructure/02-systems/pao/logs"
LOG_FILE="$LOG_DIR/neural-pulsar.log"
PID_FILE="$ROOT_DIR/.brain/neural-pulsar.pid"

# Ensure log directory exists
mkdir -p "$LOG_DIR"

# Check if daemon is already running
if [ -f "$PID_FILE" ]; then
    OLD_PID=$(cat "$PID_FILE")
    if kill -0 "$OLD_PID" 2>/dev/null; then
        echo "✓ Neural Pulsar already running (PID: $OLD_PID)"
        exit 0
    else
        echo "⚠️  Stale PID file removed"
        rm -f "$PID_FILE"
    fi
fi

# Start daemon in background
echo "🚀 Starting Neural Pulsar daemon..."
nohup python3 "$DAEMON_PATH" >> "$LOG_FILE" 2>&1 &

NEW_PID=$!
echo "$NEW_PID" > "$PID_FILE"

# Give daemon time to start
sleep 2

# Verify daemon started
if kill -0 "$NEW_PID" 2>/dev/null; then
    echo "✅ Neural Pulsar started successfully (PID: $NEW_PID)"
    echo "📝 Log file: $LOG_FILE"
    tail -n 5 "$LOG_FILE"
    exit 0
else
    echo "❌ Failed to start Neural Pulsar daemon"
    cat "$LOG_FILE" | tail -n 20
    rm -f "$PID_FILE"
    exit 1
fi
