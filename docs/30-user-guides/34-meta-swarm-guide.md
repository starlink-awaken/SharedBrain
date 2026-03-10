---
Type: UserGuide
Status: ACTIVE
Layer: L4
Domain: D-Execution
Owner: '@Prime'
Summary: Meta-Swarm Protocol user guide — orchestrating external CLI agents via MCP
Updated: '2026-03-09'
Authority: docs/AGENTS.md
---

# Meta-Swarm Protocol User Guide

> Orchestrate external CLI agents (Claude Code, Copilot) through B-OS using the Meta-Swarm Protocol.

## Overview

The Meta-Swarm Protocol enables B-OS to act as a master orchestrator for external CLI-based agent tools. Instead of running agents internally, B-OS can spawn, inject context into, and manage external CLI tools like Claude Code.

## Architecture

```
User → B-OS Avatar → MCP Hub ← External CLI Agent
                      ↓
               SwarmLifecycleManager
                      ↓
              ClaudeCodeAdapter
```

## Quick Start

### 1. Start MCP Server in SSE Mode

```bash
python -m organs.D_Gateway.mcp_server.server --transport sse --port 7421
```

### 2. Launch Avatar with External CLI

```bash
python bin/bos avatar select
```

### 3. Use @bos Omni-Command

In any external CLI session, prefix commands with `@bos` to invoke B-OS kernel:

```
@bos Check if this code follows SOUL.md principles
```

## Commands

### Avatar Selection

```bash
# List available avatars (roles)
python bin/bos_cli/avatar.py
```

### Swarm Management

```bash
# View active workers
bos swarm radar

# Halt a swarm (Big Red Button)
bos swarm halt <swarm_id>
```

## Configuration

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `BOS_MCP_SSE_PORT` | 7421 | MCP HTTP/SSE server port |
| `BOS_WORKTREE_DIR` | .bos-worktrees | Git worktree directory for sandbox |
| `BOS_TRACE_ID` | - | Trace ID for distributed tracing |

### MCP Tools

The MCP server exposes these tools:

- `call_bos_uri` — Invoke BOS-URI routes
- `get_swarm_status` — Get swarm worker status
- `query_memory` — Query FactGraph memory
- `store_memory` — Store to FactGraph

## Security

- External CLI agents run in isolated Git worktrees
- EU (Energy Unit) consumption is tracked in real-time
- Use `bos swarm halt` to emergency stop any swarm
