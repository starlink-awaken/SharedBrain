---
Type: Document
Status: ACTIVE
Authority: docs/archive/legacy_20260428/demos/AGENTS.md
---
# SharedBrain B-OS - 功能演示指南

> 角色：Alex（系统管理员）  
> 场景：从零开始搭建 B-OS 生产环境  
> 目标：展示所有核心功能和场景

---

## 快速开始演示

```bash
# 运行完整演示（非交互式，快速）
python3 docs/archive/legacy_20260428/demos/full_system_demo.py --fast

# 交互式演示（每步暂停）
python3 docs/archive/legacy_20260428/demos/full_system_demo.py --interactive
```

---

## 演示场景概览

### 🎬 10 大演示场景

| 场景 | 功能域 | 展示命令 | 核心特性 |
|------|--------|----------|----------|
| **1. 系统初始化** | Core | `bos doctor`, `bos init`, `bos daemon start` | 21点诊断、向导初始化、守护进程 |
| **2. 系统状态** | Monitoring | `bos status` | 离线健康检查、域热力图 |
| **3. 扩展管理** | Extension | `bos ext search/install/list` | 市场/Git安装、列表管理 |
| **4. 扩展签名** | Extension | `bos ext sign`, `bos ext publish` | PKI签名、市场发布 |
| **5. 任务执行** | Execution | `bos task submit`, `bos swarm radar` | 意图驱动、Swarm编排 |
| **6. 联邦网络** | Federation | `bos federation status`, `bos ext discover` | P2P发现、声誉系统 |
| **7. 联邦安装** | Extension | `bos ext install federation://` | 跨节点扩展安装 |
| **8. 经济系统** | Economy | `bos economy balance/market` | EU账本、AMM市场 |
| **9. 安全免疫** | Immunity | `bos immunity status/quarantine` | TL0-TL5、自动隔离 |
| **10. 高威胁处理** | Security | `bos ext install` (TL3+) | 沙箱安装、自动限制 |
| **11. 知识管理** | Memory | `bos memory query`, `bos harvest` | FactGraph、自动采集 |
| **12. 监控面板** | Dashboard | `bos dashboard` | 6视图实时监控 |
| **13. 系统维护** | Maintenance | `bos ext update`, `bos memory backup` | 更新、备份 |

---

## 详细演示脚本

### 场景 1: 系统初始化 ⭐

```bash
# 检查系统健康
$ bos doctor
🔍 B-OS System Doctor - Running 21-point diagnosis...
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
✓ Python version: 3.14.3 (supported)
✓ Dependencies: All 47 packages satisfied
✓ Directory structure: Valid (nucleus/, organs/, config/)
✓ Database: SQLite connection successful
✓ Network ports: 7420, 7421, 8080 available
🎉 System is healthy and ready for initialization!

# 初始化工作区
$ bos init --wizard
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

✅ Initialization complete!

# 启动守护进程
$ bos daemon start --verbose
🚀 Starting B-OS Daemon...
[2026-03-25 09:15:23] INFO: Loading Z-Microkernel substrate...
[2026-03-25 09:15:25] INFO: Loading 17 D-Domains...
[2026-03-25 09:15:27] INFO: 🧠 B-OS Daemon ready (PID: 42,951)
```

---

### 场景 2: 系统状态监控

```bash
# 检查系统状态（离线）
$ bos status
══════════════════════════════════════════════════════════════════════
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
...
```

---

### 场景 3: 扩展框架演示 ⭐⭐⭐

```bash
# 搜索扩展
$ bos ext search "data processing"
🔍 Market Search Results: 'data processing' (12 total)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

ID                    Name                      Version  Rating  Downloads
─────────────────────────────────────────────────────────────────────────
data-processor        Data Processing Suite     1.2.0    ★★★★★   1,247
ml-inference          ML Model Inference        2.1.0    ★★★★☆   892
pandas-tools          Pandas Utilities          1.0.3    ★★★★☆   634

# 从市场安装
$ bos ext install data-processor
📦 Installing: data-processor
Fetching metadata... ✓
Downloading data-processor-v1.2.0.zip... ✓
Verifying signature... ✓ (Author: @data-team, Trust Level: 4)
Security scan... ✓ (Threat Level: TL0 - Trusted)
Extracting... ✓
✅ Successfully installed: data-processor v1.2.0

# 从 Git 安装
$ bos ext install https://github.com/org/ml-tools --ref v2.0.0
📦 Installing from Git: https://github.com/org/ml-tools
Cloning repository... ✓
Checking out v2.0.0... ✓
Security scan... ✓ (TL1 - Low risk)
✅ Successfully installed: ml-tools v2.0.0

# 列出已安装扩展
$ bos ext list
📋 Installed Extensions (5)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

ID                Version  Source      State      EU Cost  Capabilities
data-processor    1.2.0    market      ● active   10.0     data-processing
ml-tools          2.0.0    git         ○ installed 15.0   ml, inference
web-scraper       1.0.5    git         ● active   8.0      scraping, harvest
pdf-analyzer      0.9.8    federation  ● active   12.0     pdf, analysis
git-tools         1.5.0    git         ○ paused   5.0      git, vcs
```

---

### 场景 4: 任务执行与编排

```bash
# 提交任务
$ bos task submit --intent "Analyze Q1 2026 sales data" --priority high
🎯 Task Submitted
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

📊 Task dispatched to Swarm Worker: worker-alex-003

# 查看 Swarm 状态
$ bos swarm radar
⚡ Active Swarm Workers
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Worker ID           State    EU Budget   Consumed   Caps
─────────────────────────────────────────────────────────────
worker-alex-001     ACTIVE   100.0       23.5 (24%) data, etl
worker-alex-002     ACTIVE   100.0       67.2 (67%) ml, inference
worker-alex-003     BUSY     100.0       45.0 (45%) data-processing ⬅️
worker-alex-004     ACTIVE   100.0       12.1 (12%) harvest, scrape

# 查看任务结果
$ bos task show task-20260325-001
📋 Task Details: task-20260325-001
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
  └─ /data/q1-2026-processed.csv
```

---

### 场景 5: 联邦网络

```bash
# 检查联邦状态
$ bos federation status
🌐 Federation Status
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
  └─ Federation health score: 0.88

# 从联邦发现扩展
$ bos ext discover --min-reputation 0.8
🔍 Discovered Extensions from Federation
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

ID                  Name                    Version  Node            Reputation
─────────────────────────────────────────────────────────────────────────────────
advanced-ml         Advanced ML Toolkit     3.2.0    node-alpha-001  0.95 ⭐
federated-learning  Federated Learning      1.8.0    node-gamma-003  0.92 ⭐

# 从特定节点安装
$ bos ext install federation://node-alpha-001/advanced-ml
📦 Installing from federation: node-alpha-001/advanced-ml
Downloading... ✓
Verifying... ✓
✅ Successfully installed: advanced-ml v3.2.0
```

---

### 场景 6: 经济系统

```bash
# 检查 EU 余额
$ bos economy balance
💰 Energy Unit (EU) Balance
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

⚡ EU Flow Rate: +12.5 EU/hour (positive)

# 检查 AMM 市场
$ bos economy market --json
{
  "amm": {
    "liquidity_pool": {
      "eu_locked": 15420.50,
      "nectar_locked": 3671542.00
    },
    "price": 0.0042,
    "price_24h_ago": 0.0041,
    "volume_24h": 5230.00
  },
  "reputation": {
    "node_alex_prod_001": {
      "score": 0.94,
      "rank": "GOLD"
    }
  }
}
```

---

### 场景 7: 安全与免疫

```bash
# 检查免疫状态
$ bos immunity status
🛡️ Immunity System Status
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
└──────────────────┴────────────────────────┴──────────┘

# 查看隔离详情
$ bos immunity quarantine show worker-test-002
🔍 Quarantine Details: worker-test-002
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Reason: Failed 3 consecutive health checks
Severity: MEDIUM

📊 Health Check History:
  ├─ [09:00:00] ❌ Failed - Heartbeat timeout (5.2s)
  ├─ [08:59:00] ❌ Failed - Heartbeat timeout (4.8s)
  └─ [08:58:00] ❌ Failed - Memory usage critical (94%)

🔍 Root Cause Analysis:
  ├─ Likely cause: Memory leak in extension 'ml-inference'
  └─ Recommendation: Restart worker, update extension

# 释放并重启
$ bos immunity quarantine release worker-test-002 --restart
✅ Worker Released and Restarted
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Worker: worker-test-002
Status: 🟢 HEALTHY (new PID: 43,102)
```

---

### 场景 8: 知识管理

```bash
# 查询知识图谱
$ bos memory query "Q1 2026 sales performance"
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
  └─ bos_growth: "+34%"

🔗 Relationships:
  Q1_2026_Report → dct_hasPart → Enterprise_Segment
  Enterprise_Segment → bos_driver → APAC_Region

# 设置知识采集
$ bos harvest schedule --source https://techcrunch.com --interval 6h
🌾 Harvest Schedule Created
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

⏰ Next run: 15:00:00 (in 5h 42m)
```

---

### 场景 9: Dashboard v2.0 ⭐⭐⭐

```bash
# 启动 Dashboard
$ bos dashboard --view overview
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
```

**Dashboard 快捷键:**
- `1` - Overview (系统概览)
- `2` - Extensions (扩展管理)
- `3` - Federation (联邦网络)
- `4` - Economy (经济系统)
- `5` - Security (安全免疫)
- `6` - Evolution (进化指标)
- `n/p` - 下/上一视图
- `q` - 退出

---

### 场景 10: 系统维护

```bash
# 检查更新
$ bos ext update --dry-run
📦 Extension Update Check
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

┌──────────────────┬─────────┬─────────┬────────┐
│ Extension        │ Current │ Latest  │ Action │
├──────────────────┼─────────┼─────────┼────────┤
│ data-processor   │ 1.2.0   │ 1.2.0   │ None   │
│ ml-tools         │ 2.0.0   │ 2.1.0   │ UPDATE │
│ web-scraper      │ 1.0.5   │ 1.0.6   │ UPDATE │
└──────────────────┴─────────┴─────────┴────────┘

Updates available: 2

# 应用更新
$ bos ext update all
📦 Updating Extensions
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Updating ml-tools: 2.0.0 → 2.1.0
  ├─ Downloading... ✓ (4.2 MB)
  ├─ Verifying signature... ✓
  ├─ Security scan... ✓ (TL0)
  └─ Restarting... ✓

✅ All updates completed successfully!

# 创建备份
$ bos memory backup --full
💾 System Backup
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

✅ Backup completed in 23.5 seconds
```

---

## 演示总结

### 展示的功能统计

| 类别 | 场景 | 亮点 |
|------|------|------|
| **初始化与核心** | 1-2 | Doctor 21点诊断、向导初始化、守护进程 |
| **扩展管理** | 3-4, 7 | 市场/Git/联邦三源安装、PKI签名、市场发布 |
| **任务执行** | 5 | 意图驱动、Agent匹配、Swarm编排 |
| **联邦网络** | 6-7 | P2P发现、声誉系统、跨节点扩展共享 |
| **经济系统** | 8 | EU账本、AMM市场、声誉评分 |
| **安全免疫** | 9-10 | TL0-TL5威胁等级、沙箱隔离、自动限制 |
| **知识管理** | 11 | FactGraph查询、自动采集、管道处理 |
| **监控面板** | 12 | 6视图Dashboard、实时刷新、键盘导航 |
| **系统维护** | 13 | 增量更新、全量备份、加密存储 |

### 演示亮点

1. **Extension Framework** - 支持市场、Git、联邦三种安装源
2. **Dashboard v2.0** - 6视图统一监控中心
3. **Federation** - P2P网络自动发现与信誉系统
4. **Immunity** - 自动隔离与跨节点免疫同步
5. **Economy** - EU能量单位与AMM自动做市

---

## 运行演示

```bash
# 完整演示（自动播放）
python3 docs/archive/legacy_20260428/demos/full_system_demo.py --fast

# 交互式演示（每步暂停）
python3 docs/archive/legacy_20260428/demos/full_system_demo.py --interactive

# 列出所有场景
python3 docs/archive/legacy_20260428/demos/full_system_demo.py --list-scenes

# 从特定场景开始
python3 docs/archive/legacy_20260428/demos/full_system_demo.py --skip-to security

# 运行单个场景
python3 docs/archive/legacy_20260428/demos/full_system_demo.py --scene 4

# 单独测试某个场景
python3 -c "
from demos.full_system_demo import BOSDemo
demo = BOSDemo(interactive=False)
demo.demo_extension_management()
"
```

---

> **演示脚本位置**: `docs/archive/legacy_20260428/demos/full_system_demo.py`  
> **角色**: Alex（系统管理员）  
> **版本**: B-OS v10.0.0-NEXT
