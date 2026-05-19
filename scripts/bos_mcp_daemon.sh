#!/bin/bash
# B-OS MCP Daemon Wrapper
# Launches the SharedBrain MCP server with correct PYTHONPATH and venv.
# Intended for use with launchd.

export PYTHONPATH="/Users/xiamingxing/SharedBrain"
export BOS_API_PORT="${BOS_API_PORT:-7420}"
export BOS_HEALTH_PORT="${BOS_HEALTH_PORT:-8080}"

exec /Users/xiamingxing/SharedBrain/.venv/bin/python3 \
    /Users/xiamingxing/SharedBrain/organs/D-Gateway/mcp_server/server.py \
    --transport stdio
