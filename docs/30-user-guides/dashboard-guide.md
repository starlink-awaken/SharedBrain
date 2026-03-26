---
Type: Documentation
Status: ACTIVE
Version: 2.0.0
Owner: "@Prime"
Layer: L0
Domain: User-Guide
Summary: B-OS Dashboard v2.0 - Complete user guide for the unified monitoring center
Tags: [dashboard, tui, monitoring, guide]
---

# B-OS Dashboard v2.0 User Guide

## Overview

B-OS Dashboard v2.0 is the unified monitoring and control center for the SharedBrain B-OS system. It provides real-time visibility into all subsystems through an interactive terminal interface.

![Dashboard Preview](https://docs.sharedbrain.io/images/dashboard-v2-preview.png)

## Features

| Feature | Description |
|---------|-------------|
| **Multi-View** | 6 distinct views: Overview, Extensions, Federation, Economy, Security, Evolution |
| **Real-Time** | Live data refresh with configurable intervals |
| **Interactive** | Keyboard navigation between views |
| **Comprehensive** | All B-OS subsystems in one interface |

## Quick Start

### Launch Dashboard

```bash
# Launch with default overview
bos dashboard

# Launch with specific view
bos dashboard --view extensions
bos dashboard --view federation

# Adjust refresh rate
bos dashboard --interval 1.0
```

### Keyboard Shortcuts

| Key | Action |
|-----|--------|
| `1` | Switch to Overview view |
| `2` | Switch to Extensions view |
| `3` | Switch to Federation view |
| `4` | Switch to Economy view |
| `5` | Switch to Security view |
| `6` | Switch to Evolution view |
| `n` | Next view |
| `p` | Previous view |
| `q` | Quit dashboard |

## View Descriptions

### 1. Overview View

The default view showing system-wide status at a glance.

```
┌─────────────────────────────────────────────────────────────────┐
│  🧠 B-OS Dashboard v2.0  |  Views: [OVERVIEW] extensions ...    │
├──────────┬──────────────────────────────┬───────────────────────┤
│ VITALS   │  EXTENSIONS                  │ LOGS                  │
│ System:  │  • data-processor  active    │ INFO  Task completed  │
│   ONLINE │  • ml-inference    active    │ WARN  High EU usage   │
│ EU: 1.2k │  • git-tools       installed │ ...                   │
│ ...      │                              │                       │
├──────────┼──────────────────────────────┤                       │
│ ECONOMY  │  TASKS                       │                       │
│ Balance: │  • Analyze data    RUNNING   │                       │
│   1250   │  • Train model     PENDING   │                       │
│ ...      │                              │                       │
├──────────┴──────────────────────────────┴───────────────────────┤
│ FEDERATION                                                     │
│ Status: ONLINE (5 nodes)                                       │
└─────────────────────────────────────────────────────────────────┘
```

**Panels:**
- **VITALS** - System status, version, quarantine count
- **ECONOMY** - EU balance, Nectar price, trend sparkline
- **FEDERATION** - P2P network status, node count
- **EXTENSIONS** - Installed extensions list (top 5)
- **TASKS** - Active tasks with status
- **LOGS** - Recent system logs

### 2. Extensions View

Manage and monitor installed extensions.

**Panels:**
- **EXTENSION DETAILS** - Full list with ID, version, source, state, EU cost
- **EXTENSION SOURCES** - Market, Git, Federation, Local paths
- **QUICK HELP** - Common extension commands

```bash
# Install from market
bos ext install data-processor

# Install from Git
bos ext install https://github.com/org/ml-tools

# Update all
bos ext update all
```

### 3. Federation View

Monitor P2P network and peer connections.

**Panels:**
- **PEER NODES** - Node ID, address, latency, reputation
- **FEDERATION STATS** - Status, connected nodes, node ID

**Reputation Colors:**
- 🟢 Green (≥0.8) - Highly trusted
- 🟡 Yellow (0.5-0.8) - Moderate trust
- 🔴 Red (<0.5) - Low trust

### 4. Economy View

Track EU (Energy Unit) economy and Nectar market.

**Panels:**
- **ECONOMY DETAILS** - Balance, spent, price, Nectar value
- **EU HISTORY** - Trend sparkline and statistics

**Formulas:**
```
Nectar Value = EU Balance / Nectar Price
```

### 5. Security View

Monitor system security and quarantine status.

**Panels:**
- **SECURITY STATUS** - Threat level, quarantined count, safe mode
- **SECURITY EVENTS** - Recent security-related logs

**Threat Levels:**
| Level | Color | Description |
|-------|-------|-------------|
| TL0-1 | 🟢 Green | Normal operation |
| TL2-3 | 🟡 Yellow | Elevated attention |
| TL4-5 | 🔴 Red | Critical threat |

### 6. Evolution View

Track system evolution and genesis metrics.

**Panels:**
- **EVOLUTION STATUS** - Current motivation, EU balance, failed tasks
- **EVOLUTION METRICS** - Archetypes count, ADRs, generations

**Motivation States:**
- **SURVIVE** (🔴) - System under stress
- **HEAL** (🟣) - Recovering from issues
- **EXPLORE** (🔵) - Normal operation with discovery
- **GROW** (🟢) - Optimal expansion mode

## CLI Options

```bash
bos dashboard [OPTIONS]

Options:
  -v, --view {overview,extensions,federation,economy,security,evolution}
                        Initial view to display
  -i, --interval FLOAT  Refresh interval in seconds (default: 2.0)
  -h, --help            Show help message
```

## Comparison: Dashboard vs Other Commands

| Use Case | Command | When to Use |
|----------|---------|-------------|
| **Real-time monitoring** | `bos dashboard` | Continuous observation |
| **One-time status** | `bos status` | Quick offline check |
| **BOS-URI tracing** | `bos pulse` | Debug API calls |
| **Cluster monitoring** | `bos monitor --cluster` | Distributed systems |
| **Specific extension** | `bos ext info <id>` | Detailed extension info |

## Troubleshooting

### Dashboard Won't Start

```bash
# Check daemon status
bos daemon status

# Start daemon if needed
bos daemon start

# Check health
bos health --verbose
```

### No Data Displayed

```bash
# Verify daemon connectivity
bos call bos://execution/status

# Check specific subsystems
bos immunity status
bos federation status
```

### High CPU Usage

```bash
# Increase refresh interval
bos dashboard --interval 5.0

# Use non-interactive alternatives
bos status
bos ext list
```

## Tips & Best Practices

### 1. Use Views Effectively

- **Overview** - Start here for general health check
- **Extensions** - After installing/updating extensions
- **Federation** - When debugging P2P issues
- **Economy** - Monitor EU consumption trends
- **Security** - After security incidents
- **Evolution** - Track system maturation

### 2. Keyboard Navigation

```bash
# Start in overview, quickly check extensions
bos dashboard
# Press '2' → view extensions
# Press '1' → back to overview
# Press 'q' → quit
```

### 3. Combine with Other Commands

```bash
# Terminal 1: Dashboard
bos dashboard

# Terminal 2: Execute tasks
bos task submit --intent "analyze data"
bos ext update all
```

## See Also

- [Extension Framework Guide](./extension-framework-guide.md)
- [CLI Reference](../50-reference/cli-reference.md)
- [Troubleshooting Guide](../40-operations/troubleshooting.md)
