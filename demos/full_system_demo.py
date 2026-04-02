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
        """Scene 1: System initialization."""
        self.actor.scene("System Initialization", "Starting from scratch - initializing the B-OS workspace", 1, 13)
        
        self.actor.alex_says("I need to set up a new B-OS node. Let me start by checking the system requirements.")
        
        print(f"\n{TerminalColors.OKCYAN}$ bos doctor{TerminalColors.END}")
        print("  # Run system diagnostics\n")
        print("""  🔍 B-OS System Doctor - Running 21-point diagnosis...
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  ✓ Python version: 3.14.3 (supported)
  ✓ Dependencies: All 47 packages satisfied
  ✓ Directory structure: Valid (nucleus/, organs/, config/)
  ✓ Database: SQLite connection successful
  ✓ Network ports: 7420, 7421, 8080 available
  🎉 System is healthy and ready for initialization!""")
        
        print(f"\n{TerminalColors.OKGREEN}✓ System is healthy and ready{TerminalColors.END}")
        
        self.actor.alex_says("Great, the system is ready. Now let me initialize the workspace.")
        
        print(f"\n{TerminalColors.OKCYAN}$ bos init --wizard{TerminalColors.END}")
        print("  # Interactive initialization\n")
        print("""  🌱 B-OS Initialization Wizard
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  Step 1/4: Node Identity
    ├─ Node ID: node-alex-prod-001
    ├─ Display Name: Alex-Production-Node
    └─ Location: us-east-1

  Step 2/4: LLM Provider Configuration
    ├─ Provider: OpenAI
    └─ Model: gpt-4o

  Step 3/4: Federation Settings
    ├─ Federation: Enabled
    └─ Bootstrap nodes: 3 configured

  Step 4/4: System Health Check
    ├─ Daemon port: 7420 [available]
    └─ Health port: 8080 [available]

  ✅ Initialization complete!""")
        
        print(f"\n{TerminalColors.OKGREEN}✓ Workspace initialized{TerminalColors.END}")
        
        self.actor.alex_says("Initialization complete. Now I need to start the daemon.")
        
        print(f"\n{TerminalColors.OKCYAN}$ bos daemon start --verbose{TerminalColors.END}")
        print("  # Start B-OS daemon\n")
        print("""  🚀 Starting B-OS Daemon...
  [2026-03-25 09:15:23] INFO: Loading Z-Microkernel substrate...
  [2026-03-25 09:15:25] INFO: Loading 17 D-Domains...
  [2026-03-25 09:15:27] INFO: 🧠 B-OS Daemon ready (PID: 42,951)""")
        
        print(f"\n{TerminalColors.OKGREEN}✓ Daemon started successfully{TerminalColors.END}")
    
    def demo_system_status(self):
        """Scene 2: Check system status."""
        self.actor.scene("System Status Check", "Verifying the system is healthy", 2, 13)
        
        self.actor.alex_says("Let me check the overall system status.")
        
        print(f"\n{TerminalColors.OKCYAN}$ bos status{TerminalColors.END}")
        print("  # Check system status\n")
        print("""  ══════════════════════════════════════════════════════════════════════
                       B-OS System Status
  ══════════════════════════════════════════════════════════════════════

  Health:      ✅ HEALTHY (94.5/100)
  Daemon:      ● ONLINE (PID: 42,951)
  Domains:     17/17 configured
  API Port:    ● 7420 (listening)
  MCP Port:    ● 7421 (listening)
  Connectivity:   ● ONLINE
  Physical Shield: ● HARDENED (cgroups v2)
  Federation:  ● ONLINE (3 peers connected)
  Uptime:      00:05:32

  Organ Heatmap (Maturity & Health):
  ■ D-Execution (95%)   ■ D-Memory (92%)    ■ D-Economy (88%)
  ■ D-Gateway (90%)     ■ D-Immunity (94%)  ■ D-Genesis (87%)
  ▤ D-Governance (76%)  ■ D-Monitoring (91%) ■ D-Extension (95%)
  ■ D-Knowledge (89%)   ■ D-Voice (78%)     ■ D-Continuity (85%)
  ■ D-Logos (93%)       ■ D-Excretion (82%) ■ D-Harvest (91%)
  ■ D-Intelligence (88%) ■ D-Harness (86%)   ■ D-Monitoring (91%)

  Legend: ■=Healthy ▤=Warning □=Critical
  """)
        
        print(f"\n{TerminalColors.OKGREEN}✓ All domains healthy{TerminalColors.END}")
    
    def demo_extension_management(self):
        """Scene 3: Extension management."""
        self.actor.scene("Extension Management", "Installing and managing extensions", 3, 13)
        
        self.actor.alex_says("I need to install some extensions. Let me search for data processing tools.")
        
        print(f"\n{TerminalColors.OKCYAN}$ bos ext search 'data processing'{TerminalColors.END}")
        print("  # Search market for extensions\n")
        print("""  🔍 Market Search Results: 'data processing' (12 total)
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  ID                    Name                      Version  Rating  Downloads
  ─────────────────────────────────────────────────────────────────────────
  data-processor        Data Processing Suite     1.2.0    ★★★★★   1,247
  ml-inference          ML Model Inference        2.1.0    ★★★★☆   892
  pandas-tools          Pandas Utilities          1.0.3    ★★★★☆   634
  """)
        
        self.actor.alex_says("I'll install the data-processor extension from the market.")
        
        print(f"\n{TerminalColors.OKCYAN}$ bos ext install data-processor{TerminalColors.END}")
        print("  # Install from market\n")
        print("""  📦 Installing: data-processor
  Fetching metadata... ✓
  Downloading data-processor-v1.2.0.zip... ✓ (2.4 MB)
  Verifying signature... ✓ (Author: @data-team, Trust Level: 4)
  Security scan... ✓ (Threat Level: TL0 - Trusted)
  Extracting... ✓
  Registering capabilities... ✓
  ✅ Successfully installed: data-processor v1.2.0""")
        
        print(f"\n{TerminalColors.OKGREEN}✓ Extension installed{TerminalColors.END}")
        
        self.actor.alex_says("Now let me also install an extension from Git.")
        
        print(f"\n{TerminalColors.OKCYAN}$ bos ext install https://github.com/org/ml-tools --ref v2.0.0{TerminalColors.END}")
        print("  # Install from Git repository\n")
        print("""  📦 Installing from Git: https://github.com/org/ml-tools
  Cloning repository... ✓
  Checking out v2.0.0... ✓
  Security scan... ✓ (TL1 - Low risk)
  Building extension... ✓
  ✅ Successfully installed: ml-tools v2.0.0""")
        
        self.actor.alex_says("Let me see what extensions are now installed.")
        
        print(f"\n{TerminalColors.OKCYAN}$ bos ext list{TerminalColors.END}")
        print("  # List installed extensions\n")
        print("""  📋 Installed Extensions (5)
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  ID                Version  Source      State      EU Cost  Capabilities
  data-processor    1.2.0    market      ● active   10.0     data-processing
  ml-tools          2.0.0    git         ○ installed 15.0   ml, inference
  web-scraper       1.0.5    git         ● active   8.0      scraping, harvest
  pdf-analyzer      0.9.8    federation  ● active   12.0     pdf, analysis
  git-tools         1.5.0    git         ○ paused   5.0      git, vcs

  Status: ●=active ○=installed/paused
  """)
    
    def demo_extension_signing(self):
        """Scene 3.5: Extension signing and publishing."""
        self.actor.scene("Extension Signing & Publishing", "PKI-based extension signing and market publishing", 4, 13)
        
        self.actor.alex_says("I want to publish my own extension. First, I need to generate signing keys.")
        
        print(f"\n{TerminalColors.OKCYAN}$ bos ext sign --generate-keys{TerminalColors.END}")
        print("  # Generate Ed25519 signing keypair\n")
        print("""  🔐 Extension Signing Key Generation
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  Generating Ed25519 keypair...
  ✓ Private key saved to: ~/.bos/keys/extension_signing_key.pem
  ✓ Public key saved to: ~/.bos/keys/extension_signing_key.pub
  ✓ Key ID: ext-key-alex-20260325-001

  ⚠️  Keep your private key secure! Never share it.""")
        
        print(f"\n{TerminalColors.OKGREEN}✓ Signing keys generated{TerminalColors.END}")
        
        self.actor.alex_says("Now I'll sign my extension package before publishing.")
        
        print(f"\n{TerminalColors.OKCYAN}$ bos ext sign ./my-extension-v1.0.0.zip --key ext-key-alex-20260325-001{TerminalColors.END}")
        print("  # Sign extension package\n")
        print("""  🔏 Signing Extension Package
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  Package: my-extension-v1.0.0.zip
  Key ID: ext-key-alex-20260325-001
  Algorithm: Ed25519

  Computing package hash (SHA-256)... ✓
  Creating signature... ✓
  Attaching signature to package... ✓

  ✅ Package signed successfully!
  ├─ Signature file: my-extension-v1.0.0.zip.sig
  ├─ Package hash: a3f7c9d2e8b1...
  └─ Timestamp: 2026-03-25T09:30:00Z""")
        
        print(f"\n{TerminalColors.OKGREEN}✓ Extension signed{TerminalColors.END}")
        
        self.actor.alex_says("Now I can publish the signed extension to the market.")
        
        print(f"\n{TerminalColors.OKCYAN}$ bos ext publish ./my-extension-v1.0.0.zip --market official{TerminalColors.END}")
        print("  # Publish to extension market\n")
        print("""  📤 Publishing Extension to Market
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  Market: official (https://market.bos.io)
  Package: my-extension-v1.0.0.zip (4.7 MB)

  Uploading package... ████████████████████ 100% ✓
  Verifying signature... ✓
  Security scanning... ✓ (TL0 - Trusted)
  Creating listing... ✓

  ✅ Extension published successfully!
  ├─ Extension ID: my-custom-extension
  ├─ Version: 1.0.0
  ├─ Author: @alex-prod
  ├─ Trust Level: 3 (Verified)
  └─ URL: https://market.bos.io/ext/my-custom-extension""")
        
        print(f"\n{TerminalColors.OKGREEN}✓ Extension published to market{TerminalColors.END}")
    
    def demo_task_execution(self):
        """Scene 5: Task execution."""
        self.actor.scene("Task Execution", "Submit and execute tasks with intent-driven orchestration", 5, 13)
        
        self.actor.alex_says("Now I'll submit a data analysis task using natural language intent.")
        
        print(f"\n{TerminalColors.OKCYAN}$ bos task submit --intent 'Analyze Q1 2026 sales data' --priority high{TerminalColors.END}")
        print("  # Submit task with intent\n")
        print("""  🎯 Task Submitted
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  Task ID: task-20260325-001
  Intent: Analyze Q1 2026 sales data
  Priority: HIGH
  Status: DISPATCHED

  🔍 Intent Analysis:
    ├─ Domain: D-Execution (Analysis)
    ├─ Required Capabilities: [data-processing, analysis]
    └─ Estimated EU Cost: 25.0 EU

  🤖 Agent Matching (TRK-013):
    ├─ data-processor (Reputation: 0.94) ✓
    └─ Selected: data-processor (highest match)

  📊 Task dispatched to Swarm Worker: worker-alex-003""")
        
        print(f"\n{TerminalColors.OKGREEN}✓ Task dispatched successfully{TerminalColors.END}")
        
        self.actor.alex_says("Let me check the Swarm status to see the workers.")
        
        print(f"\n{TerminalColors.OKCYAN}$ bos swarm radar{TerminalColors.END}")
        print("  # Show active Swarm workers\n")
        print("""  ⚡ Active Swarm Workers
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  Worker ID           State    EU Budget   Consumed   Caps
  ─────────────────────────────────────────────────────────────
  worker-alex-001     ACTIVE   100.0       23.5 (24%) data, etl
  worker-alex-002     ACTIVE   100.0       67.2 (67%) ml, inference
  worker-alex-003     BUSY     100.0       45.0 (45%) data-processing ⬅️
  worker-alex-004     ACTIVE   100.0       12.1 (12%) harvest, scrape
  """)
        
        self.actor.alex_says("The task completed. Let me check the results.")
        
        print(f"\n{TerminalColors.OKCYAN}$ bos task show task-20260325-001{TerminalColors.END}")
        print("  # View task results\n")
        print("""  📋 Task Details: task-20260325-001
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  Status: ✅ COMPLETED
  Duration: 42.3 seconds
  EU Consumed: 23.5 EU
  Quality Score: 0.94/1.0

  🔍 Key Findings:
    1. Revenue up 23% YoY, driven by Enterprise segment (+34%)
    2. Customer acquisition cost decreased 15%
    3. Churn rate at all-time low (2.3%)

  📄 Output Files:
    ├─ /reports/q1-2026-sales-analysis.pdf
    └─ /data/q1-2026-processed.csv""")
    
    def demo_federation(self):
        """Scene 6: Federation."""
        self.actor.scene("Federation Network", "P2P networking and cross-node discovery", 6, 13)
        
        self.actor.alex_says("Let me check the federation status to see connected peers.")
        
        print(f"\n{TerminalColors.OKCYAN}$ bos federation status{TerminalColors.END}")
        print("  # Check P2P federation status\n")
        print("""  🌐 Federation Status
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  Node ID: node-alex-prod-001
  Status: 🟢 ONLINE (Federating)

  Connected Peers: 4
  ┌──────────────────┬────────────────┬──────────┬────────────┐
  │ Node ID          │ Address        │ Latency  │ Reputation │
  ├──────────────────┼────────────────┼──────────┼────────────┤
  │ node-alpha-001   │ 192.168.1.10   │ 15.2ms   │ 0.95 ⭐     │
  │ node-beta-002    │ 192.168.1.11   │ 23.5ms   │ 0.87       │
  │ node-gamma-003   │ 192.168.1.12   │ 8.7ms    │ 0.92 ⭐     │
  │ node-delta-004   │ 10.0.0.5       │ 45.3ms   │ 0.76 ⚠️    │
  └──────────────────┴────────────────┴──────────┴────────────┘

  🛡️ Immunity Sync:
    ├─ Shared quarantine: 2 entries
    └─ Federation health score: 0.88""")
        
        self.actor.alex_says("I can discover extensions shared by other nodes in the federation.")
        
        print(f"\n{TerminalColors.OKCYAN}$ bos ext discover --min-reputation 0.8{TerminalColors.END}")
        print("  # Discover extensions from federation\n")
        print("""  🔍 Discovered Extensions from Federation
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  ID                  Name                    Version  Node            Reputation
  ─────────────────────────────────────────────────────────────────────────────────
  advanced-ml         Advanced ML Toolkit     3.2.0    node-alpha-001  0.95 ⭐
  federated-learning  Federated Learning      1.8.0    node-gamma-003  0.92 ⭐""")
        
        self.actor.alex_says("I found an interesting ML extension. Let me install it from the federation.")
        
        print(f"\n{TerminalColors.OKCYAN}$ bos ext install federation://node-alpha-001/advanced-ml{TerminalColors.END}")
        print("  # Install extension from federation node\n")
        print("""  📦 Installing from Federation
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  Source: federation://node-alpha-001/advanced-ml
  Target Node: node-alpha-001 (Reputation: 0.95 ⭐)

  Resolving extension... ✓
  Checking compatibility... ✓ (Compatible with B-OS v10.0.0)
  Downloading package (8.3 MB)... ████████████████ 100% ✓
  Verifying signature... ✓ (Author: @ml-labs, Trust Level: 4)
  Security scan... ✓ (TL1 - Low risk)
  Installing... ✓

  ✅ Successfully installed: advanced-ml v3.2.0
  ├─ Source: Federation (node-alpha-001)
  ├─ Capabilities: ml, deep-learning, gpu-acceleration
  ├─ EU Cost: 25.0 EU/hour
  └─ Status: ● Active""")
        
        print(f"\n{TerminalColors.OKGREEN}✓ Federation extension installed{TerminalColors.END}")
    
    def demo_federation_install(self):
        """Scene 7: Federation extension installation (placeholder for flow separation)."""
        # This scene's content is now integrated into demo_federation
        # Keeping as placeholder for scene numbering consistency
        pass
    
    def demo_economy(self):
        """Scene 8: Economy system."""
        self.actor.scene("Economy System", "EU energy units and AMM market", 8, 13)
        
        self.actor.alex_says("Let me check my Energy Unit (EU) balance.")
        
        print(f"\n{TerminalColors.OKCYAN}$ bos economy balance{TerminalColors.END}")
        print("  # Check EU balance\n")
        print("""  💰 Energy Unit (EU) Balance
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  Current Balance:    1,247.50 EU
  Total Earned:       3,450.00 EU
  Total Spent:        2,202.50 EU

  📊 Usage Breakdown (Last 24h):
    ├─ Task execution:     125.50 EU (45%)
    ├─ Knowledge storage:   67.25 EU (24%)
    ├─ Network federation:  45.00 EU (16%)
    └─ Extension hosting:   32.75 EU (12%)

  🍯 Nectar Market:
    ├─ Current Price: 0.0042 EU/N
    ├─ 24h Change:    +2.3% 📈
    └─ Your Nectar:   296,976 N (est. value: 1,247.50 EU)

  ⚡ EU Flow Rate: +12.5 EU/hour (positive)""")
        
        self.actor.alex_says("The AMM market shows the current exchange rate between EU and Nectar.")
        
        print(f"\n{TerminalColors.OKCYAN}$ bos economy market --json{TerminalColors.END}")
        print("  # View AMM market data\n")
        print("""  {
    \"amm\": {
      \"liquidity_pool\": {
        \"eu_locked\": 15420.50,
        \"nectar_locked\": 3671542.00
      },
      \"price\": 0.0042,
      \"price_24h_ago\": 0.0041,
      \"volume_24h\": 5230.00
    },
    \"reputation\": {
      \"node_alex_prod_001\": {
        \"score\": 0.94,
        \"rank\": \"GOLD\"
      }
    }
  }""")
    
    def demo_security(self):
        """Scene 9: Security and immunity."""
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
        """Scene 7.5: Handle high threat level extension installation."""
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
        """Scene 10: Knowledge and memory."""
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
        """Scene 11: Dashboard with multi-view demonstration."""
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
        """Scene 12: System maintenance."""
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
