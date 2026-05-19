#!/bin/bash
# B-OS Daemon Launchd Wrapper
# Directly starts the B-OS daemon without going through deprecated CLI shims.

export PYTHONPATH="${PYTHONPATH:-/Users/xiamingxing/SharedBrain}"
export BOS_API_PORT="${BOS_API_PORT:-7420}"
export BOS_HEALTH_PORT="${BOS_HEALTH_PORT:-8082}"
export BOS_MCP_SSE_PORT="${BOS_MCP_SSE_PORT:-7421}"

cd /Users/xiamingxing/SharedBrain && exec /Users/xiamingxing/SharedBrain/.venv/bin/python3 \
    -m nucleus.Z_Microkernel.infrastructure.bos_daemon.main
