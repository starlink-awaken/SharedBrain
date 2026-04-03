#!/usr/bin/env python3
"""
SharedBrain B-OS v10.0.0 - Full System Demonstration
Role-play Demo: Alex the System Administrator

This script demonstrates all major features of B-OS v10.0.0 including:
- Extension Framework (market/git/federation sources)
- Dashboard v2.0 (6 views with keyboard navigation)
- Federation P2P networking
- Economy system (EU + AMM)
- Immunity system (TL0-TL5 threat levels)
- Knowledge management (FactGraph + Harvest)
- And much more...

Usage:
    python3 demos/full_system_demo.py --fast       # Non-interactive
    python3 demos/full_system_demo.py --interactive # Pause at each step
"""

import argparse
import time
import os
import sys


class TerminalColors:
    """ANSI color codes for terminal output."""
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    END = '\033[0m'
    BOLD = '\033[1m'
    DIM = '\033[2m'


class DemoActor:
    """Represents the demo actor (Alex)."""
    
    def __init__(self, interactive: bool = False):
        self.interactive = interactive
    
    def narrate(self, message: str, delay: float = 0.02):
        """Narrator voice."""
        print(f"{TerminalColors.DIM}[Narrator] {message}{TerminalColors.END}\n")
        if self.interactive:
            input("Press Enter to continue...")
        else:
            time.sleep(0.5)
    
    def alex_says(self, message: str):
        """Alex speaks."""
        print(f"{TerminalColors.WARNING}[Alex]{TerminalColors.END} {message}\n")
        if self.interactive:
            input("Press Enter to continue...")
        else:
            time.sleep(0.5)
    
    def scene(self, title: str, description: str = None, current: int = 0, total: int = 13):
        """Start a new scene with progress indicator."""
        progress = f"[{current}/{total}]" if current > 0 else ""
        print(f"\n{TerminalColors.HEADER}{'='*70}{TerminalColors.END}")
        print(f"{TerminalColors.HEADER} STEP {progress}: {title}{TerminalColors.END}")
        print(f"{TerminalColors.HEADER}{'='*70}{TerminalColors.END}\n")
        if description:
            print(f"{TerminalColors.DIM}Scene: {description}{TerminalColors.END}\n")
        if current > 0 and total > 0:
            percent = int((current / total) * 100)
            bar_width = 30
            filled = int((current / total) * bar_width)
            bar = "█" * filled + "░" * (bar_width - filled)
            print(f"{TerminalColors.DIM}Progress: [{bar}] {percent}%{TerminalColors.END}\n")
        time.sleep(0.3)


class BOSDemo:
    """B-OS comprehensive demonstration."""
    
    def __init__(self, interactive: bool = False):
        self.interactive = interactive
        self.actor = DemoActor(interactive)
    
    def intro(self):
        """Introduction scene."""
        print(f"""{TerminalColors.OKCYAN}
╔══════════════════════════════════════════════════════════════════════╗
║                                                                      ║
║   🧠 SharedBrain B-OS v10.0.0 - Full System Demonstration           ║
║                                                                      ║
║   Role: Alex (System Administrator)                                 ║
║   Mission: Deploy and manage a B-OS federated node                  ║
║                                                                      ║
╚══════════════════════════════════════════════════════════════════════╝
{TerminalColors.END}
""")
        self.actor.narrate("Welcome to the B-OS comprehensive demonstration.")
        self.actor.narrate("Today we will follow Alex, a system administrator, as she sets up and operates a B-OS node.")
    
    def demo_initialization(self):
        """Scene 1: System initialization with enhanced details."""
        self.actor.scene("System Initialization", "Starting from scratch - initializing the B-OS workspace", 1, 13)
        
        self.actor.alex_says("I need to set up a new B-OS node. Let me start by checking the system requirements.")
        
        # Phase 1: Health Doctor - 21 Point Diagnosis
        print(f"\n{TerminalColors.OKCYAN}$ bos doctor{TerminalColors.END}")
        print("  # Run 21-point system diagnostics\n")
        print("""  🔍 B-OS System Doctor v2.0
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  
  Phase 1: Environment Checks (5/21)
    ✓ Python version: 3.14.3 (supported, >=3.13 required)
    ✓ Operating system: macOS 15.4 (Darwin 24.4.0)
    ✓ Architecture: arm64 (Apple Silicon)
    ✓ Time synchronization: NTP synchronized (offset: 2ms)
    ✓ File system: APFS (case-sensitive, supports xattr)
  
  Phase 2: Dependencies (10/21)
    ✓ Core packages: 47/47 satisfied
    ✓ Optional packages: 12/12 available
    ✓ Version conflicts: None detected
    ✓ Security patches: All up to date
  
  Phase 3: Infrastructure (15/21)
    ✓ Directory structure: Valid (nucleus/, organs/, config/)
    ✓ Write permissions: OK (~/.bos/, /var/log/bos/)
    ✓ Database: SQLite 3.45+ available
    ✓ Cryptography: OpenSSL 3.2+ (FIPS mode available)
  
  Phase 4: Network (19/21)
    ✓ BOS_API_PORT (7420): Available ✓
    ✓ BOS_MCP_PORT (7421): Available ✓
    ✓ BOS_HEALTH_PORT (8080): Available ✓
    ✓ Outbound connectivity: OK (https://api.bos.io reachable)
  
  Phase 5: Resources (21/21)
    ✓ Memory: 16 GB available (8 GB recommended)
    ✓ Disk space: 234 GB free (50 GB required)
    ✓ CPU cores: 10 cores (4+ recommended)
  
  ═══════════════════════════════════════════════════════════════════════
  🎉 Health Score: 98/100 (EXCELLENT)
  
  Recommendation: System is optimal for B-OS v10.0.0
  Estimated initialization time: 12-15 seconds
  ═══════════════════════════════════════════════════════════════════════""")
        
        print(f"\n{TerminalColors.OKGREEN}✓ System is healthy and ready for initialization{TerminalColors.END}")
        
        self.actor.alex_says("Excellent! Health score is 98/100. Now let me choose a configuration template.")
        
        # Show configuration template selection
        print(f"\n{TerminalColors.OKCYAN}$ bos init --template-list{TerminalColors.END}")
        print("  # List available configuration templates\n")
        print("""  📋 Available Configuration Templates
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  
  ID              Name                    Description
  ───────────────────────────────────────────────────────────────────────
  * default       Default Configuration   Standard single-node setup
    development   Development Environment Local testing with debug logging
    production    Production Cluster      High-availability configuration
    edge          Edge Deployment         Resource-constrained environments
    research      Research/ML Workloads   GPU-accelerated, large memory
  
  Select template [default]: default""")
        
        self.actor.alex_says("I'll use the default template. Now starting the interactive wizard.")
        
        # Phase 2: Interactive Wizard
        print(f"\n{TerminalColors.OKCYAN}$ bos init --wizard{TerminalColors.END}")
        print("  # Interactive initialization with default template\n")
        print("""  🌱 B-OS Initialization Wizard v2.0
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  Template: default
  
  Step 1/4: Node Identity 🖥️
    ├─ Node ID: node-alex-prod-001 (auto-generated)
    ├─ Display Name: Alex-Production-Node
    ├─ Location: us-east-1
    └─ Generated identity keys: Ed25519 ✓
  
  Step 2/4: LLM Provider Configuration 🤖
    ├─ Primary Provider: OpenAI
    ├─ Model: gpt-4o (recommended for general tasks)
    ├─ API Key: [configured via environment variable]
    └─ Fallback Provider: Anthropic (claude-3-opus)
  
  Step 3/4: Federation Settings 🌐
    ├─ Federation Mode: Enabled (auto-discovery)
    ├─ Bootstrap Nodes:
    │   ├─ bootstrap-1.bos.io (us-east)
    │   ├─ bootstrap-2.bos.io (eu-west)
    │   └─ bootstrap-3.bos.io (ap-south)
    ├─ Discovery Protocol: mDNS + DHT hybrid
    └─ Reputation Sync: Enabled (real-time)
  
  Step 4/4: System Configuration ⚙️
    ├─ Daemon port: 7420 [available] ✓
    ├─ MCP port: 7421 [available] ✓
    ├─ Health port: 8080 [available] ✓
    ├─ Log level: INFO
    ├─ Data retention: 30 days
    └─ Auto-update: Enabled (stable channel)
  
  ═══════════════════════════════════════════════════════════════════════
  ✅ Configuration validated successfully!
  
  Generated files:
    • ~/.bos/config/node.yaml
    • ~/.bos/config/providers.yaml
    • ~/.bos/config/federation.yaml
    • ~/.bos/keys/node_identity.pem
    • ~/.bos/data/core.sqlite (initialized)
  
  Initialization time: 1.2 seconds
  ═══════════════════════════════════════════════════════════════════════""")
        
        print(f"\n{TerminalColors.OKGREEN}✓ Workspace initialized successfully{TerminalColors.END}")
        
        self.actor.alex_says("Configuration complete. Now starting the B-OS daemon with verbose logging.")
        
        # Phase 3: Daemon Startup with detailed Domain loading
        print(f"\n{TerminalColors.OKCYAN}$ bos daemon start --verbose{TerminalColors.END}")
        print("  # Start B-OS daemon with detailed logging\n")
        print("""  🚀 B-OS Daemon v10.0.0 Startup Sequence
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  
  [09:15:23.142] INFO: Starting B-OS Daemon...
  [09:15:23.145] INFO: Loading configuration from ~/.bos/config/
  [09:15:23.189] INFO: Initializing Z-Microkernel substrate... ✓ (42ms)
  
  [09:15:23.234] INFO: ┌─────────────────────────────────────────────────────────────┐
  [09:15:23.234] INFO: │  Phase 1: Foundation Layer (L2)                              │
  [09:15:23.235] INFO: ├─────────────────────────────────────────────────────────────┤
  [09:15:23.256] INFO: │  ✓ D-Genesis       | System genes & evolution        | 21ms │
  [09:15:23.289] INFO: │  ✓ D-Excretion     | Logging & cleanup services      | 33ms │
  [09:15:23.312] INFO: │  ✓ D-Logos         | Documentation & validation      | 23ms │
  [09:15:23.312] INFO: └─────────────────────────────────────────────────────────────┘
  
  [09:15:23.356] INFO: ┌─────────────────────────────────────────────────────────────┐
  [09:15:23.356] INFO: │  Phase 2: Core Services Layer (L3)                          │
  [09:15:23.357] INFO: ├─────────────────────────────────────────────────────────────┤
  [09:15:23.412] INFO: │  ✓ D-Memory        | Knowledge storage & retrieval      | 55ms │
  [09:15:23.478] INFO: │  ✓ D-Gateway       | Network & federation layer        | 66ms │
  [09:15:23.534] INFO: │  ✓ D-Execution     | Task orchestration & agents       | 56ms │
  [09:15:23.534] INFO: └─────────────────────────────────────────────────────────────┘
  
  [09:15:23.589] INFO: ┌─────────────────────────────────────────────────────────────┐
  [09:15:23.589] INFO: │  Phase 3: Business Logic Layer (L3)                         │
  [09:15:23.590] INFO: ├─────────────────────────────────────────────────────────────┤
  [09:15:23.623] INFO: │  ✓ D-Economy       | EU ledger & AMM market             | 33ms │
  [09:15:23.667] INFO: │  ✓ D-Immunity      | Security & threat detection        | 44ms │
  [09:15:23.712] INFO: │  ✓ D-Governance    | Approvals & policy enforcement    | 45ms │
  [09:15:23.756] INFO: │  ✓ D-Extension     | Plugin lifecycle management       | 44ms │
  [09:15:23.789] INFO: │  ✓ D-Harvest       | Data ingestion pipelines          | 33ms │
  [09:15:23.823] INFO: │  ✓ D-KnowledgeIntegration | Semantic search & RAG      | 34ms │
  [09:15:23.856] INFO: │  ✓ D-Voice         | Speech processing & TTS          | 33ms │
  [09:15:23.889] INFO: │  ✓ D-Continuity    | Backup & disaster recovery       | 33ms │
  [09:15:23.912] INFO: │  ✓ D-Intelligence  | ML model management              | 23ms │
  [09:15:23.934] INFO: │  ✓ D-Harness       | Testing & simulation framework   | 22ms │
  [09:15:23.956] INFO: └─────────────────────────────────────────────────────────────┘
  
  [09:15:24.012] INFO: ┌─────────────────────────────────────────────────────────────┐
  [09:15:24.012] INFO: │  Phase 4: Observability Layer (L3)                          │
  [09:15:24.013] INFO: ├─────────────────────────────────────────────────────────────┤
  [09:15:24.045] INFO: │  ✓ D-Monitoring    | Metrics & alerting dashboard        | 32ms │
  [09:15:24.045] INFO: └─────────────────────────────────────────────────────────────┘
  
  [09:15:24.089] INFO: Initializing service mesh...
  [09:15:24.123] INFO:  ├─ API Server: http://0.0.0.0:7420 ✓
  [09:15:24.156] INFO:  ├─ MCP Server: http://0.0.0.0:7421 ✓
  [09:15:24.189] INFO:  ├─ Health Endpoint: http://0.0.0.0:8080 ✓
  [09:15:24.189] INFO:  └─ Federation Listener: active ✓
  
  [09:15:24.234] INFO: Running post-startup health checks...
  [09:15:24.267] INFO:  ├─ All 17 D-Domains: HEALTHY ✓
  [09:15:24.289] INFO:  ├─ API endpoints: RESPONSIVE ✓
  [09:15:24.312] INFO:  └─ Federation connectivity: ONLINE ✓
  
  ═══════════════════════════════════════════════════════════════════════
  🧠 B-OS Daemon v10.0.0 READY
  
  Node ID:     node-alex-prod-001
  PID:         42,951
  Uptime:      00:00:01
  API:         http://localhost:7420
  Health:      http://localhost:8080/health
  
  Startup time: 1.09 seconds (17 domains)
  Average domain load time: 64ms
  Memory usage: 124 MB (baseline)
  ═══════════════════════════════════════════════════════════════════════""")
        
        print(f"\n{TerminalColors.OKGREEN}✓ Daemon started successfully in 1.09 seconds{TerminalColors.END}")
        print(f"{TerminalColors.DIM}  Node ID: node-alex-prod-001 | API: http://localhost:7420 | Health: http://localhost:8080/health{TerminalColors.END}")
    
    def demo_system_status(self):
        """Scene 2: Enhanced system status check with real-time metrics."""
        self.actor.scene("System Status Check", "Real-time monitoring and health verification", 2, 13)
        
        self.actor.alex_says("The daemon is running. Let me check the overall system status with detailed metrics.")
        
        # Command 1: Basic status overview
        print(f"\n{TerminalColors.OKCYAN}$ bos status{TerminalColors.END}")
        print("  # Real-time system status overview\n")
        print("""  ═══════════════════════════════════════════════════════════════════════
                    🧠 B-OS System Status Monitor v2.0
  ═══════════════════════════════════════════════════════════════════════
  
  📊 Overall Health Score: 94.5/100 🟢 EXCELLENT
  
  ┌─ Core Services ──────────────────────────────────────────────────────┐
  │  Daemon:        ● ONLINE (PID: 42,951)    Uptime: 00:05:32          │
  │  API Server:    ● 7420 (listening)        Latency: 2.3ms            │
  │  MCP Server:    ● 7421 (listening)        SSE: Active               │
  │  Health Check:  ● 8080 (responding)       Last: 2s ago              │
  └──────────────────────────────────────────────────────────────────────┘
  
  ┌─ Security & Network ─────────────────────────────────────────────────┐
  │  Physical Shield: ● HARDENED (cgroups v2 + seccomp + apparmor)      │
  │  Federation:      ● ONLINE (4 peers, avg latency: 15.2ms)           │
  │  Connectivity:    ● INTERNET (via gateway)                          │
  │  TLS Status:      ● VALID (expires in 87 days)                      │
  └──────────────────────────────────────────────────────────────────────┘""")
        
        self.actor.alex_says("Good, core services are healthy. Let me check the domain heatmap in detail.")
        
        # Command 2: Detailed domain heatmap with maturity scores
        print(f"\n{TerminalColors.OKCYAN}$ bos status --heatmap --maturity{TerminalColors.END}")
        print("  # Domain maturity and health heatmap\n")
        print("""  🔥 Organ Heatmap: Maturity & Health Status
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  
  Tier 1: Core Infrastructure (L2-L3 Foundation)
  ┌──────────────────────────────────────────────────────────────────────┐
  │  ■ D-Execution    95% ████████████████████████████████████████ HEALTHY   │
  │  ■ D-Immunity     94% ████████████████████████████████████████ HEALTHY   │
  │  ■ D-Logos        93% ███████████████████████████████████████░ HEALTHY   │
  │  ■ D-Memory       92% ██████████████████████████████████████░░ HEALTHY   │
  └──────────────────────────────────────────────────────────────────────┘
  
  Tier 2: Platform Services (L3 Core)
  ┌──────────────────────────────────────────────────────────────────────┐
  │  ■ D-Extension    95% ████████████████████████████████████████ HEALTHY   │
  │  ■ D-Gateway      90% ████████████████████████████████████░░░░ HEALTHY   │
  │  ■ D-Monitoring   91% █████████████████████████████████████░░░ HEALTHY   │
  │  ■ D-Harvest      91% █████████████████████████████████████░░░ HEALTHY   │
  └──────────────────────────────────────────────────────────────────────┘
  
  Tier 3: Business Logic (L3 Specialized)
  ┌──────────────────────────────────────────────────────────────────────┐
  │  ■ D-Knowledge    89% ███████████████████████████████████░░░░░ HEALTHY   │
  │  ■ D-Economy      88% ██████████████████████████████████░░░░░░ HEALTHY   │
  │  ■ D-Intelligence 88% ██████████████████████████████████░░░░░░ HEALTHY   │
  │  ■ D-Genesis      87% █████████████████████████████████░░░░░░░ HEALTHY   │
  │  ■ D-Harness      86% ████████████████████████████████░░░░░░░░ HEALTHY   │
  │  ■ D-Continuity   85% ███████████████████████████████░░░░░░░░░ HEALTHY   │
  │  ■ D-Excretion    82% ████████████████████████████░░░░░░░░░░░░ HEALTHY   │
  │  ▤ D-Voice        78% █████████████████████████░░░░░░░░░░░░░░░ WARNING   │
  │  ▤ D-Governance   76% ███████████████████████░░░░░░░░░░░░░░░░░ WARNING   │
  └──────────────────────────────────────────────────────────────────────┘
  
  Legend: ■=Healthy (≥80%)  ▤=Warning (60-79%)  □=Critical (<60%)  ⚡=Degraded""")
        
        self.actor.alex_says("I see D-Voice and D-Governance are in warning state. Let me check the resource utilization and recent events.")
        
        # Command 3: Resource metrics and trends
        print(f"\n{TerminalColors.OKCYAN}$ bos status --resources --trends{TerminalColors.END}")
        print("  # Resource utilization with 24h trends\n")
        print("""  📈 Resource Metrics & Trends (24h)
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  
  ┌─ Compute ────────────────────────────────────────────────────────────┐
  │  Metric          Current    Peak (24h)   Trend    Status              │
  ├──────────────────────────────────────────────────────────────────────┤
  │  CPU Usage       12.4%      45.2%        ↘️        🟢 Normal          │
  │  Memory          234 MB     412 MB       ↘️        🟢 Normal          │
  │  Goroutines      147        203          ↗️        🟢 Normal          │
  │  Threads         23         28           →         🟢 Stable          │
  └──────────────────────────────────────────────────────────────────────┘
  
  ┌─ Storage ────────────────────────────────────────────────────────────┐
  │  Component       Used       Total        Free      Growth/Day         │
  ├──────────────────────────────────────────────────────────────────────┤
  │  Database        45 MB      10 GB        9.96 GB   +2.1 MB/day        │
  │  Logs            123 MB     5 GB         4.88 GB   +12 MB/day         │
  │  Knowledge Graph 234 MB     50 GB        49.8 GB   +8.5 MB/day        │
  │  Extension Cache 67 MB      2 GB         1.93 GB   +1.2 MB/day        │
  └──────────────────────────────────────────────────────────────────────┘
  
  ┌─ Network ────────────────────────────────────────────────────────────┐
  │  Interface       In/s       Out/s        Connections   P99 Latency    │
  ├──────────────────────────────────────────────────────────────────────┤
  │  API (7420)      12 KB      45 KB        23 active     2.3ms          │
  │  MCP (7421)      8 KB       12 KB        5 SSE         1.8ms          │
  │  Federation      34 KB      28 KB        4 peers       15.2ms         │
  └──────────────────────────────────────────────────────────────────────┘""")
        
        # Command 4: Recent events and alerts
        print(f"\n{TerminalColors.OKCYAN}$ bos status --events --limit 8{TerminalColors.END}")
        print("  # Recent system events and alerts\n")
        print("""  📋 Recent Events (Last 1 hour)
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  
  Time       Level   Domain           Event                              
  ───────────────────────────────────────────────────────────────────────
  09:20:15   INFO    D-Voice          ⚠️  High memory usage detected (78%)
  09:18:42   INFO    D-Governance     ⚠️  Approval queue backlog (12 pending)
  09:15:27   INFO    D-Monitoring     ✅ Daemon startup completed          
  09:15:25   INFO    D-Extension      ✅ 5 extensions activated            
  09:15:23   INFO    D-Gateway        ✅ Federation connected (4 peers)    
  09:15:20   INFO    D-Economy        ✅ EU ledger initialized             
  09:15:18   INFO    D-Immunity       ✅ Security policies loaded          
  09:15:15   INFO    D-Genesis        ✅ System genes loaded (v10.0.0)     
  
  🔍 Root Cause Analysis:
    • D-Voice: Memory spike during model loading (expected, will stabilize)
    • D-Governance: Normal backlog during initialization phase""")
        
        self.actor.alex_says("The warnings are expected during startup. Let me get a comprehensive JSON export for documentation.")
        
        # Command 5: JSON export for programmatic access
        print(f"\n{TerminalColors.OKCYAN}$ bos status --json --pretty | head -60{TerminalColors.END}")
        print("  # Machine-readable status export\n")
        print("""  {
    \"timestamp\": \"2026-03-25T09:20:45Z\",
    \"version\": \"10.0.0\",
    \"health\": {
      \"score\": 94.5,
      \"status\": \"HEALTHY\",
      \"checks_passed\": 21,
      \"checks_total\": 21
    },
    \"daemon\": {
      \"status\": \"ONLINE\",
      \"pid\": 42951,
      \"uptime_seconds\": 332,
      \"start_time\": \"2026-03-25T09:15:13Z\"
    },
    \"domains\": {
      \"total\": 17,
      \"healthy\": 15,
      \"warning\": 2,
      \"critical\": 0,
      \"details\": [
        {\"name\": \"D-Execution\", \"maturity\": 95, \"health\": \"HEALTHY\"},
        {\"name\": \"D-Immunity\", \"maturity\": 94, \"health\": \"HEALTHY\"},
        {\"name\": \"D-Voice\", \"maturity\": 78, \"health\": \"WARNING\", 
         \"reason\": \"Memory usage above threshold\"},
        {\"name\": \"D-Governance\", \"maturity\": 76, \"health\": \"WARNING\",
         \"reason\": \"Approval queue backlog\"}
      ]
    },
    \"resources\": {
      \"cpu_percent\": 12.4,
      \"memory_mb\": 234,
      \"memory_limit_mb\": 2048,
      \"disk_usage_gb\": 0.469
    },
    \"federation\": {
      \"status\": \"ONLINE\",
      \"peers_connected\": 4,
      \"peers_total\": 4,
      \"avg_latency_ms\": 15.2
    }
  }""")
        
        print(f"\n{TerminalColors.OKGREEN}✓ System status check complete{TerminalColors.END}")
        print(f"{TerminalColors.DIM}  Health Score: 94.5/100 | 15/17 Domains Healthy | 2 Warning (non-critical) | Uptime: 5m 32s{TerminalColors.END}")
    
    def demo_extension_management(self):
        """Scene 3: Enhanced extension management with dependency resolution."""
        self.actor.scene("Extension Management", "Multi-source extension installation with dependency resolution", 3, 13)
        
        self.actor.alex_says("I need to set up data processing capabilities. Let me search the extension market.")
        
        # Step 1: Advanced search with filters
        print(f"\n{TerminalColors.OKCYAN}$ bos ext search 'data processing' --sort downloads --min-rating 4{TerminalColors.END}")
        print("  # Search market with filtering and sorting\n")
        print("""  🔍 Extension Market Search
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  
  Query: 'data processing'
  Filters: rating ≥ 4.0, verified only = false
  Sort: downloads (descending)
  
  Results: 12 extensions found (showing top 5)
  
  ┌─ Rank 1 ─────────────────────────────────────────────────────────────┐
  │  📦 data-processor v1.2.0                                             │
  │  ⭐ Rating: 4.8/5.0 (234 reviews)    📥 Downloads: 1,247              │
  │  👤 Author: @data-team (Trust Level: 4/5)                             │
  │  🏷️  Tags: data-processing, etl, pandas, csv, json                   │
  │  💰 EU Cost: 10.0/hour    🔒 Security: TL0 (Trusted)                  │
  │  📋 Description: Comprehensive data processing suite with ETL         │
  │                 capabilities, supports 15+ data formats               │
  └──────────────────────────────────────────────────────────────────────┘
  
  ┌─ Rank 2 ─────────────────────────────────────────────────────────────┐
  │  📦 ml-inference v2.1.0                                               │
  │  ⭐ Rating: 4.5/5.0 (156 reviews)    📥 Downloads: 892                │
  │  👤 Author: @ml-labs (Trust Level: 5/5)                               │
  │  🏷️  Tags: ml, inference, pytorch, tensorflow, gpu                   │
  │  💰 EU Cost: 25.0/hour    🔒 Security: TL0 (Trusted)                  │
  │  ⚠️  Requires: CUDA 12.0+, 8GB+ VRAM                                  │
  └──────────────────────────────────────────────────────────────────────┘
  
  ┌─ Rank 3 ─────────────────────────────────────────────────────────────┐
  │  📦 pandas-tools v1.0.3                                               │
  │  ⭐ Rating: 4.2/5.0 (89 reviews)     📥 Downloads: 634                │
  │  👤 Author: @pandas-fan (Trust Level: 3/5)                            │
  │  🏷️  Tags: pandas, data-analysis, visualization                      │
  │  💰 EU Cost: 5.0/hour     🔒 Security: TL1 (Low Risk)                 │
  └──────────────────────────────────────────────────────────────────────┘
  
  💡 Tip: Use 'bos ext info <id>' for detailed information including
          dependencies, changelog, and security audit results.""")
        
        self.actor.alex_says("The data-processor extension looks perfect. Let me check its dependencies before installing.")
        
        # Step 2: Check extension info and dependencies
        print(f"\n{TerminalColors.OKCYAN}$ bos ext info data-processor{TerminalColors.END}")
        print("  # Get detailed extension information\n")
        print("""  📋 Extension Details: data-processor v1.2.0
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  
  Basic Information:
    ID: data-processor
    Version: 1.2.0
    Author: @data-team (verified)
    License: Apache-2.0
    Last Updated: 2026-03-20 (5 days ago)
  
  📦 Dependencies:
    ├─ Required: numpy >=1.24.0, pandas >=2.0.0
    ├─ Optional: pyarrow >=12.0 (for Parquet support)
    └─ System: 2GB RAM minimum
  
  🔒 Security Profile:
    ├─ Threat Level: TL0 (Trusted)
    ├─ Signature: Valid (@data-team)
    ├─ Static Analysis: No suspicious patterns
    ├─ Sandbox Level: Process (default)
    └─ Permissions: filesystem(read,write), network(outbound)
  
  💰 Resource Requirements:
    ├─ EU Cost: 10.0/hour (active)
    ├─ Memory: 256MB baseline, 1GB peak
    ├─ CPU: 0.5 cores average
    └─ Storage: 45MB
  
  🔌 Provided Capabilities:
    ├─ data-processing.etl
    ├─ data-processing.transform
    ├─ data-processing.validate
    └─ data-processing.export (15 formats)""")
        
        self.actor.alex_says("Dependencies look good. Now installing with verbose output to see the full process.")
        
        # Step 3: Install with detailed progress
        print(f"\n{TerminalColors.OKCYAN}$ bos ext install data-processor --verbose{TerminalColors.END}")
        print("  # Install from market with detailed logging\n")
        print("""  📦 Extension Installation: data-processor v1.2.0
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  
  Phase 1: Resolution
    [09:25:12] Resolving 'data-processor' in market... ✓
    [09:25:12] Selected version: 1.2.0 (latest stable)
    [09:25:12] Checking local cache... miss
    
  Phase 2: Download
    [09:25:13] Downloading from: https://market.bos.io/ext/data-processor/1.2.0
    [09:25:13] Package size: 2.4 MB
    [09:25:14] Progress: [████████████████████] 100% (2.4/2.4 MB)
    [09:25:14] Download complete ✓
    [09:25:14] SHA-256 verification: a3f7c9d2e8b1... ✓
  
  Phase 3: Security Validation
    [09:25:15] Signature verification: Valid (@data-team) ✓
    [09:25:15] Threat Level Assessment:
      ├─ Static code analysis: PASSED
      ├─ Dependency vulnerability scan: PASSED (0 issues)
      ├─ Permission review: PASSED
      └─ Assigned TL: TL0 (Trusted) ✓
    [09:25:15] Security scan complete ✓
  
  Phase 4: Dependency Resolution
    [09:25:16] Resolving Python dependencies...
      ├─ numpy >=1.24.0: satisfied (1.26.4 installed)
      ├─ pandas >=2.0.0: satisfied (2.2.1 installed)
      └─ pyarrow >=12.0: installing... ✓ (15.0.2)
    [09:25:18] All dependencies resolved ✓
  
  Phase 5: Installation
    [09:25:18] Extracting package to: ~/.bos/extensions/data-processor@1.2.0/
    [09:25:19] Installing Python dependencies... ✓
    [09:25:20] Registering capabilities (4 found)... ✓
    [09:25:20] Building extension metadata... ✓
    
  Phase 6: Activation
    [09:25:21] Activating extension... ✓
    [09:25:21] Connecting to event bus... ✓
    [09:25:21] Health check: PASSED ✓
  
  ═══════════════════════════════════════════════════════════════════════
  ✅ Installation Complete: data-processor v1.2.0
  
  Installation Time: 9.3 seconds
  Location: ~/.bos/extensions/data-processor@1.2.0/
  Status: ● Active
  EU Cost: 10.0/hour (metering started)
  
  Next Steps:
    • bos ext list              # View all extensions
    • bos task --help           # See capability usage
    • bos ext update --check    # Check for updates
  ═══════════════════════════════════════════════════════════════════════""")
        
        print(f"\n{TerminalColors.OKGREEN}✓ Extension installed and activated{TerminalColors.END}")
        
        self.actor.alex_says("Great! Now let me install an extension from Git with specific version requirements.")
        
        # Step 4: Git installation with build process
        print(f"\n{TerminalColors.OKCYAN}$ bos ext install https://github.com/org/ml-tools --ref v2.0.0 --build{TerminalColors.END}")
        print("  # Install from Git with source build\n")
        print("""  📦 Git Extension Installation
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  
  Source: https://github.com/org/ml-tools
  Reference: v2.0.0 (tag)
  
  Phase 1: Source Acquisition
    [09:26:05] Cloning repository... ✓
    [09:26:08] Fetching tags... ✓
    [09:26:08] Checking out v2.0.0... ✓ (commit: 8f4a2c9)
    [09:26:09] Repository size: 12.4 MB
  
  Phase 2: Manifest Validation
    [09:26:09] Reading bos-extension.yaml... ✓
    [09:26:09] Validating manifest schema... ✓
    [09:26:10] Extension name: ml-tools
    [09:26:10] Version: 2.0.0
    [09:26:10] Build required: Yes (has build.sh)
  
  Phase 3: Security Scan
    [09:26:11] Static analysis... ✓ (TL1 - Low Risk)
    ⚠️  Warning: Git extensions have lower trust level
    ⚠️  Recommendation: Review source code before production use
  
  Phase 4: Build Process
    [09:26:12] Running build.sh...
      ├─ Installing build dependencies... ✓
      ├─ Compiling native extensions... ✓ (took 4.2s)
      ├─ Running tests... ✓ (14 passed)
      └─ Packaging extension... ✓
    [09:26:21] Build successful ✓
    
  Phase 5: Installation
    [09:26:22] Installing to: ~/.bos/extensions/ml-tools@2.0.0/
    [09:26:23] Registering capabilities... ✓
    
  ═══════════════════════════════════════════════════════════════════════
  ✅ Installation Complete: ml-tools v2.0.0 (Git)
  
  Source: GitHub (org/ml-tools @ v2.0.0)
  Build Time: 9.0 seconds
  Security Level: TL1 (Low Risk) - Review recommended
  Status: ○ Installed (manual activation required)
  
  To activate: bos ext activate ml-tools
  ═══════════════════════════════════════════════════════════════════════""")
        
        print(f"\n{TerminalColors.WARNING}⚠️  Git extension installed with TL1 rating - review before production use{TerminalColors.END}")
        
        self.actor.alex_says("Now let me view the complete extension inventory with detailed metrics.")
        
        # Step 5: Enhanced extension list with metrics
        print(f"\n{TerminalColors.OKCYAN}$ bos ext list --metrics --tree{TerminalColors.END}")
        print("  # List extensions with resource metrics and dependency tree\n")
        print("""  📋 Installed Extensions Inventory
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  
  Active Extensions (3):
  ┌──────────────────────────────────────────────────────────────────────┐
  │  ● data-processor v1.2.0                                             │
  │    ├─ Source: Market (@data-team)     Status: ● Active (5m)          │
  │    ├─ EU Cost: 10.0/hour              Total EU: 0.83 consumed        │
  │    ├─ Memory: 234 MB                  CPU: 2.3%                      │
  │    ├─ Capabilities: data-processing.etl, data-processing.transform   │
  │    ├─ Dependencies: numpy ✓, pandas ✓, pyarrow ✓                    │
  │    └─ Security: TL0 ✓                 Last Check: 2m ago             │
  ├──────────────────────────────────────────────────────────────────────┤
  │  ● web-scraper v1.0.5                                                │
  │    ├─ Source: Git (@web-tools)        Status: ● Active (2d)          │
  │    ├─ EU Cost: 8.0/hour               Total EU: 384 consumed         │
  │    ├─ Memory: 156 MB                  CPU: 1.2%                      │
  │    ├─ Capabilities: scraping, harvest, crawl                         │
  │    └─ Security: TL1 ✓                 Health: Good                   │
  ├──────────────────────────────────────────────────────────────────────┤
  │  ● pdf-analyzer v0.9.8                                               │
  │    ├─ Source: Federation              Status: ● Active (1d)          │
  │    ├─ EU Cost: 12.0/hour              Total EU: 288 consumed         │
  │    ├─ Memory: 312 MB                  CPU: 0.8%                      │
  │    ├─ Capabilities: pdf, analysis, ocr                             │
  │    └─ Security: TL1 ✓                 Origin: node-alpha-001         │
  └──────────────────────────────────────────────────────────────────────┘
  
  Installed (Inactive) Extensions (2):
  ┌──────────────────────────────────────────────────────────────────────┐
  │  ○ ml-tools v2.0.0          Git       EU: 15.0/h    [Install: 2m]   │
  │  ○ git-tools v1.5.0         Git       EU: 5.0/h     [Pause: 1d]     │
  └──────────────────────────────────────────────────────────────────────┘
  
  📊 Resource Summary:
     Total EU Cost: 30.0/hour (active) | 20.0/hour (inactive reserve)
     Total Memory: 702 MB (active)
     Total Capabilities: 12 registered
     Security Distribution: TL0: 1, TL1: 4
  
  🔍 Available Actions:
     bos ext activate <id>       # Activate inactive extension
     bos ext deactivate <id>     # Pause active extension
     bos ext update --check      # Check for updates (3 available)
     bos ext remove <id>         # Uninstall extension""")
        
        print(f"\n{TerminalColors.OKGREEN}✓ Extension management complete{TerminalColors.END}")
        print(f"{TerminalColors.DIM}  5 extensions managed | 3 active | 2 inactive | 12 capabilities registered{TerminalColors.END}")
    
    def demo_extension_signing(self):
        """Scene 4: Extension signing, verification and publishing with PKI."""
        self.actor.scene("Extension Signing & Publishing", "PKI-based code signing and trusted distribution", 4, 13)
        
        self.actor.alex_says("I've developed a custom extension. Before publishing, I need to set up code signing for security.")
        
        # Step 1: Show signing key management
        print(f"\n{TerminalColors.OKCYAN}$ bos ext sign --list-keys{TerminalColors.END}")
        print("  # List existing signing keys\n")
        print("""  🔐 Extension Signing Key Management
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  
  No signing keys found in ~/.bos/keys/
  
  B-OS Extension Signing uses Ed25519 cryptographic signatures:
    • Algorithm: Ed25519 (modern, fast, secure)
    • Key format: PEM (PKCS#8)
    • Signature format: Detached (.sig files)
    • Hash function: SHA-256 for package integrity
  
  Benefits of signed extensions:
    ✓ Tamper detection - Any modification breaks signature
    ✓ Authenticity - Proves extension came from you
    ✓ Trust establishment - Higher trust levels in market
    ✓ Federation support - Other nodes can verify your extensions""")
        
        self.actor.alex_says("I need to generate a new signing keypair. Let me create one with proper protection.")
        
        # Step 2: Generate signing keys with detailed output
        print(f"\n{TerminalColors.OKCYAN}$ bos ext sign --generate-keys --passphrase{TerminalColors.END}")
        print("  # Generate Ed25519 signing keypair with passphrase protection\n")
        print("""  🔐 Extension Signing Key Generation
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  
  Algorithm: Ed25519 (RFC 8032)
  Security Level: 128-bit (equivalent to RSA-3072)
  
  Phase 1: Key Generation
    [09:30:15] Generating random seed from /dev/urandom... ✓
    [09:30:15] Creating Ed25519 keypair... ✓
    [09:30:15] Keypair fingerprint: a3f7c9d2e8b1...
  
  Phase 2: Private Key Protection
    [09:30:16] Encrypting private key with AES-256-GCM... ✓
    [09:30:16] KDF: Argon2id (memory-hard, resistant to GPU cracking)
    [09:30:16] Enter passphrase: ********
    [09:30:18] Confirm passphrase: ********
    [09:30:18] Encryption complete ✓
  
  Phase 3: Key Storage
    [09:30:18] Saving private key: ~/.bos/keys/extension_signing_key.pem
      ├─ Permissions: 0600 (owner read/write only)
      ├─ Format: PEM encrypted PKCS#8
      └─ Size: 258 bytes
    [09:30:18] Saving public key: ~/.bos/keys/extension_signing_key.pub
      ├─ Permissions: 0644 (world-readable)
      ├─ Format: PEM SubjectPublicKeyInfo
      └─ Size: 113 bytes
  
  ═══════════════════════════════════════════════════════════════════════
  ✅ Key Generation Complete
  
  Key ID: ext-key-alex-20260325-001
  Fingerprint: a3f7c9d2e8b1f4e5c6a7b8d9e0f1a2b3 (SHA-256)
  Public Key (base64): MCowBQYDK2VwAyEAmVJw... [truncated]
  
  ⚠️  IMPORTANT SECURITY NOTES:
    1. Never share your private key (extension_signing_key.pem)
    2. Back up your private key in a secure location
    3. The passphrase cannot be recovered if forgotten
    4. Public key can be freely distributed
  
  Next: Register your public key with the extension market
  ═══════════════════════════════════════════════════════════════════════""")
        
        print(f"\n{TerminalColors.OKGREEN}✓ Signing keys generated with passphrase protection{TerminalColors.END}")
        
        self.actor.alex_says("Good! Now let me inspect my extension package before signing.")
        
        # Step 3: Inspect extension package
        print(f"\n{TerminalColors.OKCYAN}$ bos ext validate ./my-extension-v1.0.0.zip --verbose{TerminalColors.END}")
        print("  # Validate extension package before signing\n")
        print("""  📦 Extension Package Validation
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  
  Package: my-extension-v1.0.0.zip
  Size: 4.7 MB
  
  Structure Analysis:
    ✓ bos-extension.yaml found and valid
    ✓ src/ directory contains Python modules
    ✓ README.md present
    ✓ LICENSE file present (Apache-2.0)
    ✓ requirements.txt valid
  
  Manifest Validation:
    Extension ID: my-custom-extension
    Version: 1.0.0
    Author: Alex <alex@example.com>
    Capabilities: data-analysis, visualization
    Entry point: src/main.py
    EU Cost: 8.0/hour
  
  Dependency Scan:
    Required: numpy, pandas, matplotlib
    Optional: seaborn, plotly
    All dependencies available in PyPI ✓
  
  Security Pre-check:
    ✓ No suspicious file paths
    ✓ No executable binaries detected
    ✓ No network endpoints in manifest
    ✓ Estimated Threat Level: TL1 (will be TL0 after signing)
  
  Estimated Market Trust after signing: Level 4 (Verified Author)""")
        
        self.actor.alex_says("The package looks good. Now I'll create a cryptographic signature.")
        
        # Step 4: Sign extension with detailed cryptography explanation
        print(f"\n{TerminalColors.OKCYAN}$ bos ext sign ./my-extension-v1.0.0.zip --key ext-key-alex-20260325-001 --detached{TerminalColors.END}")
        print("  # Create Ed25519 signature for extension package\n")
        print("""  🔏 Extension Signing Process
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  
  Package: my-extension-v1.0.0.zip (4,782,341 bytes)
  Key ID: ext-key-alex-20260325-001
  Algorithm: Ed25519 (pure Edwards-curve Digital Signature Algorithm)
  
  Step 1: Package Hashing
    [09:31:22] Computing SHA-256 hash of package...
      Algorithm: SHA-256 (FIPS 180-4)
      Block size: 512 bits
      Digest size: 256 bits
    [09:31:22] Package hash: 8f4a2c9d1e7b3f5a6c8d0e2f4a6b8c0d2e4f6a8b0c2d4e6f8a0b2c4d6e8f0a2b
    [09:31:22] Hash computation complete ✓ (12.4 MB/s)
  
  Step 2: Signature Generation
    [09:31:23] Loading private key from encrypted PEM... ✓
    [09:31:23] Prompting for passphrase... ✓
    [09:31:25] Generating Ed25519 signature...
      Scheme: Ed25519ctx (context-aware)
      Context: "BOS-EXTENSION-SIGN-v1"
      Randomness: Deterministic (RFC 8032)
    [09:31:25] Signature created ✓
  
  Step 3: Signature Packaging
    [09:31:25] Encoding signature to PEM format...
    [09:31:25] Creating detached signature file...
    [09:31:25] Attaching metadata (timestamp, key ID, algorithm)
  
  ═══════════════════════════════════════════════════════════════════════
  ✅ Extension Signed Successfully
  
  Signature File: my-extension-v1.0.0.zip.sig
  Signature Size: 256 bytes
  Package Hash: 8f4a2c9d1e7b3f5a... [SHA-256, truncated]
  Timestamp: 2026-03-25T09:31:25Z (Unix: 1711362685)
  Key ID: ext-key-alex-20260325-001
  Algorithm: Ed25519
  
  Verification Command:
    bos ext verify ./my-extension-v1.0.0.zip --key ext-key-alex-20260325-001.pub
  
  The signature is now embedded in the package and can be verified by:
    • Extension market during upload
    • Other B-OS nodes when installing
    • Federation peers when gossiping
  ═══════════════════════════════════════════════════════════════════════""")
        
        print(f"\n{TerminalColors.OKGREEN}✓ Extension signed with Ed25519 signature{TerminalColors.END}")
        
        self.actor.alex_says("Let me verify the signature works correctly before publishing.")
        
        # Step 5: Verify signature
        print(f"\n{TerminalColors.OKCYAN}$ bos ext verify ./my-extension-v1.0.0.zip{TerminalColors.END}")
        print("  # Verify extension signature\n")
        print("""  🔍 Signature Verification
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  
  Package: my-extension-v1.0.0.zip
  Signature: Found (my-extension-v1.0.0.zip.sig)
  
  Verification Steps:
    [09:31:45] Loading package... ✓ (4.7 MB)
    [09:31:45] Computing SHA-256 hash... ✓
    [09:31:45] Loading signature... ✓ (256 bytes)
    [09:31:45] Extracting public key from signature... ✓
    [09:31:45] Verifying Ed25519 signature...
      ├─ Signature valid: YES ✓
      ├─ Package integrity: INTACT ✓
      └─ Signing time: 2026-03-25T09:31:25Z
  
  Signer Information:
    Key ID: ext-key-alex-20260325-001
    Fingerprint: a3f7c9d2e8b1f4e5...
    Algorithm: Ed25519
    Trust Level: Local (not yet registered with market)
  
  ✅ Verification Result: VALID
  
  The package has not been tampered with and the signature is authentic.""")
        
        print(f"\n{TerminalColors.OKGREEN}✓ Signature verified successfully{TerminalColors.END}")
        
        self.actor.alex_says("Perfect! Now I'll publish to the official extension market.")
        
        # Step 6: Publish to market with trust establishment
        print(f"\n{TerminalColors.OKCYAN}$ bos ext publish ./my-extension-v1.0.0.zip --market official --category data-processing{TerminalColors.END}")
        print("  # Publish signed extension to official market\n")
        print("""  📤 Extension Market Publication
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  
  Target Market: official (https://market.bos.io)
  Extension: my-custom-extension v1.0.0
  
  Phase 1: Authentication
    [09:32:10] Authenticating with market... ✓
    [09:32:10] Author: @alex-prod (verified)
    [09:32:10] Reputation Score: 0.87 (Good standing)
  
  Phase 2: Package Upload
    [09:32:11] Uploading my-extension-v1.0.0.zip...
      Size: 4.7 MB
      Progress: [████████████████████] 100%
    [09:32:14] Upload complete ✓
    [09:32:14] CDN propagation: Initiated
  
  Phase 3: Signature Verification
    [09:32:15] Extracting signature from package... ✓
    [09:32:15] Verifying Ed25519 signature against market registry... ✓
    [09:32:15] Checking public key reputation...
      ├─ Key registered: 2026-03-25
      ├─ Previous extensions: 0 (new author)
      └─ Trust boost: First-time author program eligible
  
  Phase 4: Security Analysis
    [09:32:18] Static code analysis... ✓
    [09:32:20] Dependency vulnerability scan... ✓ (0 issues)
    [09:32:22] Behavior pattern analysis... ✓
    [09:32:22] Sandbox test execution... ✓
    [09:32:22] Assigned Threat Level: TL0 (Trusted) ✓
    [09:32:22] Assigned Trust Level: 4 (Verified Author)
  
  Phase 5: Publication
    [09:32:23] Creating extension listing... ✓
    [09:32:23] Generating documentation page... ✓
    [09:32:23] Updating search index... ✓
    [09:32:24] Notifying federation nodes... ✓
  
  ═══════════════════════════════════════════════════════════════════════
  ✅ Extension Published Successfully!
  
  Extension ID: my-custom-extension
  Version: 1.0.0
  Author: @alex-prod
  Trust Level: 4 (Verified Author) ⭐⭐⭐⭐
  Threat Level: TL0 (Trusted)
  Category: Data Processing
  
  Market URL:
    https://market.bos.io/ext/my-custom-extension
  
  Install Command:
    bos ext install my-custom-extension
  
  Federation Gossip:
    Your extension is now being propagated to 47 federation nodes
    Expected full propagation: ~2 minutes
  
  Next Steps:
    • Monitor downloads and ratings
    • Respond to user reviews
    • Push updates with 'bos ext publish' (semantic versioning)
    • Consider applying for Verified Publisher status (Trust Level 5)
  ═══════════════════════════════════════════════════════════════════════""")
        
        print(f"\n{TerminalColors.OKGREEN}✓ Extension published to official market{TerminalColors.END}")
        print(f"{TerminalColors.DIM}  Trust Level: 4 (Verified Author) | TL0 (Trusted) | Propagating to 47 federation nodes{TerminalColors.END}")
    
    def demo_task_execution(self):
        """Scene 5: Intent-driven task execution with TRK-013 agent matching."""
        self.actor.scene("Task Execution", "Natural language intent processing and intelligent agent orchestration", 5, 13)
        
        self.actor.alex_says("Now I'll demonstrate B-OS's intent-driven task execution. I'll submit a business analysis request in natural language.")
        
        # Step 1: Intent submission with detailed parsing
        print(f"\n{TerminalColors.OKCYAN}$ bos task submit --intent 'Analyze Q1 2026 sales data and identify growth drivers' --priority high --context sales-team{TerminalColors.END}")
        print("  # Submit natural language task with business context\n")
        print("""  🎯 Intent Particle Submission
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  
  Raw Intent: "Analyze Q1 2026 sales data and identify growth drivers"
  
  Phase 1: Natural Language Understanding (D-Logos)
    [09:35:12] Tokenizing input... ✓ (12 tokens)
    [09:35:12] Named Entity Recognition:
      ├─ Temporal: Q1 2026
      ├─ Domain: sales
      ├─ Action: analyze, identify
      └─ Target: growth drivers
    [09:35:12] Intent Classification: DATA_ANALYSIS (confidence: 0.96)
    [09:35:12] Sentiment: Neutral (business inquiry)
  
  Phase 2: Intent Decomposition (D-Execution)
    [09:35:13] Breaking down into atomic operations:
    
    ┌─ Intent Particle Graph ──────────────────────────────────────────────┐
    │                                                                      │
    │  🎯 ROOT: Sales Data Analysis (Q1 2026)                              │
    │     ├─ 📊 OP-1: Data Retrieval                                       │
    │     │      └─ Source: sales_db.q1_2026                               │
    │     │      └─ Format: CSV, 2.3M records                              │
    │     │                                                              │
    │     ├─ 🔍 OP-2: Pattern Recognition                                  │
    │     │      └─ Detect: YoY growth, segment performance                │
    │     │      └─ Algorithms: time-series, cohort-analysis               │
    │     │                                                              │
    │     ├─ 📈 OP-3: Growth Driver Identification                         │
    │     │      └─ Method: correlation analysis, contribution margin      │
    │     │      └─ Output: ranked driver list with confidence scores      │
    │     │                                                              │
    │     └─ 📝 OP-4: Report Generation                                    │
    │            └─ Format: PDF + interactive dashboard                    │
    │            └─ Audience: sales-team (executive summary style)         │
    │                                                                      │
    └──────────────────────────────────────────────────────────────────────┘
  
  Phase 3: Resource Estimation (D-Economy)
    [09:35:14] Computing EU cost estimate...
      ├─ Data volume: 2.3M records × 0.001 EU = 2,300 EU
      ├─ Compute (analysis): ~45s × 0.5 EU/s = 22.5 EU
      ├─ Report generation: 5.0 EU
      └─ Estimated Total: 25.0 EU (worst case: 35.0 EU)
    [09:35:14] Budget check: PASS (Account balance: 1,247.50 EU) ✓
  
  ═══════════════════════════════════════════════════════════════════════
  ✅ Task Accepted and Queued
  
  Task ID: task-20260325-001
  Intent Hash: a7f3e9d2c8b1...
  Priority: HIGH (business-critical context detected)
  Queue Position: 1 (next to execute)
  Estimated Start: < 5 seconds
  
  Status: 🔍 AWAITING_AGENT_MATCHING""")
        
        print(f"\n{TerminalColors.OKGREEN}✓ Intent parsed and task queued{TerminalColors.END}")
        
        self.actor.alex_says("The intent has been decomposed into 4 operations. Now the system will match the best agent using the TRK-013 algorithm.")
        
        # Step 2: TRK-013 Agent Matching with detailed scoring
        print(f"\n{TerminalColors.OKCYAN}$ bos task match task-20260325-001 --show-scoring{TerminalColors.END}")
        print("  # View TRK-013 agent matching with detailed scoring\n")
        print("""  🤖 TRK-013 Agent Matching Algorithm
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  
  Task Requirements:
    Capabilities: [data-processing, analysis, report-generation]
    Compute Profile: CPU-intensive, 2GB+ RAM
    Data Sensitivity: Internal (sales data)
    Latency Requirement: < 60 seconds
  
  Phase 1: Candidate Discovery (D-Gateway)
    [09:35:15] Querying capability registry... ✓
    [09:35:15] Found 3 potential agents:
      ├─ data-processor@1.2.0 (local)
      ├─ analytics-suite@3.1.0 (local)
      └─ data-processor@1.2.0 (federation: node-gamma-003)
  
  Phase 2: Multi-Factor Scoring (TRK-013)
  
  ┌─ Agent: data-processor (local) ──────────────────────────────────────┐
  │  Capability Match      0.95  ████████████████████████████████████   │
  │  ├─ data-processing: 1.00 (exact match)                              │
  │  ├─ analysis:        0.90 (partial - statistical only)               │
  │  └─ report-gen:      0.95 (PDF + dashboard supported)                │
  │                                                                       │
  │  Reputation Score      0.94  ███████████████████████████████████░   │
  │  ├─ Historical accuracy: 0.96 (143 tasks, 137 successful)            │
  │  ├─ Average quality:     0.93 (4.65/5.0 stars)                       │
  │  └─ Response time:       0.92 (avg 38s vs 45s target)                │
  │                                                                       │
  │  Resource Availability 0.88  ██████████████████████████████████░░   │
  │  ├─ Current load: 45% (HEADROOM: 55%)                                │
  │  ├─ EU budget remaining: 55.0 EU (sufficient)                        │
  │  └─ Memory available: 1.2 GB (meets 2GB via swap)                    │
  │                                                                       │
  │  Cost Efficiency       0.92  ███████████████████████████████████░   │
  │  ├─ EU cost: 10.0/hour (below budget 15.0/hour)                      │
  │  └─ Estimated total: 23.5 EU (vs 25.0 EU budget)                     │
  │                                                                       │
  │  Network Latency       1.00  ██████████████████████████████████████ │
  │  └─ Local execution: 0ms (no network overhead)                       │
  │                                                                       │
  │  ═══════════════════════════════════════════════════════════════════ │
  │  TOTAL SCORE: 0.938  ⭐ SELECTED                                      │
  │  Confidence: 94.2%                                                    │
  └──────────────────────────────────────────────────────────────────────┘
  
  ┌─ Agent: analytics-suite (local) ─────────────────────────────────────┐
  │  Capability Match:     0.88                                          │
  │  Reputation Score:     0.91                                          │
  │  Resource Availability 0.95  █████████████████████████████████████░ │
  │  Cost Efficiency:      0.75  ██████████████████████████████░░░░░░   │
  │  └─ EU cost: 25.0/hour (above budget)                                │
  │  Network Latency:      1.00                                          │
  │                                                                       │
  │  TOTAL SCORE: 0.898  (2nd place)                                     │
  └──────────────────────────────────────────────────────────────────────┘
  
  ┌─ Agent: data-processor (federation) ─────────────────────────────────┐
  │  Capability Match:     0.95                                          │
  │  Reputation Score:     0.89                                          │
  │  Resource Availability 0.92                                          │
  │  Cost Efficiency:      0.90                                          │
  │  Network Latency:      0.72  ████████████████████████████░░░░░░░░   │
  │  └─ Cross-node latency: 8.7ms (acceptable but suboptimal)            │
  │                                                                       │
  │  TOTAL SCORE: 0.876  (3rd place - federation fallback)               │
  └──────────────────────────────────────────────────────────────────────┘
  
  ═══════════════════════════════════════════════════════════════════════
  ✅ Agent Matching Complete
  
  Selected Agent: data-processor@1.2.0 (local)
  Worker Assignment: worker-alex-003
  Selection Rationale: Highest composite score (0.938), local execution
                       for data privacy, cost-effective, proven track record
  
  Fallback Chain:
    1. analytics-suite@3.1.0 (if data-processor fails)
    2. data-processor@1.2.0@node-gamma-003 (federation fallback)""")
        
        print(f"\n{TerminalColors.OKGREEN}✓ Agent matched: data-processor (score: 0.938){TerminalColors.END}")
        
        self.actor.alex_says("Excellent! The TRK-013 algorithm selected data-processor with a 93.8% confidence score. Let me monitor the execution in real-time.")
        
        # Step 3: Real-time execution monitoring
        print(f"\n{TerminalColors.OKCYAN}$ bos task logs task-20260325-001 --follow{TerminalColors.END}")
        print("  # Real-time task execution logs\n")
        print("""  📊 Real-Time Task Execution: task-20260325-001
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  
  [09:35:16] WORKER_ASSIGNED: worker-alex-003
  [09:35:16] CONTEXT_LOADED: sales-team preferences applied
  [09:35:16] OP-1_START: Data Retrieval
             └─ Connecting to sales_db... ✓
             └─ Query: SELECT * FROM sales WHERE quarter='Q1' AND year=2026
             └─ Records fetched: 2,341,892
             └─ Time: 2.3s
  
  [09:35:19] OP-1_COMPLETE ✓ (3.2s)
  [09:35:19] OP-2_START: Pattern Recognition
             └─ Loading time-series analysis module... ✓
             └─ Computing YoY growth rates...
             └─ Segmenting by customer tier...
             └─ Detected patterns: 23 trends, 7 anomalies
  
  [09:35:28] OP-2_COMPLETE ✓ (8.9s)
  [09:35:28] OP-3_START: Growth Driver Identification
             └─ Correlation matrix computation... ✓
             └─ Ranking drivers by contribution...
             └─ Top 5 drivers identified:
                1. Enterprise segment expansion (+34% contribution)
                2. New product line launch (+28% contribution)
                3. Improved retention (-15% churn) (+18% contribution)
                4. Pricing optimization (+12% contribution)
                5. Seasonal uplift (+8% contribution)
  
  [09:35:38] OP-3_COMPLETE ✓ (10.2s)
  [09:35:38] OP-4_START: Report Generation
             └─ Generating executive summary...
             └─ Creating interactive charts (Plotly)... ✓
             └─ Compiling PDF report... ✓
             └─ Output: /reports/q1-2026-sales-analysis.pdf (4.2 MB)
  
  [09:35:45] OP-4_COMPLETE ✓ (6.8s)
  [09:35:45] QUALITY_CHECK: Running automated QA...
             └─ Data consistency: PASS ✓
             └─ Calculation verification: PASS ✓
             └─ Visualization render: PASS ✓
             └─ Quality Score: 0.94/1.0
  
  [09:35:46] TASK_COMPLETE ✓""")
        
        self.actor.alex_says("Task completed successfully! Let me check the final results and resource consumption.")
        
        # Step 4: Task results with detailed metrics
        print(f"\n{TerminalColors.OKCYAN}$ bos task show task-20260325-001 --metrics{TerminalColors.END}")
        print("  # View complete task results with execution metrics\n")
        print("""  📋 Task Execution Report: task-20260325-001
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  
  📊 Execution Summary
  ┌──────────────────────────────────────────────────────────────────────┐
  │  Task ID:        task-20260325-001                                   │
  │  Status:         ✅ COMPLETED (success)                              │
  │  Duration:       29.2 seconds (vs 45s estimate)                      │
  │  Start Time:     2026-03-25T09:35:16Z                                │
  │  End Time:       2026-03-25T09:35:46Z                                │
  │                                                                       │
  │  Worker:         worker-alex-003                                     │
  │  Agent:          data-processor@1.2.0                                │
  │  Quality Score:  0.94/1.0 ⭐⭐⭐⭐                                       │
  └──────────────────────────────────────────────────────────────────────┘
  
  💰 Resource Consumption
  ┌──────────────────────────────────────────────────────────────────────┐
  │  EU Cost:        23.5 EU (vs 25.0 EU estimated)                      │
  │  ├─ Data processing:  15.2 EU                                        │
  │  ├─ Analysis compute:  6.3 EU                                        │
  │  └─ Report generation: 2.0 EU                                        │
  │                                                                       │
  │  Compute:         42.3 CPU-seconds                                   │
  │  Memory Peak:     1.8 GB                                             │
  │  I/O Read:        234 MB (sales data)                                │
  │  I/O Write:       4.7 MB (reports + outputs)                         │
  └──────────────────────────────────────────────────────────────────────┘
  
  🔍 Key Findings (Auto-Generated Executive Summary)
  ┌──────────────────────────────────────────────────────────────────────┐
  │  Q1 2026 Sales Performance Analysis                                  │
  │                                                                       │
  │  🎯 HEADLINE: Revenue up 23% YoY, exceeding targets by 8%            │
  │                                                                       │
  │  📈 Key Metrics:                                                      │
  │     • Total Revenue: $12.4M (vs $10.1M Q1 2025)                      │
  │     • Growth Rate: +23% YoY                                          │
  │     • Customer Acquisition: +156 new customers                       │
  │     • Customer Acquisition Cost: -15% (improved efficiency)          │
  │     • Churn Rate: 2.3% (all-time low, vs 4.1% industry avg)          │
  │                                                                       │
  │  🚀 Growth Drivers (ranked by impact):                               │
  │     1. Enterprise segment expansion (+34% contribution)              │
  │        └─ 12 new enterprise clients, avg deal size $450K             │
  │     2. New product line launch (+28% contribution)                   │
  │        └─ AI Analytics module drove $2.1M in new revenue            │
  │     3. Improved retention initiatives (+18% contribution)            │
  │        └─ Customer success program reduced churn by 40%             │
  │     4. Pricing optimization (+12% contribution)                      │
  │        └─ Dynamic pricing increased ASP by 8%                       │
  │     5. Seasonal uplift (+8% contribution)                            │
  │                                                                       │
  │  ⚠️  Risk Factors:                                                    │
  │     • SMB segment showing -5% decline (monitoring required)          │
  │     • APAC region underperforming vs forecast (-12%)                 │
  │                                                                       │
  │  💡 Recommendations:                                                  │
  │     1. Accelerate Enterprise sales team hiring                       │
  │     2. Investigate SMB churn drivers                                 │
  │     3. Review APAC go-to-market strategy                             │
  └──────────────────────────────────────────────────────────────────────┘
  
  📄 Generated Artifacts
  ┌──────────────────────────────────────────────────────────────────────┐
  │  Primary Report:                                                     │
  │    /reports/q1-2026-sales-analysis.pdf (4.2 MB)                     │
  │    └─ 24 pages, executive summary, detailed charts                   │
  │                                                                       │
  │  Data Exports:                                                       │
  │    /data/q1-2026-processed.csv (234 MB)                             │
  │    /data/q1-2026-segment-breakdown.xlsx (12 MB)                     │
  │                                                                       │
  │  Interactive Dashboard:                                              │
  │    https://analytics.bos.io/d/q1-sales-2026 (shareable link)        │
  │                                                                       │
  │  Knowledge Graph Entries:                                            │
  │    └─ 47 facts extracted and stored in D-Memory                      │
  └──────────────────────────────────────────────────────────────────────┘""")
        
        # Step 5: Swarm status showing the worker
        print(f"\n{TerminalColors.OKCYAN}$ bos swarm radar --task task-20260325-001{TerminalColors.END}")
        print("  # View Swarm worker status for this task\n")
        print("""  ⚡ Swarm Worker Status (Task Context)
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  
  ┌─ worker-alex-003 (Task Executor) ────────────────────────────────────┐
  │  Status: IDLE (completed task-20260325-001)                          │
  │                                                                       │
  │  Task History (Last 24h):                                            │
  │    ├─ task-20260325-001 ✅ COMPLETED  (29.2s, 23.5 EU)              │
  │    ├─ task-20260325-002 ✅ COMPLETED  (18.5s, 15.2 EU)              │
  │    ├─ task-20260324-089 ✅ COMPLETED  (42.1s, 31.8 EU)              │
  │    └─ Success Rate: 100% (23/23 tasks)                               │
  │                                                                       │
  │  Current Load:                                                       │
  │    EU Budget:  100.0 EU/day                                          │
  │    EU Consumed: 68.7 EU (69%)                                        │
  │    Memory:      1.2 GB / 4.0 GB (30%)                                │
  │    CPU:         12% current (peak 78% during analysis)               │
  │                                                                       │
  │  Capabilities: data-processing, analysis, visualization, report-gen  │
  └──────────────────────────────────────────────────────────────────────┘
  
  ┌─ Other Workers (Available) ──────────────────────────────────────────┐
  │  worker-alex-001  ACTIVE  23.5/100 EU  [data, etl]                   │
  │  worker-alex-002  ACTIVE  67.2/100 EU  [ml, inference]               │
  │  worker-alex-004  ACTIVE  12.1/100 EU  [harvest, scrape]             │
  └──────────────────────────────────────────────────────────────────────┘""")
        
        print(f"\n{TerminalColors.OKGREEN}✓ Task execution complete{TerminalColors.END}")
        print(f"{TerminalColors.DIM}  Task ID: task-20260325-001 | Duration: 29.2s | EU: 23.5 | Quality: 0.94 | Artifacts: 4 files{TerminalColors.END}")
    
    def demo_federation(self):
        """Scene 6: Enhanced federation with P2P topology visualization."""
        self.actor.scene("Federation Network", "P2P networking, gossip protocol and cross-node discovery", 6, 13)
        
        self.actor.alex_says("The system is federated with other nodes. Let me check the P2P network topology and health.")
        
        print(f"\n{TerminalColors.OKCYAN}$ bos federation status --topology --gossip{TerminalColors.END}")
        print("  # View P2P network topology and gossip protocol status\n")
        print("""  🌐 Federation Network Status
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  
  Local Node: node-alex-prod-001
  Status: 🟢 ONLINE (Fully Federated)
  Role: Active Participant (contributing compute & storage)
  
  ┌─ Network Topology ───────────────────────────────────────────────────┐
  │                                                                      │
  │                    [bootstrap-1.bos.io]                              │
  │                           │                                          │
  │         ┌─────────────────┼─────────────────┐                        │
  │         │                 │                 │                        │
  │    [node-alpha-001]◄────►[YOU]◄──────────►[node-gamma-003]          │
  │    192.168.1.10    15ms  node-alex    8.7ms  192.168.1.12           │
  │    Rep: 0.95 ⭐          prod-001            Rep: 0.92 ⭐            │
  │         │                                      │                     │
  │         │                                      │                     │
  │    [node-beta-002]                    [node-delta-004]               │
  │    192.168.1.11    23.5ms             10.0.0.5    45.3ms            │
  │    Rep: 0.87                           Rep: 0.76 ⚠️                  │
  │                                                                      │
  │  Connections: 4 peers (optimal: 5-8)                                 │
  │  Network Type: Partial Mesh (auto-optimized)                         │
  └──────────────────────────────────────────────────────────────────────┘
  
  ┌─ Peer Details ───────────────────────────────────────────────────────┐
  │  Peer                Latency    Conn    Uptime    Caps          Rep   │
  ├──────────────────────────────────────────────────────────────────────┤
  │  node-alpha-001      15.2ms    WebRTC  14d 3h    12 ext       0.95 ⭐ │
  │  node-beta-002       23.5ms    TCP     3d 12h    8 ext        0.87   │
  │  node-gamma-003      8.7ms     QUIC    21d 7h    15 ext       0.92 ⭐ │
  │  node-delta-004      45.3ms    TCP     6h 23m    3 ext        0.76 ⚠️ │
  └──────────────────────────────────────────────────────────────────────┘
  
  ┌─ Gossip Protocol Status ─────────────────────────────────────────────┐
  │  Protocol: BOS-Gossip-v2 (epidemic broadcast)                        │
  │                                                                       │
  │  Last Gossip Round: 2.3 seconds ago                                  │
  │  Gossip Fanout: 3 peers per round                                    │
  │  Convergence Time: ~log(n) rounds (observed: 2-4 rounds)             │
  │                                                                       │
  │  Synced Data:                                                        │
  │    ├─ Extension Catalog: 47 entries (version: 1847)                  │
  │    ├─ Reputation Table: 23 nodes (version: 8923)                     │
  │    ├─ Quarantine List: 2 entries (version: 45)                       │
  │    └─ EU Exchange Rates: AMM snapshot (version: 12034)               │
  │                                                                       │
  │  Bandwidth Usage: 34 KB/s (gossip) + 128 KB/s (extension queries)    │
  └──────────────────────────────────────────────────────────────────────┘
  
  🛡️ Federation Immunity Sync:
    ├─ Shared quarantine: 2 entries (synchronized across all peers)
    ├─ Threat intelligence: 12 IOCs shared in last hour
    └─ Federation health score: 0.88 (weighted by peer reputation)""")
        
        self.actor.alex_says("Great! I can see 4 peers with good connectivity. Let me discover what extensions are available across the federation.")
        
        print(f"\n{TerminalColors.OKCYAN}$ bos ext discover --federated --sort reputation --filter capability=ml{TerminalColors.END}")
        print("  # Discover ML extensions from federation nodes\n")
        print("""  🔍 Federated Extension Discovery
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  
  Querying 4 peers for extensions with capability 'ml'...
  
  ┌─ From node-alpha-001 (rep: 0.95 ⭐) ──────────────────────────────────┐
  │  📦 advanced-ml v3.2.0                                               │
  │     ├─ Author: @ml-labs (Trust: 5/5)                                 │
  │     ├─ Capabilities: ml, deep-learning, gpu-acceleration, pytorch    │
  │     ├─ EU Cost: 25.0/hour                                            │
  │     ├─ Security: TL0 (signed by @ml-labs)                            │
  │     ├─ Downloads (federation): 1,247                                  │
  │     └─ Distance: 1 hop (15.2ms)                                       │
  │                                                                      │
  │  📦 nlp-toolkit v2.8.1                                               │
  │     ├─ Capabilities: nlp, transformers, bert, gpt                    │
  │     ├─ EU Cost: 18.0/hour                                            │
  │     └─ Security: TL1                                                 │
  └──────────────────────────────────────────────────────────────────────┘
  
  ┌─ From node-gamma-003 (rep: 0.92 ⭐) ──────────────────────────────────┐
  │  📦 federated-learning v1.8.0                                        │
  │     ├─ Author: @research-team (Trust: 4/5)                           │
  │     ├─ Capabilities: federated-learning, privacy, differential-privacy│
  │     ├─ EU Cost: 32.0/hour                                            │
  │     ├─ Security: TL0                                                 │
  │     ├─ Downloads: 892                                                 │
  │     └─ Distance: 1 hop (8.7ms) ⭐ lowest latency                      │
  │                                                                      │
  │  📦 computer-vision v4.1.0                                           │
  │     ├─ Capabilities: cv, opencv, yolo, image-classification          │
  │     └─ EU Cost: 22.0/hour                                            │
  └──────────────────────────────────────────────────────────────────────┘
  
  Total discovered: 4 extensions (2 from alpha, 2 from gamma)
  Recommendation: federated-learning (closest, highest rep source)""")
        
        self.actor.alex_says("I found some great ML extensions. Let me install the federated-learning extension from the closest node.")
        
        print(f"\n{TerminalColors.OKCYAN}$ bos ext install federation://node-gamma-003/federated-learning --verify{TerminalColors.END}")
        print("  # Install from federation with verification\n")
        print("""  📦 Federated Extension Installation
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  
  Source: federation://node-gamma-003/federated-learning
  Protocol: BOS-FED-v1 (content-addressed)
  
  Phase 1: Source Resolution
    [09:40:12] Resolving federation URI... ✓
    [09:40:12] Target node: node-gamma-003 (192.168.1.12:7942)
    [09:40:12] Node reputation: 0.92 ⭐ (trusted)
    [09:40:12] Network distance: 1 hop (8.7ms latency)
  
  Phase 2: Content Discovery
    [09:40:13] Querying extension manifest... ✓
    [09:40:13] Version: federated-learning v1.8.0
    [09:40:13] Content CID: bafybeigdyrzt5sfp7udm7hu76uh7y26nf3efuylqabf3oclgtqy55fbzdi
    [09:40:13] Package size: 12.4 MB
  
  Phase 3: P2P Content Retrieval
    [09:40:14] Checking local DHT for providers... miss
    [09:40:14] Downloading from node-gamma-003 via QUIC...
      Progress: [████████████████████] 100% (12.4/12.4 MB)
    [09:40:18] Download complete ✓ (4.2s @ 2.95 MB/s)
  
  Phase 4: Content Verification
    [09:40:19] Verifying CID match... ✓ (SHA-256: bafybei...)
    [09:40:19] Checking author signature... ✓ (@research-team)
    [09:40:19] Cross-validating with 2 other federation nodes... ✓
  
  Phase 5: Security & Installation
    [09:40:20] Threat Level Assessment: TL0 ✓
    [09:40:20] Installing to: ~/.bos/extensions/federated-learning@1.8.0/
    [09:40:21] Registering capabilities (3 found)... ✓
    [09:40:21] Activation: ● Active
  
  ═══════════════════════════════════════════════════════════════════════
  ✅ Federation Installation Complete
  
  Extension: federated-learning v1.8.0
  Source: node-gamma-003 (federation)
  Download Time: 4.2 seconds
  Trust Source: Federation consensus (3/4 nodes verified)
  Status: ● Active, ready for use
  
  Federation Benefits:
    • Decentralized: No single point of failure
    • Verified: Multiple nodes attested to content
    • Efficient: Downloaded from closest peer (8.7ms)
    • Current: Gossip protocol ensures fresh catalog
  ═══════════════════════════════════════════════════════════════════════""")
        
        print(f"\n{TerminalColors.OKGREEN}✓ Federation extension installed and verified{TerminalColors.END}")
        print(f"{TerminalColors.DIM}  4 peers connected | 47 extensions discovered | 8.7ms avg latency to closest peer{TerminalColors.END}")
    
    def demo_federation_install(self):
        """Scene 7: Federation extension installation (placeholder for flow separation)."""
        # This scene's content is now integrated into demo_federation
        # Keeping as placeholder for scene numbering consistency
        pass
    def demo_economy(self):
        """Scene 8: Enhanced economy system with AMM mechanics and EU flow analysis."""
        self.actor.scene("Economy System", "EU energy units, AMM market mechanics and staking rewards", 8, 13)
        
        self.actor.alex_says("Let me check the economy system. B-OS uses Energy Units (EU) as the native currency for resource allocation.")
        
        print(f"\n{TerminalColors.OKCYAN}$ bos economy balance --detailed{TerminalColors.END}")
        print("  # Detailed EU balance with transaction history\n")
        print("""  💰 Energy Unit (EU) Balance & Flow Analysis
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  
  ┌─ Account Overview ───────────────────────────────────────────────────┐
  │  Account: node-alex-prod-001                                         │
  │  Account Type: Federated Node (GOLD tier)                            │
  │                                                                       │
  │  💎 Current Balance:        1,247.50 EU                              │
  │  🔒 Staked (Locked):          500.00 EU (40.1%)                      │
  │  💧 Liquid (Available):       747.50 EU (59.9%)                      │
  │                                                                       │
  │  📈 Lifetime Statistics:                                              │
  │     Total Earned:    3,450.00 EU                                     │
  │     Total Spent:     2,202.50 EU                                     │
  │     Net Flow:        +1,247.50 EU (positive)                         │
  │     ROI (30d):       +23.5% 📈                                       │
  └──────────────────────────────────────────────────────────────────────┘
  
  ┌─ EU Flow Analysis (24h) ─────────────────────────────────────────────┐
  │                                                                       │
  │  📥 Income Sources (Total: +156.50 EU):                               │
  │     ├─ Task Rewards:        +89.00 EU (56.9%)                        │
  │     ├─ Staking Rewards:     +42.50 EU (27.2%) ⭐                     │
  │     ├─ Federation Fees:     +18.00 EU (11.5%)                        │
  │     └─ Knowledge Sales:      +7.00 EU (4.5%)                         │
  │                                                                       │
  │  📤 Expense Categories (Total: -143.75 EU):                           │
  │     ├─ Task execution:      -62.00 EU (43.1%) ████████████           │
  │     ├─ Knowledge storage:   -35.50 EU (24.7%) ███████                │
  │     ├─ Network federation:  -28.25 EU (19.7%) █████                  │
  │     ├─ Extension hosting:   -18.00 EU (12.5%) ███                    │
  │     └─ Network fees:          -0.00 EU (0.0%)                        │
  │                                                                       │
  │  ⚡ Net Flow: +12.75 EU/hour (POSITIVE) 🟢                           │
  │     Trend: ↗️  Accelerating (+5.2% vs last 24h)                      │
  │                                                                       │
  └──────────────────────────────────────────────────────────────────────┘""")
        
        self.actor.alex_says("My EU flow is positive. Now let me check the AMM market for Nectar trading.")
        
        print(f"\n{TerminalColors.OKCYAN}$ bos economy market --amm --depth{TerminalColors.END}")
        print("  # View AMM market with liquidity depth\n")
        print("""  🍯 Nectar Market (AMM-based Decentralized Exchange)
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  
  ┌─ Market Overview ────────────────────────────────────────────────────┐
  │  Trading Pair: EU/N (Energy Unit / Nectar)                           │
  │  AMM Model: Constant Product (x × y = k)                             │
  │  Liquidity Provider Fee: 0.3% per trade                              │
  │                                                                       │
  │  💰 Current Price: 0.0042 EU/N (1 N = 238.10 EU)                     │
  │     24h Change: +2.3% 📈                                             │
  │     24h High:   0.0043 EU/N                                          │
  │     24h Low:    0.0041 EU/N                                          │
  │     24h Volume: 5,230.00 EU / 1,244,048 N                            │
  │                                                                       │
  │  💧 Liquidity Pool:                                                  │
  │     EU Locked:    15,420.50 EU   ████████████████████████████████   │
  │     Nectar Locked: 3,671,542 N   ████████████████████████████████   │
  │     Total Value:   ~30,841 EU (~$15,420 USD)                         │
  │     k (Constant):  56,619,085,441 (EU × N)                           │
  │                                                                       │
  │  👥 LPs (Liquidity Providers): 47 nodes                              │
  │     My LP Share:   2.34% (360.84 EU + 85,914 N)                      │
  │     Earned Fees:   12.45 EU (24h)                                    │
  └──────────────────────────────────────────────────────────────────────┘
  
  ┌─ Order Book Depth (Simulated) ───────────────────────────────────────┐
  │  Bids (Buy Nectar)          │          Asks (Sell Nectar)            │
  │  Price(EU/N)  Depth(N)      │      Price(EU/N)  Depth(N)             │
  │  ───────────────────────────┼───────────────────────────             │
  │  0.00400     125,000        │      0.00420     89,500  ← Current     │
  │  0.00395     234,000        │      0.00425     156,000               │
  │  0.00390     378,000        │      0.00430     234,000               │
  │  0.00385     512,000        │      0.00435     389,000               │
  │  0.00380     678,000        │      0.00440     567,000               │
  └──────────────────────────────────────────────────────────────────────┘""")
        
        self.actor.alex_says("I can see the AMM market has good liquidity. Let me simulate a trade and check my reputation-based discounts.")
        
        print(f"\n{TerminalColors.OKCYAN}$ bos economy simulate --buy 10000 --token N --from EU{TerminalColors.END}")
        print("  # Simulate trading 10,000 Nectar\n")
        print("""  🔄 Trade Simulation: Buy 10,000 Nectar
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  
  Input:     42.35 EU
  Output:    10,000 N (after 0.3% fee: 9,970 N effective)
  Price:     0.004235 EU/N (includes slippage)
  Slippage:  +0.83% (due to trade size vs liquidity)
  
  ┌─ Fee Breakdown ──────────────────────────────────────────────────────┐
  │  Base AMM Fee (0.3%):        0.127 EU                                │
  │  Reputation Discount (GOLD): -0.038 EU (-30%) ⭐                     │
  │  Federation Discount:        -0.019 EU (-15%)                        │
  │  ─────────────────────────────────────────                           │
  │  Effective Fee:              0.070 EU (0.165%)                       │
  └──────────────────────────────────────────────────────────────────────┘
  
  💡 You have GOLD reputation tier, saving 30% on all fees!
  💡 Staking 500+ EU provides additional 15% fee discount.""")
        
        print(f"\n{TerminalColors.OKGREEN}✓ Economy analysis complete{TerminalColors.END}")
        print(f"{TerminalColors.DIM}  Balance: 1,247.50 EU | Flow: +12.75 EU/hour | LP Share: 2.34% | Nectar: 296,976 N{TerminalColors.END}")

    
    def demo_security(self):
        """Scene 9: Security and immunity with threat detection."""
        self.actor.scene("Security & Immunity", "Threat detection and quarantine system", 9, 13)
        
        self.actor.alex_says("Let me check the security status of my system.")
        
        print(f"\n{TerminalColors.OKCYAN}$ bos immunity status{TerminalColors.END}")
        print("  # Check immunity system status\n")
        print("""  🛡️ Immunity System Status
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  Overall Threat Level: 🟢 TL1 (Low)
  Safe Mode: ○ Inactive
  System Shield: ● HARDENED (cgroups v2)

  Quarantine Status:
    ├─ Active quarantines: 2
    └─ Pending review: 0

  🔍 Quarantined Agents:
  ┌──────────────────┬────────────────────────┬──────────┐
  │ Agent ID         │ Reason                 │ Duration │
  ├──────────────────┼────────────────────────┼──────────┤
  │ agent-temp-073   │ High memory usage      │ 12m      │
  │ worker-test-002  │ Failed health checks   │ 45m      │
  └──────────────────┴────────────────────────┴──────────┘""")
        
        self.actor.alex_says("One of the workers was quarantined due to health check failures. Let me investigate.")
        
        print(f"\n{TerminalColors.OKCYAN}$ bos immunity quarantine show worker-test-002{TerminalColors.END}")
        print("  # View quarantine details\n")
        print("""  🔍 Quarantine Details: worker-test-002
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  Reason: Failed 3 consecutive health checks
  Severity: MEDIUM

  📊 Health Check History:
    ├─ [09:00:00] ❌ Failed - Heartbeat timeout (5.2s)
    ├─ [08:59:00] ❌ Failed - Heartbeat timeout (4.8s)
    └─ [08:58:00] ❌ Failed - Memory usage critical (94%)

  🔍 Root Cause Analysis:
    ├─ Likely cause: Memory leak in extension 'ml-inference'
    └─ Recommendation: Restart worker, update extension""")
        
        self.actor.alex_says("The issue was identified. Let me release and restart the worker.")
        
        print(f"\n{TerminalColors.OKCYAN}$ bos immunity quarantine release worker-test-002 --restart{TerminalColors.END}")
        print("  # Release and restart worker\n")
        print("""  ✅ Worker Released and Restarted
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  Worker: worker-test-002
  Status: 🟢 HEALTHY (new PID: 43,102)""")
    
    def demo_high_threat_extension(self):
        """Scene 10: Handle high threat level extension installation with sandbox."""
        self.actor.scene("High Threat Extension Handling", "TL3+ sandbox installation with automatic quarantine", 8, 13)
        
        self.actor.alex_says("Now let me demonstrate handling a high-threat extension. I'll try to install an unsigned extension.")
        
        print(f"\n{TerminalColors.OKCYAN}$ bos ext install ./untrusted-extension.zip --force{TerminalColors.END}")
        print("  # Attempt to install unsigned extension\n")
        print("""  ⚠️  High Threat Extension Detected
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  Package: untrusted-extension.zip
  Analysis:
    ├─ Signature: ❌ Not found
    ├─ Source verification: ❌ Failed
    ├─ Static analysis: ⚠️  Suspicious network calls detected
    └─ Threat Level: TL3 (High Risk)

  🔒 Automatic Protections Triggered:
    ├─ Safe Mode: ● ACTIVATED
    ├─ Network isolation: ● ENABLED
    ├─ Filesystem restrictions: ● READ-ONLY
    └─ Resource limits: CPU 10%, Memory 256MB

  ⚠️  This extension will run in an isolated sandbox environment.""")
        
        print(f"\n{TerminalColors.WARNING}⚠️  TL3 Extension quarantined and sandboxed{TerminalColors.END}")
        
        self.actor.alex_says("The system automatically detected the threat and applied sandbox restrictions.")
        
        print(f"\n{TerminalColors.OKCYAN}$ bos immunity status{TerminalColors.END}")
        print("  # Check immunity status after TL3 detection\n")
        print("""  🛡️ Immunity System Status
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  Overall Threat Level: 🟡 TL3 (High) - SAFE MODE ACTIVE
  Safe Mode: ● ACTIVE (1 quarantine)
  System Shield: ● HARDENED (cgroups v2)

  🔍 Quarantined Extensions:
  ┌──────────────────────┬──────────┬─────────────────────────────┐
  │ Extension            │ Threat   │ Restrictions                │
  ├──────────────────────┼──────────┼─────────────────────────────┤
  │ untrusted-extension  │ TL3      │ Network: ❌ FS: RO CPU: 10% │
  └──────────────────────┴──────────┴─────────────────────────────┘

  📊 Sandbox Status:
    ├─ Container: ● Running (isolated)
    ├─ Network:   ❌ Blocked
    ├─ Filesystem: 🔒 Read-only
    └─ Audit log: 24 events captured""")
        
        print(f"\n{TerminalColors.OKGREEN}✓ Threat contained in sandbox{TerminalColors.END}")
    
    def demo_knowledge(self):
        """Scene 11: Knowledge and memory with FactGraph queries."""
        self.actor.scene("Knowledge Management", "FactGraph queries and knowledge harvesting", 10, 13)
        
        self.actor.alex_says("Let me query the knowledge graph for sales performance data.")
        
        print(f"\n{TerminalColors.OKCYAN}$ bos memory query 'Q1 2026 sales performance'{TerminalColors.END}")
        print("  # Query knowledge graph\n")
        print("""  🔍 Knowledge Graph Query Results
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  Query: \"Q1 2026 sales performance\"
  Entities found: 5 | Relationships: 12 | Facts: 23

  📊 Knowledge Subgraph:

  [Entity: Q1_2026_Report]
    ├─ rdf_type: FinancialReport
    ├─ dct_title: \"Q1 2026 Sales Analysis\"
    ├─ bos_revenue: \"$4.2M\"
    ├─ bos_growth: \"+23%\"
    └─ dct_source: task-20260325-001

  [Entity: Enterprise_Segment]
    ├─ rdf_type: MarketSegment
    ├─ bos_contribution: \"68%\"
    └─ bos_growth: \"+34%\"

  🔗 Relationships:
    Q1_2026_Report → dct_hasPart → Enterprise_Segment
    Enterprise_Segment → bos_driver → APAC_Region""")
        
        self.actor.alex_says("I can also set up automatic knowledge harvesting from sources.")
        
        print(f"\n{TerminalColors.OKCYAN}$ bos harvest schedule --source https://techcrunch.com --interval 6h{TerminalColors.END}")
        print("  # Schedule knowledge harvesting\n")
        print("""  🌾 Harvest Schedule Created
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  Schedule ID: harvest-20260325-001
  Status: ✅ ACTIVE

  Source: https://techcrunch.com
  ├─ Type: RSS Feed
  ├─ Interval: Every 6 hours
  ├─ Quality threshold: 0.6
  └─ Max articles per run: 50

  📊 Processing Pipeline:
    Fetch → Extract → Transform → Validate → Store

  ⏰ Next run: 15:00:00 (in 5h 42m)""")
    
    def _show_dashboard_view(self, view_name: str, highlight: int = 1):
        """Helper to display a specific dashboard view."""
        views = ["overview", "extensions", "federation", "economy", "security", "evolution"]
        view_labels = ["OVERVIEW", "extensions", "federation", "economy", "security", "evolution"]
        
        # Build view selector with highlight
        view_line = "Views: "
        for i, v in enumerate(view_labels):
            if i + 1 == highlight:
                view_line += f"[{v.upper()}] "
            else:
                view_line += f"{v} "
        
        view_content = {
            "overview": """  ┌─────────────────────────────────────────────────────────────────────┐
  │  🧠 B-OS Dashboard v2.0  │  Views: [OVERVIEW] ext fed eco sec evo  │
  ├──────────┬──────────────────────────────┬───────────────────────────┤
  │ VITALS   │  EXTENSIONS                  │ LOGS                      │
  │ System:  │  ● data-processor  active    │ INFO Task completed       │
  │   ONLINE │  ● ml-inference    active    │ INFO Harvest completed    │
  │ EU: 1.2k │  ○ git-tools       installed │ WARN High EU usage        │
  │ Quar: 0  │  ● web-scraper     active    │ ...                       │
  ├──────────┼──────────────────────────────┤                           │
  │ ECONOMY  │  TASKS                       │                           │
  │ Balance: │  ● Analyze data    RUNNING   │                           │
  │   1247   │  ⚪ Train model    PENDING   │                           │
  │ Price:   │  ✅ Q1 Report      COMPLETED │                           │
  │  0.0042  │                              │                           │
  ├──────────┴──────────────────────────────┴───────────────────────────┤
  │ FEDERATION                                                          │
  │ Status: ● ONLINE (4 peers)  Latency: 15.2ms  Reputation: 0.94 ⭐     │
  └─────────────────────────────────────────────────────────────────────┘""",
            "extensions": """  ┌─────────────────────────────────────────────────────────────────────┐
  │  🧠 B-OS Dashboard v2.0  │  Views: overview [EXTENSIONS] fed eco sec evo │
  ├─────────────────────────────────────────────────────────────────────┤
  │ 📦 INSTALLED EXTENSIONS (5)           STATUS          EU/h    TRUST │
  ├─────────────────────────────────────────────────────────────────────┤
  │ ● data-processor      v1.2.0 (market)    ● Active     10.0    TL0   │
  │ ● ml-tools            v2.0.0 (git)       ○ Paused     15.0    TL1   │
  │ ● advanced-ml         v3.2.0 (federation)● Active     25.0    TL1   │
  │ ● web-scraper         v1.0.5 (git)       ● Active      8.0    TL0   │
  │ ○ untrusted-ext       v0.1.0 (local)     ○ Quarantined 0.0    TL3   │
  ├─────────────────────────────────────────────────────────────────────┤
  │ 🔧 Available Actions: [I]nstall [U]pdate [R]emove [A]ctivate [D]eact│
  └─────────────────────────────────────────────────────────────────────┘""",
            "federation": """  ┌─────────────────────────────────────────────────────────────────────┐
  │  🧠 B-OS Dashboard v2.0  │  Views: overview ext [FEDERATION] eco sec evo │
  ├─────────────────────────────────────────────────────────────────────┤
  │ 🌐 FEDERATION STATUS                                                │
  │ Node ID: node-alex-prod-001  Status: 🟢 ONLINE (Federating)         │
  ├─────────────────────────────────────────────────────────────────────┤
  │ CONNECTED PEERS (4)                                                 │
  │ ┌─────────────────┬──────────────┬──────────┬───────────┬─────────┐ │
  │ │ Node ID         │ Address      │ Latency  │ Reputation│ Ext     │ │
  │ ├─────────────────┼──────────────┼──────────┼───────────┼─────────┤ │
  │ │ node-alpha-001  │ 192.168.1.10 │  15.2ms  │ 0.95 ⭐    │ 12      │ │
  │ │ node-beta-002   │ 192.168.1.11 │  23.5ms  │ 0.87      │  8      │ │
  │ │ node-gamma-003  │ 192.168.1.12 │   8.7ms  │ 0.92 ⭐    │ 15      │ │
  │ │ node-delta-004  │ 10.0.0.5     │  45.3ms  │ 0.76 ⚠️   │  3      │ │
  │ └─────────────────┴──────────────┴──────────┴───────────┴─────────┘ │
  └─────────────────────────────────────────────────────────────────────┘""",
            "economy": """  ┌─────────────────────────────────────────────────────────────────────┐
  │  🧠 B-OS Dashboard v2.0  │  Views: overview ext fed [ECONOMY] sec evo  │
  ├─────────────────────────────────────────────────────────────────────┤
  │ 💰 ENERGY UNITS (EU)                                                │
  │ Balance: 1,247.50 EU      Flow Rate: +12.5 EU/hour 📈               │
  ├─────────────────────────────────────────────────────────────────────┤
  │ 📊 EU CONSUMPTION (24h)                                             │
  │ Task Execution    ████████████████████░░░░░░░░░░ 125.50 EU (45%)    │
  │ Knowledge Storage ██████████░░░░░░░░░░░░░░░░░░░░  67.25 EU (24%)    │
  │ Federation        ███████░░░░░░░░░░░░░░░░░░░░░░░  45.00 EU (16%)    │
  │ Extensions        █████░░░░░░░░░░░░░░░░░░░░░░░░░  32.75 EU (12%)    │
  ├─────────────────────────────────────────────────────────────────────┤
  │ 🍯 NECTAR MARKET (AMM)                                              │
  │ Price: 0.0042 EU/N    24h: +2.3% 📈    Volume: 5,230 EU             │
  │ Liquidity: 15,420 EU / 3,671,542 N                                  │
  └─────────────────────────────────────────────────────────────────────┘""",
            "security": """  ┌─────────────────────────────────────────────────────────────────────┐
  │  🧠 B-OS Dashboard v2.0  │  Views: overview ext fed eco [SECURITY] evo │
  ├─────────────────────────────────────────────────────────────────────┤
  │ 🛡️ SECURITY STATUS                                                  │
  │ Threat Level: 🟡 TL3 (HIGH)    Safe Mode: ● ACTIVE                  │
  ├─────────────────────────────────────────────────────────────────────┤
  │ 🔍 QUARANTINE STATUS                                                │
  │ ┌───────────────────┬────────┬────────────────────────────────────┐ │
  │ │ Agent/Extension   │ Threat │ Restrictions                       │ │
  │ ├───────────────────┼────────┼────────────────────────────────────┤ │
  │ │ worker-test-002   │ TL1    │ Restarted, Healthy                 │ │
  │ │ untrusted-ext     │ TL3    │ Network:❌ FS:RO CPU:10% Mem:256MB │ │
  │ └───────────────────┴────────┴────────────────────────────────────┘ │
  ├─────────────────────────────────────────────────────────────────────┤
  │ 🛡️ SYSTEM SHIELD: ● HARDENED (cgroups v2 + seccomp + apparmor)      │
  └─────────────────────────────────────────────────────────────────────┘""",
            "evolution": """  ┌─────────────────────────────────────────────────────────────────────┐
  │  🧠 B-OS Dashboard v2.0  │  Views: overview ext fed eco sec [EVOLUTION]│
  ├─────────────────────────────────────────────────────────────────────┤
  │ 🌱 GENESIS / EVOLUTION METRICS                                      │
  │ System Maturity: 99.2% ████████████████████████████████████░░░      │
  ├─────────────────────────────────────────────────────────────────────┤
  │ 📈 DOMAIN MATURITY HEATMAP                                          │
  │ D-Execution    95% ████████████████████████████████████████████     │
  │ D-Immunity     94% ███████████████████████████████████████████      │
  │ D-Logos        93% ██████████████████████████████████████████░      │
  │ D-Memory       92% █████████████████████████████████████████░░      │
  │ D-Monitoring   91% ████████████████████████████████████████░░░      │
  │ D-Extension    95% ████████████████████████████████████████████     │
  │ D-Governance   76% ██████████████████████████████████░░░░░░░░░░     │
  ├─────────────────────────────────────────────────────────────────────┤
  │ 🔄 Auto-Update: ● ENABLED    Epoch: OMEGA    Days Active: 1,247     │
  └─────────────────────────────────────────────────────────────────────┘"""
        }
        
        content = view_content.get(view_name, view_content["overview"])
        # Replace the view line
        lines = content.split('\n')
        for i, line in enumerate(lines):
            if 'Views:' in line:
                lines[i] = f"  │  🧠 B-OS Dashboard v2.0  │  {view_line}  │"
        content = '\n'.join(lines)
        print(content)
    
    def demo_dashboard(self):
        """Scene 12: Dashboard with multi-view demonstration."""
        self.actor.scene("Dashboard v2.0", "Real-time monitoring with 6 view modes", 11, 13)
        
        self.actor.alex_says("Finally, let me show you the Dashboard for real-time monitoring.")
        
        print(f"\n{TerminalColors.OKCYAN}$ bos dashboard{TerminalColors.END}")
        print("  # Launch Dashboard v2.0 (switches views automatically in demo)\n")
        
        views = [
            ("overview", "System Overview - Overall health and vitals"),
            ("extensions", "Extensions View - Manage installed extensions"),
            ("federation", "Federation View - P2P network status"),
            ("economy", "Economy View - EU and Nectar metrics"),
            ("security", "Security View - Immunity and quarantine"),
            ("evolution", "Evolution View - Genesis metrics and maturity")
        ]
        
        for i, (view_name, description) in enumerate(views, 1):
            print(f"\n  🖥️  View {i}/6: {description}")
            print(f"  {TerminalColors.DIM}Press 'n' for next, 'p' for previous, 'q' to quit{TerminalColors.END}\n")
            self._show_dashboard_view(view_name, highlight=i)
            if i < len(views):
                time.sleep(0.3)  # Brief pause between views
    
    def demo_maintenance(self):
        """Scene 13: System maintenance and backup."""
        self.actor.scene("System Maintenance", "Updates and backups", 12, 13)
        
        self.actor.alex_says("Before finishing, let me check for extension updates.")
        
        print(f"\n{TerminalColors.OKCYAN}$ bos ext update --dry-run{TerminalColors.END}")
        print("  # Check for updates (dry run)\n")
        print("""  📦 Extension Update Check
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  ┌──────────────────┬─────────┬─────────┬────────┐
  │ Extension        │ Current │ Latest  │ Action │
  ├──────────────────┼─────────┼─────────┼────────┤
  │ data-processor   │ 1.2.0   │ 1.2.0   │ None   │
  │ ml-tools         │ 2.0.0   │ 2.1.0   │ UPDATE │
  │ web-scraper      │ 1.0.5   │ 1.0.6   │ UPDATE │
  └──────────────────┴─────────┴─────────┴────────┘

  Updates available: 2""")
        
        self.actor.alex_says("I'll create a backup before applying any updates.")
        
        print(f"\n{TerminalColors.OKCYAN}$ bos memory backup --full{TerminalColors.END}")
        print("  # Create full system backup\n")
        print("""  💾 System Backup
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  Backup ID: backup-20260325-103000
  Components:
    ✓ D-Memory: FactGraph (2.3 GB, 1,247,832 triples)
    ✓ D-Economy: EU ledger (124 KB)
    ✓ D-Governance: Approval history (456 KB)
    ✓ Configuration: config/ (234 KB)

  Compression: zstd (67% reduction)
  Encryption: AES-256-GCM
  Backup Size: 1.2 GB

  ✅ Backup completed in 23.5 seconds""")
    
    def conclusion(self):
        """Demo conclusion."""
        print(f"""
{TerminalColors.HEADER}{'='*70}{TerminalColors.END}
{TerminalColors.HEADER}                    DEMONSTRATION COMPLETE{TerminalColors.END}
{TerminalColors.HEADER}{'='*70}{TerminalColors.END}

{TerminalColors.OKGREEN}✅ Successfully demonstrated all major B-OS v10.0.0 features:{TerminalColors.END}

{TerminalColors.BOLD}Core Features:{TerminalColors.END}
  ✓ System Initialization & 21-point Health Check
  ✓ Daemon Lifecycle Management
  ✓ Multi-domain System Status

{TerminalColors.BOLD}Extension Framework (7 Phases):{TerminalColors.END}
  ✓ Multi-source Installation (Market, Git, Federation)
  ✓ Security Validation (TL0-TL5 Threat Levels)
  ✓ PKI-based Extension Signing
  ✓ Cross-node Extension Discovery

{TerminalColors.BOLD}Federation & P2P:{TerminalColors.END}
  ✓ Peer Discovery & Connection
  ✓ Reputation System
  ✓ Immunity Synchronization

{TerminalColors.BOLD}Economy System:{TerminalColors.END}
  ✓ Energy Unit (EU) Ledger
  ✓ AMM-based Nectar Market
  ✓ Reputation Scoring

{TerminalColors.BOLD}Task Execution:{TerminalColors.END}
  ✓ Intent-driven Task Submission
  ✓ TRK-013 Agent Selection
  ✓ Swarm Worker Coordination

{TerminalColors.BOLD}Knowledge Management:{TerminalColors.END}
  ✓ FactGraph RDF Storage
  ✓ Knowledge Harvesting
  ✓ Semantic Querying

{TerminalColors.BOLD}Security:{TerminalColors.END}
  ✓ Multi-level Threat Detection
  ✓ Automatic Quarantine
  ✓ Root Cause Analysis

{TerminalColors.BOLD}Dashboard v2.0:{TerminalColors.END}
  ✓ 6 View Modes (Overview, Extensions, Federation, Economy, Security, Evolution)
  ✓ Real-time Updates
  ✓ Keyboard Navigation

{TerminalColors.OKCYAN}
Thank you for exploring SharedBrain B-OS v10.0.0!{TerminalColors.END}

{TerminalColors.DIM}
Documentation: docs/
CLI Help: bos --help
Issues: github.com/sharedbrain/bos/issues
{TerminalColors.END}
""")
    
    def run(self):
        """Run the full demonstration (13 scenes)."""
        self.intro()
        self.demo_initialization()      # Scene 1
        self.demo_system_status()       # Scene 2
        self.demo_extension_management() # Scene 3
        self.demo_extension_signing()   # Scene 4
        self.demo_task_execution()      # Scene 5
        self.demo_federation()          # Scene 6
        self.demo_federation_install()  # Scene 7
        self.demo_economy()             # Scene 8
        self.demo_security()            # Scene 9
        self.demo_high_threat_extension() # Scene 10
        self.demo_knowledge()           # Scene 11
        self.demo_dashboard()           # Scene 12
        self.demo_maintenance()         # Scene 13
        self.conclusion()


def main():
    parser = argparse.ArgumentParser(description='B-OS Full System Demonstration')
    parser.add_argument('--interactive', '-i', action='store_true',
                       help='Pause at each step for manual advancement')
    parser.add_argument('--fast', '-f', action='store_true',
                       help='Run in fast mode (default)')
    parser.add_argument('--scene', type=int, default=None,
                       help='Run only a specific scene (1-13)')
    parser.add_argument('--list-scenes', '-l', action='store_true',
                       help='List all available scenes and exit')
    parser.add_argument('--skip-to', type=str, default=None,
                       help='Skip to a specific scene by name (e.g., "extension", "security")')
    
    args = parser.parse_args()
    
    # Scene definitions for reference
    SCENES = [
        ("initialization", "System Initialization", "bos doctor, bos init, daemon start"),
        ("status", "System Status", "bos status with domain heatmap"),
        ("extension", "Extension Management", "Search, install from market/git"),
        ("signing", "Extension Signing", "PKI signing and publishing"),
        ("task", "Task Execution", "Intent-driven task submission"),
        ("federation", "Federation Network", "P2P status and discovery"),
        ("federation-install", "Federation Install", "Install from federation nodes"),
        ("economy", "Economy System", "EU balance and AMM market"),
        ("security", "Security & Immunity", "Threat detection and quarantine"),
        ("high-threat", "High Threat Handling", "TL3+ sandbox installation"),
        ("knowledge", "Knowledge Management", "FactGraph queries and harvest"),
        ("dashboard", "Dashboard v2.0", "6-view monitoring dashboard"),
        ("maintenance", "System Maintenance", "Updates and backups"),
    ]
    
    # List scenes and exit
    if args.list_scenes:
        print(f"\n{TerminalColors.HEADER}B-OS Demo Scenes (13 total){TerminalColors.END}")
        print(f"{TerminalColors.HEADER}{'='*70}{TerminalColors.END}\n")
        for i, (key, title, desc) in enumerate(SCENES, 1):
            print(f"  {i:2}. {TerminalColors.OKCYAN}{key:20}{TerminalColors.END} - {title}")
            print(f"      {TerminalColors.DIM}{desc}{TerminalColors.END}")
        print(f"\nUsage: python3 demos/full_system_demo.py --scene <1-13>")
        print(f"       python3 demos/full_system_demo.py --skip-to <scene-name>{TerminalColors.END}\n")
        sys.exit(0)
    
    interactive = args.interactive
    
    # Build scene map for skip-to
    scene_map = {key: i for i, (key, _, _) in enumerate(SCENES, 1)}
    
    # Determine start scene
    start_scene = 1
    if args.skip_to:
        if args.skip_to in scene_map:
            start_scene = scene_map[args.skip_to]
        else:
            # Try partial match
            matches = [(k, i) for k, i in scene_map.items() if args.skip_to.lower() in k.lower()]
            if len(matches) == 1:
                start_scene = matches[0][1]
            elif len(matches) > 1:
                print(f"Ambiguous scene name '{args.skip_to}'. Matches: {[k for k, _ in matches]}")
                sys.exit(1)
            else:
                print(f"Unknown scene '{args.skip_to}'. Use --list-scenes to see available scenes.")
                sys.exit(1)
    elif args.scene:
        start_scene = args.scene
    
    # Scene selector for single scene
    if args.scene and not args.skip_to:
        demo = BOSDemo(interactive=False)
        scenes = [
            demo.demo_initialization,
            demo.demo_system_status,
            demo.demo_extension_management,
            demo.demo_extension_signing,
            demo.demo_task_execution,
            demo.demo_federation,
            demo.demo_federation_install,
            demo.demo_economy,
            demo.demo_security,
            demo.demo_high_threat_extension,
            demo.demo_knowledge,
            demo.demo_dashboard,
            demo.demo_maintenance,
        ]
        if 1 <= args.scene <= len(scenes):
            demo.intro() if args.scene == 1 else None
            scenes[args.scene - 1]()
            if args.scene == len(scenes):
                demo.conclusion()
        else:
            print(f"Invalid scene number. Choose 1-{len(scenes)}")
            sys.exit(1)
    else:
        # Run from start_scene to end
        demo = BOSDemo(interactive=interactive)
        if start_scene == 1:
            demo.run()
        else:
            demo.intro()
            scenes = [
                demo.demo_initialization,
                demo.demo_system_status,
                demo.demo_extension_management,
                demo.demo_extension_signing,
                demo.demo_task_execution,
                demo.demo_federation,
                demo.demo_federation_install,
                demo.demo_economy,
                demo.demo_security,
                demo.demo_high_threat_extension,
                demo.demo_knowledge,
                demo.demo_dashboard,
                demo.demo_maintenance,
            ]
            for i in range(start_scene - 1, len(scenes)):
                scenes[i]()
            demo.conclusion()


if __name__ == '__main__':
    main()
