#!/usr/bin/env python3
"""
---
Type: Demo
Status: ACTIVE
Version: 1.0.0
Owner: "@Prime"
Layer: L0
Domain: Demo
Summary: Full System Demo - Interactive role-play showcase of all B-OS features
Tags: [demo, showcase, interactive, roleplay]
---

B-OS 全功能演示脚本
====================

角色: 系统管理员 Alex
任务: 初始化、配置、监控和维护 B-OS 联邦节点
场景: 从零开始搭建一个完整的 B-OS 生产环境

使用方法:
  python3 demos/full_system_demo.py [--interactive]
"""

import argparse
import random
import sys
import time
from datetime import datetime
from typing import Callable

# 模拟数据生成器
class MockData:
    """生成逼真的模拟数据"""
    
    EXTENSIONS = [
        ("data-processor", "1.2.0", "Data Processing Suite", "market"),
        ("ml-inference", "2.1.0", "ML Model Inference Engine", "market"),
        ("web-scraper", "1.0.5", "Web Content Harvester", "git"),
        ("pdf-analyzer", "0.9.8", "PDF Document Analyzer", "federation"),
        ("git-tools", "1.5.0", "Git Repository Tools", "git"),
    ]
    
    FEDERATION_NODES = [
        ("node-alpha-001", "192.168.1.10", 15.2, 0.95),
        ("node-beta-002", "192.168.1.11", 23.5, 0.87),
        ("node-gamma-003", "192.168.1.12", 8.7, 0.92),
        ("node-delta-004", "10.0.0.5", 45.3, 0.76),
    ]
    
    TASKS = [
        ("Analyze quarterly sales data", "COMPLETED", 100),
        ("Train sentiment analysis model", "IN_PROGRESS", 65),
        ("Harvest tech news articles", "PENDING", 0),
        ("Process customer feedback PDFs", "COMPLETED", 100),
        ("Generate weekly report", "IN_PROGRESS", 30),
    ]


class TerminalColors:
    """终端颜色代码"""
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BOLD = '\033[1m'
    DIM = '\033[2m'
    END = '\033[0m'


def print_header(text: str) -> None:
    """打印章节标题"""
    print(f"\n{TerminalColors.HEADER}{'='*70}{TerminalColors.END}")
    print(f"{TerminalColors.HEADER} {text}{TerminalColors.END}")
    print(f"{TerminalColors.HEADER}{'='*70}{TerminalColors.END}\n")


def print_command(cmd: str, description: str = "") -> None:
    """打印命令"""
    print(f"{TerminalColors.CYAN}$ {cmd}{TerminalColors.END}")
    if description:
        print(f"{TerminalColors.DIM}  # {description}{TerminalColors.END}")


def print_output(text: str, delay: float = 0.01) -> None:
    """打印输出（带打字效果）"""
    for line in text.strip().split('\n'):
        print(f"  {line}")
        time.sleep(delay)


def print_success(text: str) -> None:
    """打印成功消息"""
    print(f"{TerminalColors.GREEN}✓ {text}{TerminalColors.END}")


def print_info(text: str) -> None:
    """打印信息"""
    print(f"{TerminalColors.BLUE}ℹ {text}{TerminalColors.END}")


def print_warning(text: str) -> None:
    """打印警告"""
    print(f"{TerminalColors.YELLOW}⚠ {text}{TerminalColors.END}")


def prompt_continue() -> None:
    """等待用户继续"""
    input(f"\n{TerminalColors.DIM}Press Enter to continue...{TerminalColors.END}")


class DemoActor:
    """演示角色 - 系统管理员 Alex"""
    
    def __init__(self, interactive: bool = True):
        self.interactive = interactive
        self.step = 0
        
    def scene(self, title: str, description: str) -> None:
        """场景开场"""
        self.step += 1
        print_header(f"STEP {self.step}: {title}")
        print(f"{TerminalColors.BOLD}Scene:{TerminalColors.END} {description}\n")
        time.sleep(0.5)
    
    def narrate(self, text: str) -> None:
        """旁白"""
        print(f"{TerminalColors.DIM}[Narrator] {text}{TerminalColors.END}\n")
        time.sleep(0.3)
    
    def alex_says(self, text: str) -> None:
        """Alex 说话"""
        print(f"{TerminalColors.YELLOW}[Alex]{TerminalColors.END} {text}\n")
        time.sleep(0.3)
    
    def system_response(self, text: str, delay: float = 0.01) -> None:
        """系统响应"""
        print_output(text, delay)
        print()
        
    def wait(self) -> None:
        """等待用户"""
        if self.interactive:
            prompt_continue()
        else:
            time.sleep(1)


class BOSDemo:
    """B-OS 完整演示"""
    
    def __init__(self, interactive: bool = True):
        self.actor = DemoActor(interactive)
        
    def run(self) -> None:
        """运行完整演示"""
        self.intro()
        self.demo_initialization()
        self.demo_system_status()
        self.demo_extension_management()
        self.demo_task_execution()
        self.demo_federation()
        self.demo_economy()
        self.demo_security()
        self.demo_knowledge()
        self.demo_dashboard()
        self.demo_maintenance()
        self.conclusion()
    
    def intro(self) -> None:
        """介绍"""
        print(f"""
{TerminalColors.CYAN}
╔══════════════════════════════════════════════════════════════════════╗
║                                                                      ║
║   🧠 SharedBrain B-OS v10.0.0 - Full System Demonstration           ║
║                                                                      ║
║   Role:     Alex (System Administrator)                             ║
║   Mission:  Deploy and manage a B-OS federated node                 ║
║   Setting:  Production environment setup                             ║
║                                                                      ║
╚══════════════════════════════════════════════════════════════════════╝
{TerminalColors.END}
        """)
        
        self.actor.narrate("Welcome to the B-OS comprehensive demonstration.")
        self.actor.narrate("Today we'll follow Alex, a system administrator, as she sets up and operates a B-OS node.")
        self.actor.wait()
    
    def demo_initialization(self) -> None:
        """演示: 系统初始化"""
        self.actor.scene("System Initialization", "Starting from scratch - initializing the B-OS workspace")
        
        self.actor.alex_says("I need to set up a new B-OS node. Let me start by checking the system requirements.")
        
        print_command("bos doctor", "Run system diagnostics")
        self.actor.system_response("""
🔍 B-OS System Doctor - Running 21-point diagnosis...
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

✓ Python version: 3.14.3 (supported)
✓ Dependencies: All 47 packages satisfied
✓ Directory structure: Valid (nucleus/, organs/, config/)
✓ Database: SQLite connection successful
✓ Network ports: 7420, 7421, 8080 available
✓ File permissions: Correct
✓ SOUL.md: Present and valid
✓ Z-Microkernel: Importable
✓ D-Domains: 17/17 domains accessible

🎉 System is healthy and ready for initialization!
        """)
        
        self.actor.wait()
        
        self.actor.alex_says("Great, the system is ready. Now let me initialize the workspace.")
        
        print_command("bos init --wizard", "Interactive initialization")
        self.actor.system_response("""
🌱 B-OS Initialization Wizard
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Step 1/4: Node Identity
├─ Node ID: node-alex-prod-001
├─ Display Name: Alex-Production-Node
└─ Location: us-east-1

Step 2/4: LLM Provider Configuration
├─ Provider: OpenAI
├─ Model: gpt-4o
└─ API Key: [ configured via environment ]

Step 3/4: Federation Settings
├─ Federation: Enabled
├─ Discovery: Automatic
└─ Bootstrap nodes: 3 configured

Step 4/4: System Health Check
├─ Daemon port: 7420 [available]
├─ MCP port: 7421 [available]
└─ Health port: 8080 [available]

✅ Initialization complete!

📋 Next steps:
   1. bos daemon start
   2. bos status
   3. bos dashboard
        """)
        
        print_success("Workspace initialized at ./.bos/")
        self.actor.wait()
        
        self.actor.alex_says("Now let's start the daemon.")
        
        print_command("bos daemon start --verbose", "Start the B-OS daemon")
        self.actor.system_response("""
🚀 Starting B-OS Daemon...
━━━━━━━━━━━━━━━━━━━━━━━━━━━

[2026-03-25 09:15:23] INFO: Loading Z-Microkernel substrate...
[2026-03-25 09:15:23] INFO: Initializing Z-Core constitution...
[2026-03-25 09:15:24] INFO: Loading 17 D-Domains...
[2026-03-25 09:15:25] INFO: D-Execution: Loaded (12 organs)
[2026-03-25 09:15:25] INFO: D-Memory: Loaded (8 organs)
[2026-03-25 09:15:25] INFO: D-Economy: Loaded (6 organs)
[2026-03-25 09:15:25] INFO: D-Gateway: Loaded (15 organs)
[2026-03-25 09:15:26] INFO: Starting MCP server on port 7421...
[2026-03-25 09:15:26] INFO: Starting HTTP API on port 7420...
[2026-03-25 09:15:26] INFO: Starting Health endpoint on port 8080...
[2026-03-25 09:15:27] INFO: Federation discovery active
[2026-03-25 09:15:27] INFO: 🧠 B-OS Daemon ready (PID: 42,951)

✅ Daemon started successfully!

📊 Status: bos status
🛑 Stop: bos daemon stop
📜 Logs: bos daemon logs --follow
        """)
        
        print_success("Daemon running on PID 42,951")
        self.actor.wait()
    
    def demo_system_status(self) -> None:
        """演示: 系统状态检查"""
        self.actor.scene("System Status Check", "Checking the overall system health")
        
        self.actor.alex_says("Let me check if everything is running correctly.")
        
        print_command("bos status", "Check system status (offline)")
        self.actor.system_response("""
══════════════════════════════════════════════════════════════════════
                     B-OS System Status
══════════════════════════════════════════════════════════════════════

Health:      ✅ HEALTHY (94.5/100)
Daemon:      ● ONLINE (PID: 42,951)
Domains:     17/17 configured  (organs/D-* dirs)
API Port:    ● 7420 (listening)
MCP Port:    ● 7421 (listening)
Health Port: ● 8080 (listening)
Connectivity:   ● ONLINE
Physical Shield: ● HARDENED (cgroups v2)
Federation:  ● ONLINE (3 peers connected)
Uptime:      00:05:32
Tests:       247 discovered  (run status: passing)

Organ Heatmap (Maturity & Health):
■ D-Execution (95%)   ■ D-Memory (92%)    ■ D-Economy (88%)
■ D-Gateway (90%)     ■ D-Immunity (94%)  ■ D-Genesis (87%)
▤ D-Governance (76%)  ■ D-Monitoring (91%) ■ D-Logos (82%)
■ D-Excretion (79%)   ■ D-Harvest (85%)   ■ D-KnowledgeInt (73%)
■ D-Voice (68%)       ■ D-Continuity (71%) ■ D-Extension (95%)
▤ D-Intelligence (65%) ■ D-Harness (81%)

Recent Alerts:     0 active
Active Workers:    12
Last Gate Review:  gate-2026-03-20.md
Evolution:         47 archetypes, 23 ADRs, 91.2% success rate

B-OS v10.0.0 │ 17/17 domains │ 247 tests discovered
  ⚡ ∃!Self: Self.name = 'SharedBrain' ∧ Self.type = DigitalLife
        """)
        
        print_success("System is healthy and fully operational")
        self.actor.wait()
    
    def demo_extension_management(self) -> None:
        """演示: 扩展管理"""
        self.actor.scene("Extension Management", "Installing and managing extensions from multiple sources")
        
        self.actor.alex_says("I need to install some extensions to enhance the system's capabilities.")
        
        # 搜索扩展
        print_command("bos ext search \"data processing\"", "Search for data processing extensions")
        self.actor.system_response("""
🔍 Market Search Results: 'data processing' (12 total)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

ID                    Name                      Version  Rating  Downloads
─────────────────────────────────────────────────────────────────────────
data-processor        Data Processing Suite     1.2.0    ★★★★★   1,247
ml-inference          ML Model Inference        2.1.0    ★★★★☆   892
pandas-tools          Pandas Utilities          1.0.3    ★★★★☆   634
data-validator        Data Validation Engine    0.9.5    ★★★☆☆   321
etl-pipeline          ETL Pipeline Builder      1.5.0    ★★★★☆   567

💡 Install with: bos ext install <id>
        """)
        
        self.actor.wait()
        
        # 安装扩展
        self.actor.alex_says("Let me install the data-processor extension from the market.")
        
        print_command("bos ext install data-processor", "Install from market")
        self.actor.system_response("""
📦 Installing: data-processor
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Fetching metadata... ✓
Downloading data-processor-v1.2.0.zip... ✓
Verifying signature... ✓ (Author: @data-team, Trust Level: 4)
Security scan... ✓ (Threat Level: TL0 - Trusted)
Extracting... ✓
Installing dependencies... ✓ (3 packages)
Activating... ✓

✅ Successfully installed: data-processor v1.2.0
   Source: market
   Location: config/extensions/data-processor
   State: active
   EU Cost: 10.0
   Capabilities: [data-processing, etl, validation]
        """)
        
        print_success("Extension installed and activated")
        self.actor.wait()
        
        # 从 Git 安装
        self.actor.alex_says("Now let me install an extension from a Git repository for development.")
        
        print_command("bos ext install https://github.com/org/ml-tools --ref v2.0.0", "Install from Git")
        self.actor.system_response("""
📦 Installing from Git: https://github.com/org/ml-tools
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Cloning repository... ✓
Checking out v2.0.0... ✓
Reading manifest... ✓
Security scan... ✓ (TL1 - Low risk)
Installing... ✓

✅ Successfully installed: ml-tools v2.0.0
   Source: git
   Location: config/extensions/git_sources/ml-tools
   State: installed (not activated)
   
💡 Activate with: bos ext activate ml-tools
        """)
        
        self.actor.wait()
        
        # 列出已安装扩展
        print_command("bos ext list", "List installed extensions")
        self.actor.system_response("""
📋 Installed Extensions (5)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

ID                Name                    Version  Source      State      EU Cost  Capabilities
data-processor    Data Processing Suite   1.2.0    market      ● active   10.0     data-processing, etl
ml-tools          ML Tools Collection     2.0.0    git         ○ installed 15.0     ml, inference
web-scraper       Web Content Harvester   1.0.5    git         ● active   8.0      scraping, harvest
pdf-analyzer      PDF Document Analyzer   0.9.8    federation  ● active   12.0     pdf, analysis
git-tools         Git Repository Tools    1.5.0    git         ○ paused   5.0      git, vcs

Total EU Budget: 50.0 EU
Active EU Usage: 30.0 EU (60%)
        """)
        
        print_success("5 extensions installed, 3 active")
        self.actor.wait()
    
    def demo_task_execution(self) -> None:
        """演示: 任务执行"""
        self.actor.scene("Task Execution", "Submitting and monitoring tasks")
        
        self.actor.alex_says("I need to analyze some quarterly sales data. Let me submit a task.")
        
        print_command('bos task submit --intent "Analyze Q1 2026 sales data and generate insights" --priority high', "Submit analysis task")
        self.actor.system_response("""
🎯 Task Submitted
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Task ID: task-20260325-001
Intent: Analyze Q1 2026 sales data and generate insights
Priority: HIGH
Status: DISPATCHED

🔍 Intent Analysis:
  ├─ Domain: D-Execution (Analysis)
  ├─ Required Capabilities: [data-processing, analysis, reporting]
  └─ Estimated EU Cost: 25.0 EU

🤖 Agent Matching (TRK-013):
  ├─ data-processor (Reputation: 0.94) ✓
  ├─ ml-inference (Reputation: 0.89) ✓
  └─ Selected: data-processor (highest match)

📊 Task dispatched to Swarm Worker: worker-alex-003
⏱️  Estimated completion: ~45 seconds

💡 Monitor with: bos task show task-20260325-001
        """)
        
        self.actor.wait()
        
        # 查看 Swarm 状态
        print_command("bos swarm radar", "Check active workers")
        self.actor.system_response("""
⚡ Active Swarm Workers
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Worker ID           State    EU Budget   Consumed   Caps
─────────────────────────────────────────────────────────────
worker-alex-001     ACTIVE   100.0       23.5 (24%) data, etl, validation
worker-alex-002     ACTIVE   100.0       67.2 (67%) ml, inference, training
worker-alex-003     BUSY     100.0       45.0 (45%) data-processing, analysis ⬅️
worker-alex-004     ACTIVE   100.0       12.1 (12%) harvest, scrape
worker-alex-005     IDLE     100.0        0.0 (0%)  general

Total Workers: 5
Active Tasks: 4
Cluster Health: 🟢 HEALTHY
        """)
        
        self.actor.wait()
        
        # 查看任务结果
        self.actor.alex_says("The task is complete. Let me check the results.")
        
        print_command("bos task show task-20260325-001", "Show task details")
        self.actor.system_response("""
📋 Task Details: task-20260325-001
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Status: ✅ COMPLETED
Duration: 42.3 seconds
EU Consumed: 23.5 EU
Quality Score: 0.94/1.0

📝 Input Intent:
  "Analyze Q1 2026 sales data and generate insights"

📊 Execution Summary:
  ├─ Data loaded: 15,432 records
  ├─ Processing steps: 7
  ├─ Visualizations generated: 4
  └─ Insights discovered: 12

🔍 Key Findings:
  1. Revenue up 23% YoY, driven by Enterprise segment (+34%)
  2. Customer acquisition cost decreased 15%
  3. Churn rate at all-time low (2.3%)
  4. Top performing region: APAC (+41%)

📄 Output Files:
  ├─ /reports/q1-2026-sales-analysis.pdf
  ├─ /reports/q1-2026-charts.png
  └─ /data/q1-2026-processed.csv

💾 Results stored in: bos://memory/task-results/task-20260325-001
        """)
        
        print_success("Task completed with high quality score (0.94)")
        self.actor.wait()
    
    def demo_federation(self) -> None:
        """演示: 联邦网络"""
        self.actor.scene("Federation Network", "Managing P2P connections and cross-node collaboration")
        
        self.actor.alex_says("Let me check the federation status to see our peer connections.")
        
        print_command("bos federation status", "Check federation status")
        self.actor.system_response("""
🌐 Federation Status
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Node ID: node-alex-prod-001
Status: 🟢 ONLINE (Federating)
Mode: AUTO_DISCOVERY

Connected Peers: 4
┌──────────────────┬────────────────┬──────────┬────────────┬────────────┐
│ Node ID          │ Address        │ Latency  │ Reputation │ Status     │
├──────────────────┼────────────────┼──────────┼────────────┼────────────┤
│ node-alpha-001   │ 192.168.1.10   │ 15.2ms   │ 0.95 ⭐     │ HEALTHY    │
│ node-beta-002    │ 192.168.1.11   │ 23.5ms   │ 0.87       │ HEALTHY    │
│ node-gamma-003   │ 192.168.1.12   │ 8.7ms    │ 0.92 ⭐     │ HEALTHY    │
│ node-delta-004   │ 10.0.0.5       │ 45.3ms   │ 0.76       │ DEGRADED   │
└──────────────────┴────────────────┴──────────┴────────────┴────────────┘

🛡️ Immunity Sync:
  ├─ Shared quarantine: 2 entries
  ├─ Last patch broadcast: 3 minutes ago
  └─ Federation health score: 0.88

📡 Recent Federation Events:
  [09:12:15] node-gamma-003 → Shared threat intelligence
  [09:10:42] node-alpha-001 → Broadcast patch: immunity-v2.3.1
  [09:08:23] Local → Acknowledged threat pattern from node-beta-002
        """)
        
        self.actor.wait()
        
        # 发现扩展
        self.actor.alex_says("Let me discover what extensions are available from the federation.")
        
        print_command("bos ext discover --min-reputation 0.8", "Discover extensions from peers")
        self.actor.system_response("""
🔍 Discovered Extensions from Federation
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

ID                  Name                    Version  Node            Reputation  EU Cost
─────────────────────────────────────────────────────────────────────────────────────────
advanced-ml         Advanced ML Toolkit     3.2.0    node-alpha-001  0.95 ⭐      25.0
federated-learning  Federated Learning      1.8.0    node-gamma-003  0.92 ⭐      30.0
distributed-db      Distributed DB Conn     2.0.1    node-alpha-001  0.95 ⭐      18.0
security-scanner    Security Scanner        1.5.0    node-beta-002   0.87        15.0

💡 Install with: bos ext install federation://<node>/<extension-id>
        """)
        
        self.actor.wait()
        
        # 联邦愈合
        self.actor.alex_says("Node delta seems degraded. Let me check if healing is needed.")
        
        print_command("bos heal status", "Check healing status")
        self.actor.system_response("""
🩹 Federation Healing Status
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Active Healing Pulses: 1

Target: node-delta-004 (10.0.0.5)
├─ Issue: High latency (45.3ms), packet loss 3%
├─ Diagnosis: Network congestion, not critical
├─ Recommended Action: Monitor, auto-reroute traffic
└─ Healing pulse sent: 2 minutes ago

📊 Healing Statistics (Last 24h):
  ├─ Auto-detected issues: 12
  ├─ Successfully healed: 11 (92%)
  ├─ Required manual intervention: 1
  └─ Average healing time: 4.2 minutes

🛡️ Immunity Status:
  ├─ Known failure patterns: 47
  ├─ Auto-patches applied: 23
  └─ Cross-node immunization: Active
        """)
        
        print_success("Federation network healthy, 4 peers connected")
        self.actor.wait()
    
    def demo_economy(self) -> None:
        """演示: 经济系统"""
        self.actor.scene("Economy System", "Managing EU (Energy Unit) economy")
        
        self.actor.alex_says("Let me check the economic status of the node.")
        
        print_command("bos economy balance", "Check EU balance")
        self.actor.system_response("""
💰 Energy Unit (EU) Balance
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Current Balance:    1,247.50 EU
Total Earned:       3,450.00 EU
Total Spent:        2,202.50 EU

📊 Usage Breakdown (Last 24h):
  ├─ Task execution:     125.50 EU (45%)
  ├─ Knowledge storage:   67.25 EU (24%)
  ├─ Network federation:  45.00 EU (16%)
  ├─ Extension hosting:   32.75 EU (12%)
  └─ Security scanning:    8.50 EU (3%)

🍯 Nectar Market:
  ├─ Current Price: 0.0042 EU/N
  ├─ 24h Change:    +2.3% 📈
  ├─ Market Cap:    45,230 N
  └─ Your Nectar:   296,976 N (est. value: 1,247.50 EU)

⚡ EU Flow Rate: +12.5 EU/hour (positive)
        """)
        
        self.actor.wait()
        
        print_command("bos economy market --json", "Check AMM market status")
        self.actor.system_response("""
{
  "status": "active",
  "amm": {
    "liquidity_pool": {
      "eu_locked": 15420.50,
      "nectar_locked": 3671542.00
    },
    "price": 0.0042,
    "price_24h_ago": 0.0041,
    "volume_24h": 5230.00,
    "fees_collected_24h": 15.69
  },
  "reputation": {
    "node_alex_prod_001": {
      "score": 0.94,
      "rank": "GOLD",
      "tasks_completed": 1247,
      "success_rate": 0.98
    }
  }
}
        """)
        
        print_success("Economy healthy, positive EU flow (+12.5 EU/h)")
        self.actor.wait()
    
    def demo_security(self) -> None:
        """演示: 安全系统"""
        self.actor.scene("Security & Immunity", "Security monitoring and threat response")
        
        self.actor.alex_says("Security is critical. Let me check the immunity status.")
        
        print_command("bos immunity status", "Check immunity status")
        self.actor.system_response("""
🛡️ Immunity System Status
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Overall Threat Level: 🟢 TL1 (Low)
Safe Mode: ○ Inactive
System Shield: ● HARDENED (cgroups v2)

Quarantine Status:
  ├─ Active quarantines: 2
  ├─ Auto-released (24h): 1
  └─ Pending review: 0

🔍 Quarantined Agents:
┌──────────────────┬────────────────────────┬──────────┬─────────────────┐
│ Agent ID         │ Reason                 │ Duration │ Action          │
├──────────────────┼────────────────────────┼──────────┼─────────────────┤
│ agent-temp-073   │ High memory usage (>90%)│ 12m      │ Auto-release    │
│ worker-test-002  │ Failed health checks   │ 45m      │ Manual review ⭐ │
└──────────────────┴────────────────────────┴──────────┴─────────────────┘

🛠️ Recent Security Events:
  [09:14:32] ⚠️  Auto-quarantine: agent-temp-073 (memory)
  [09:10:15] ✅ Released: agent-temp-071 (resolved)
  [09:05:00] 🛡️ Federation sync: Received 3 new threat patterns
  [08:45:23] ✅ Security scan: No vulnerabilities detected

📈 Security Metrics (7d):
  ├─ Threats blocked: 23
  ├─ False positives: 2 (8%)
  ├─ Average response time: 1.2s
  └─ Federation immunization: Active (4 peers)
        """)
        
        self.actor.wait()
        
        # 威胁响应
        self.actor.alex_says("I see there's a worker pending manual review. Let me investigate.")
        
        print_command("bos immunity quarantine show worker-test-002", "Show quarantine details")
        self.actor.system_response("""
🔍 Quarantine Details: worker-test-002
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Quarantined: 45 minutes ago
Reason: Failed 3 consecutive health checks
Severity: MEDIUM

📊 Health Check History:
  ├─ [09:00:00] ❌ Failed - Heartbeat timeout (5.2s)
  ├─ [08:59:00] ❌ Failed - Heartbeat timeout (4.8s)
  ├─ [08:58:00] ❌ Failed - Memory usage critical (94%)
  └─ [08:57:00] ✅ Passed

🔍 Root Cause Analysis:
  ├─ Likely cause: Memory leak in extension 'ml-inference'
  ├─ Pattern match: Known issue #ML-2026-031
  └─ Recommendation: Restart worker, update extension

💡 Actions:
  [1] Release and restart worker
  [2] Keep quarantined for further investigation
  [3] Terminate and replace worker
        """)
        
        self.actor.alex_says("I see it's a known issue. Let me release and restart the worker.")
        
        print_command("bos immunity quarantine release worker-test-002 --restart", "Release and restart")
        self.actor.system_response("""
✅ Worker Released and Restarted
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Worker: worker-test-002
Action: Released from quarantine + restarted
Status: 🟢 HEALTHY (new PID: 43,102)

📋 Follow-up Actions:
  ├─ Extension 'ml-inference' flagged for update
  ├─ Memory monitoring increased to 30s intervals
  └─ Auto-restart policy: Enabled for this worker

⏰ Next health check: 30 seconds
        """)
        
        print_success("Security threat resolved, worker healthy")
        self.actor.wait()
    
    def demo_knowledge(self) -> None:
        """演示: 知识管理"""
        self.actor.scene("Knowledge Management", "Working with the FactGraph knowledge base")
        
        self.actor.alex_says("Let me query the knowledge base for some insights.")
        
        print_command('bos memory query "Q1 2026 sales performance"', "Query knowledge graph")
        self.actor.system_response("""
🔍 Knowledge Graph Query Results
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Query: "Q1 2026 sales performance"
Entities found: 5 | Relationships: 12 | Facts: 23

📊 Knowledge Subgraph:

[Entity: Q1_2026_Report]
  ├─ rdf_type: FinancialReport
  ├─ dct_title: "Q1 2026 Sales Analysis"
  ├─ bos_revenue: "$4.2M"
  ├─ bos_growth: "+23%"
  └─ dct_source: task-20260325-001

[Entity: Enterprise_Segment]
  ├─ rdf_type: MarketSegment
  ├─ bos_contribution: "68%"
  ├─ bos_growth: "+34%"
  └─ related_to: Q1_2026_Report

[Entity: APAC_Region]
  ├─ rdf_type: GeographicRegion
  ├─ bos_performance: "Best performing"
  ├─ bos_growth: "+41%"
  └─ contains: [Singapore, Tokyo, Sydney]

🔗 Relationships:
  Q1_2026_Report → dct_hasPart → Enterprise_Segment
  Q1_2026_Report → dct_coverage → APAC_Region
  Enterprise_Segment → bos_driver → APAC_Region

📈 Knowledge Quality Score: 0.94
        """)
        
        self.actor.wait()
        
        # 知识采集
        self.actor.alex_says("Let me set up automated knowledge harvesting from tech news.")
        
        print_command("bos harvest schedule --source https://techcrunch.com --interval 6h --tags tech,ai", "Schedule harvesting")
        self.actor.system_response("""
🌾 Harvest Schedule Created
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Schedule ID: harvest-20260325-001
Status: ✅ ACTIVE

Source: https://techcrunch.com
├─ Type: RSS Feed
├─ Interval: Every 6 hours
├─ Tags: [tech, ai]
├─ Quality threshold: 0.6
└─ Max articles per run: 50

📊 Processing Pipeline:
  Fetch → Extract → Transform → Validate → Store

💾 Storage:
  ├─ Raw content: data/harvest/raw/
  ├─ Processed: bos://memory/knowledge/
  └─ Triples: FactGraph (auto-sync)

⏰ Next run: 15:00:00 (in 5h 42m)
        """)
        
        print_success("Knowledge harvesting scheduled")
        self.actor.wait()
    
    def demo_dashboard(self) -> None:
        """演示: Dashboard"""
        self.actor.scene("Dashboard v2.0", "Real-time monitoring with 6 views")
        
        self.actor.alex_says("Now let me launch the Dashboard for real-time monitoring.")
        
        print_command("bos dashboard --view overview", "Launch Dashboard v2.0")
        self.actor.system_response("""
🖥️  B-OS Dashboard v2.0 - Launched
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Views: [OVERVIEW] extensions federation economy security evolution

┌─────────────────────────────────────────────────────────────────────┐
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
└─────────────────────────────────────────────────────────────────────┘

[1-6: Switch views]  [n/p: Next/Prev]  [q: Quit]
        """)
        
        self.actor.narrate("Alex switches to the Extensions view...")
        
        print_command("[Press '2']", "Switch to Extensions view")
        self.actor.system_response("""
┌─────────────────────────────────────────────────────────────────────┐
│  🧠 B-OS Dashboard v2.0  │  Views: overview [EXTENSIONS] fed ...   │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  INSTALLED EXTENSIONS (5)                                           │
│  ┌─────────────────┬─────────────────────┬──────────┬────────┐     │
│  │ ID              │ Name                │ Version  │ State  │     │
│  ├─────────────────┼─────────────────────┼──────────┼────────┤     │
│  │ data-processor  │ Data Processing     │ 1.2.0    │ active │     │
│  │ ml-tools        │ ML Tools Collection │ 2.0.0    │ active │     │
│  │ web-scraper     │ Web Scraper         │ 1.0.5    │ active │     │
│  │ pdf-analyzer    │ PDF Analyzer        │ 0.9.8    │ active │     │
│  │ git-tools       │ Git Tools           │ 1.5.0    │ paused │     │
│  └─────────────────┴─────────────────────┴──────────┴────────┘     │
│                                                                     │
│  EXTENSION SOURCES        QUICK HELP                               │
│  ├─ Market    1,247       bos ext list                             │
│  ├─ Git          23       bos ext install <id>                     │
│  ├─ Federation    8       bos ext update all                       │
│  └─ Local         5       bos ext remove <id>                      │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
        """)
        
        self.actor.narrate("Alex switches to the Federation view...")
        
        print_command("[Press '3']", "Switch to Federation view")
        self.actor.system_response("""
┌─────────────────────────────────────────────────────────────────────┐
│  🧠 B-OS Dashboard v2.0  │  Views: overview ext [FEDERATION] ...   │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  PEER NODES (4)                                                     │
│  ┌────────────────┬────────────────┬─────────┬────────────┐        │
│  │ Node ID        │ Address        │ Latency │ Reputation │        │
│  ├────────────────┼────────────────┼─────────┼────────────┤        │
│  │ 🌐 node-alpha  │ 192.168.1.10   │ 15.2ms  │ 0.95 ⭐    │        │
│  │ 🌐 node-beta   │ 192.168.1.11   │ 23.5ms  │ 0.87       │        │
│  │ 🌐 node-gamma  │ 192.168.1.12   │ 8.7ms   │ 0.92 ⭐    │        │
│  │ 🌐 node-delta  │ 10.0.0.5       │ 45.3ms  │ 0.76 ⚠️    │        │
│  └────────────────┴────────────────┴─────────┴────────────┘        │
│                                                                     │
│  FEDERATION STATS                                                   │
│  ├─ Status: ● ONLINE                                                │
│  ├─ Connected Nodes: 4                                              │
│  ├─ Node ID: node-alex-prod-001                                     │
│  ├─ Immunity Sync: Active (shared 47 patterns)                      │
│  └─ Last Broadcast: 3 minutes ago                                   │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
        """)
        
        self.actor.narrate("Alex presses 'q' to exit the dashboard...")
        print_command("[Press 'q']", "Quit dashboard")
        print_success("Dashboard closed")
        self.actor.wait()
    
    def demo_maintenance(self) -> None:
        """演示: 系统维护"""
        self.actor.scene("System Maintenance", "Routine maintenance and updates")
        
        self.actor.alex_says("It's time for routine maintenance. Let me check for updates.")
        
        print_command("bos ext update --dry-run", "Check for extension updates")
        self.actor.system_response("""
📦 Extension Update Check
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Scanning 5 installed extensions...

┌──────────────────┬─────────┬─────────┬────────┬─────────────────────┐
│ Extension        │ Current │ Latest  │ Action │ Notes               │
├──────────────────┼─────────┼─────────┼────────┼─────────────────────┤
│ data-processor   │ 1.2.0   │ 1.2.0   │ None   │ Up to date          │
│ ml-tools         │ 2.0.0   │ 2.1.0   │ UPDATE │ Bug fixes, perf +15%│
│ web-scraper      │ 1.0.5   │ 1.0.6   │ UPDATE │ Security patch      │
│ pdf-analyzer     │ 0.9.8   │ 1.0.0   │ UPDATE │ Major release       │
│ git-tools        │ 1.5.0   │ 1.5.0   │ None   │ Up to date          │
└──────────────────┴─────────┴─────────┴────────┴─────────────────────┘

Updates available: 3
Estimated downtime: 45 seconds
Total download size: 12.4 MB
        """)
        
        self.actor.alex_says("Let me apply the updates.")
        
        print_command("bos ext update all", "Update all extensions")
        self.actor.system_response("""
📦 Updating Extensions
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Updating ml-tools: 2.0.0 → 2.1.0
  ├─ Downloading... ✓ (4.2 MB)
  ├─ Verifying signature... ✓
  ├─ Security scan... ✓ (TL0)
  ├─ Backing up current version... ✓
  ├─ Installing... ✓
  └─ Restarting... ✓

Updating web-scraper: 1.0.5 → 1.0.6
  ├─ Downloading... ✓ (1.1 MB)
  ├─ Security scan... ✓ (TL0)
  ├─ Installing... ✓
  └─ Restarting... ✓

Updating pdf-analyzer: 0.9.8 → 1.0.0
  ├─ Downloading... ✓ (7.1 MB)
  ├─ Security scan... ✓ (TL1)
  ├─ Migration required... ✓
  ├─ Installing... ✓
  └─ Restarting... ✓

✅ All updates completed successfully!
Updated: 3 | Failed: 0 | Skipped: 2

📋 Updated Extensions:
  ├─ ml-tools: Performance improved by 15%
  ├─ web-scraper: Security vulnerabilities patched
  └─ pdf-analyzer: New features available (see changelog)
        """)
        
        print_success("3 extensions updated successfully")
        self.actor.wait()
        
        # 备份
        self.actor.alex_says("Now let me create a backup of the system state.")
        
        print_command("bos memory backup --full", "Create full system backup")
        self.actor.system_response("""
💾 System Backup
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Backup Type: FULL
Timestamp: 2026-03-25T10:30:00Z
Backup ID: backup-20260325-103000

Components:
  ✓ D-Memory: FactGraph (2.3 GB, 1,247,832 triples)
  ✓ D-Economy: EU ledger (124 KB)
  ✓ D-Governance: Approval history (456 KB)
  ✓ D-Extension: Installed extensions manifest (12 KB)
  ✓ Configuration: config/ (234 KB)
  ✓ Logs: Last 30 days (1.1 GB)

Compression: zstd (67% reduction)
Encryption: AES-256-GCM
Backup Size: 1.2 GB
Storage: bos://memory/backups/backup-20260325-103000/
Retention: 30 days

✅ Backup completed in 23.5 seconds
        """)
        
        print_success("System backup completed (1.2 GB)")
        self.actor.wait()
    
    def conclusion(self) -> None:
        """结论"""
        print_header("DEMONSTRATION COMPLETE")
        
        print(f"""
{TerminalColors.GREEN}
╔══════════════════════════════════════════════════════════════════════╗
║                                                                      ║
║   🎉 B-OS Full System Demonstration Complete!                       ║
║                                                                      ║
║   Role: Alex (System Administrator)                                 ║
║   Duration: Full operational cycle                                  ║
║   Features Demonstrated: 10 major areas                             ║
║                                                                      ║
╚══════════════════════════════════════════════════════════════════════╝
{TerminalColors.END}

{TerminalColors.BOLD}Summary of Actions Performed:{TerminalColors.END}

  ✅ System Initialization
     └─ Initialized workspace, started daemon, verified health

  ✅ Extension Management
     └─ Installed 5 extensions (market + git + federation)

  ✅ Task Execution
     └─ Submitted analysis task, monitored swarm, retrieved results

  ✅ Federation Network
     └─ Connected to 4 peers, discovered extensions, healed degraded node

  ✅ Economy System
     └─ Monitored EU balance (1,247.50 EU), checked AMM market

  ✅ Security & Immunity
     └─ Resolved quarantine, maintained TL1 threat level

  ✅ Knowledge Management
     └─ Queried FactGraph, scheduled automated harvesting

  ✅ Dashboard v2.0
     └─ Monitored all 6 views (overview, extensions, federation, economy, security, evolution)

  ✅ System Maintenance
     └─ Updated 3 extensions, created full backup (1.2 GB)

{TerminalColors.CYAN}
📚 Key Takeaways:
  • B-OS is a comprehensive distributed operating system
  • All operations available via intuitive CLI
  • Dashboard v2.0 provides real-time visibility into all subsystems
  • Extension Framework enables easy customization
  • Federation enables secure cross-node collaboration
  • Self-healing and immunity reduce operational overhead

🚀 Next Steps:
  • Explore: bos learn --interactive
  • Documentation: docs/00-overview/product-architecture-overview.md
  • Community: https://github.com/starlink-awaken/SharedBrain
{TerminalColors.END}
        """)


def main():
    parser = argparse.ArgumentParser(description="B-OS Full System Demonstration")
    parser.add_argument("--interactive", "-i", action="store_true", 
                       help="Interactive mode (pause between scenes)")
    parser.add_argument("--fast", "-f", action="store_true",
                       help="Fast mode (no delays)")
    args = parser.parse_args()
    
    interactive = args.interactive and not args.fast
    
    try:
        demo = BOSDemo(interactive=interactive)
        demo.run()
    except KeyboardInterrupt:
        print(f"\n\n{TerminalColors.YELLOW}Demo interrupted by user{TerminalColors.END}")
        sys.exit(0)


if __name__ == "__main__":
    main()
