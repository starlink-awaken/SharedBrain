---
title: SharedBrain B-OS User Manual
domain: docs
layer: documentation
status: active
updated: 2026-03-20
Authority: docs/AGENTS.md
---

# SharedBrain B-OS User Manual
*Version 1.2.0 | Last Updated: 2026-03-15*

Welcome to the SharedBrain B-OS, a distributed Cognitive Operating System designed with a biological, fractal architecture.

## 1. Getting Started

### Initialization
Before utilizing the swarm, you must initialize your local node environment:
```bash
bos init
```
For programmatic integrations, run: `bos init --json` (returns a structured payload and skips interactive prompts).

### Daemon Lifecycle
The B-OS Daemon (`bos_daemon`) is the heartbeat of the microkernel. It must be running to process Swarm tasks and handle API calls.
- **Start**: `bos daemon start`
- **Status**: `bos daemon status` (Use `--json` for automation scripts)
- **Stop**: `bos daemon stop`
- **Logs**: `bos daemon logs`

## 2. Omni-UX Hybrid Paradigm

Every primary `bos` command fully supports our Hybrid UX model:
- **Human-First**: By default, commands emit aesthetically pleasing output via the `Rich` terminal library.
- **Machine-First**: Append `--json` to any command to receive a strict, easily parsable JSON payload.
- **Standardized Errors**: If a command fails, B-OS emits a structured Error Schema (including `Source`, `Code`, and `Detail`). For common user errors, B-OS will suggest an intelligent "Did you mean?" diagnostic hint.

## 3. Swarm Intelligence

### Intent Execution
Submit high-level goals for autonomous decomposition:
```bash
bos task submit --intent "Analyze local logs for network latency spikes"
```
Or execute from a file: `bos task submit --file my_goal.yaml --yes`

### Task Observability
- **List Tasks**: `bos task list`
- **Watch Execution**: `bos task watch <task_id> --follow`
- **Inspect Status**: `bos task status <task_id>`

### P2P Federation
Discover and interact with neighboring nodes:
- `bos swarm nodes`
- `bos swarm radar`

## 4. Ecosystem & Memory

### Plugin Management
Manage the capabilities of your local node:
- **List**: `bos plugin list`
- **Search**: `bos plugin search <keyword>`
- **Install**: `bos plugin install ./local_plugin_dir`

### HoloMemory Query
Access the three-tier (Hot/Warm/Cold) memory surface. 
*Note: Hot (private) memory is protected by the Guardian protocol.*
```bash
# Query Shared and Genetic facts
bos memory query "throughput"

# Include Private Working Memory (Audit Logged)
bos memory query "throughput" --include-private
```

## 5. System Health
Diagnose systemic issues using the built-in system doctor:
```bash
bos doctor
```
For a quick offline health check, use `bos health`.
