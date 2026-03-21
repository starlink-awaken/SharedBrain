# B-OS CLI 100% 覆盖率实现计划

**生成时间**: 2026-03-21
**目标**: CLI 覆盖率从 25% 提升到 100%
**方法**: 为所有 BOS URI 端点创建对应的 CLI 命令

---

## 一、完整的 BOS URI 空间分析

### 1.1 已有 CLI 覆盖的 URI

| URI 模式 | CLI 命令 | 状态 |
|----------|---------|------|
| `bos://execution/queue/*` | `bos execution queue` | ✅ |
| `bos://execution/workers/*` | `bos execution workers` | ✅ |
| `bos://execution/history/*` | `bos execution history` | ✅ |
| `bos://execution/capabilities/*` | `bos execution capabilities` | ✅ |
| `bos://execution/symphony/*` | `bos execution symphony` | ✅ |
| `bos://economy/ledger/balance` | `bos economy balance` | ✅ |
| `bos://economy/ledger/*` | `bos economy ledger` | ✅ |
| `bos://governance/committee/*` | `bos governance committee` | ✅ |
| `bos://governance/cycles/*` | `bos governance cycles` | ✅ |
| `bos://governance/phases/*` | `bos governance phases` | ✅ |

### 1.2 缺失 CLI 覆盖的 URI（按优先级）

#### 🔴 高优先级（核心功能）

| URI 模式 | 对应 Organ | 建议命令 | 功能 |
|----------|-----------|---------|------|
| `bos://economy/market/*` | D-Economy | `bos economy market` | Nectar 市场状态 |
| `bos://economy/reputation/*` | D-Economy | `bos economy reputation` | 声誉系统 |
| `bos://economy/amm/*` | D-Economy | `bos economy amm` | AMM 交易 |
| `bos://immunity/status` | D-Immunity | `bos immunity status` | 安全状态 |
| `bos://immunity/check_trace` | D-Immunity | `bos immunity check-trace` | 追踪检查 |
| `bos://genesis/archetype/*` | D-Genesis | `bos genesis archetype` | 原型管理 |

#### 🟡 中优先级（增强功能）

| URI 模式 | 对应 Organ | 建议命令 | 功能 |
|----------|-----------|---------|------|
| `bos://genesis/ego/*` | D-Genesis | `bos genesis ego` | Ego 引擎 |
| `bos://genesis/spore/*` | D-Genesis | `bos genesis spore` | Spore 蒸馏 |
| `bos://logos/fault_tolerance/*` | D-Logos | `bos logos fault` | 故障容错 |
| `bos://monitoring/topology/*` | D-Monitoring | `bos monitoring topology` | 拓扑监控 |
| `bos://gateway/p2p/*` | D-Gateway | `bos gateway p2p` | P2P 网络 |

#### 🟢 低优先级（扩展功能）

| URI 模式 | 对应 Organ | 建议命令 | 功能 |
|----------|-----------|---------|------|
| `bos://gateway/federation/*` | D-Gateway | `bos gateway federation` | 联邦网络 |
| `bos://gateway/swarm/*` | D-Gateway | `bos gateway swarm` | 群体网络 |
| `bos://immunity/quarantine` | D-Immunity | `bos immunity quarantine` | 隔离管理 |
| `bos://immunity/release` | D-Immunity | `bos immunity release` | 释放隔离 |

---

## 二、实施计划

### 阶段 1: 高优先级核心功能（覆盖率 25% → 60%）

**目标文件**: `bin/bos_cli/economy.py`, `bin/bos_cli/immunity.py`, `bin/bos_cli/genesis.py`

**任务**:

1. **扩展 `bos economy`** (在现有基础上添加)
   ```bash
   bos economy market [--json]              # 市场状态
   bos economy reputation report <node_id>   # 声誉报告
   bos economy reputation get <node_id>      # 获取声誉
   bos economy reputation top [--limit N]    # Top 节点
   bos economy amm status                    # AMM 状态
   bos economy amm swap <token_in> <token_out> <amount>
   bos economy amm add_liquidity <token> <amount>
   ```

2. **创建 `bos immunity`** (新文件)
   ```bash
   bos immunity status [--json]               # 安全状态
   bos immunity check-trace <agent_id>       # 追踪检查
   bos immunity quarantine <agent_id>         # 隔离代理
   bos immunity release <agent_id>            # 释放隔离
   ```

3. **创建 `bos genesis`** (新文件)
   ```bash
   bos genesis archetype list                # 列出原型
   bos genesis archetype distill              # 蒸馏原型
   bos genesis ego spark [--force]            # 点燃 Ego
   bos genesis ego sense                     # 感知 Ego
   bos genesis spore distill                  # Spore 蒸馏
   ```

### 阶段 2: 中优先级增强功能（覆盖率 60% → 85%）

**目标文件**: `bin/bos_cli/genesis.py`, `bin/bos_cli/logos.py`, `bin/bos_cli/monitoring.py`, `bin/bos_cli/gateway.py`

**任务**:

4. **扩展 `bos genesis`** (添加 ego/spore 子命令)
5. **创建 `bos logos`** (新文件)
   ```bash
   bos logos fault status                    # 故障容错状态
   bos logos fault evaluate                  # 评估故障
   bos logos fault configure                  # 配置容错
   ```

6. **创建 `bos monitoring`** (新文件)
   ```bash
   bos monitoring topology snapshot          # 拓扑快照
   bos monitoring topology pulse             # 拓扑脉冲
   bos monitoring topology register <node>   # 注册节点
   ```

7. **创建 `bos gateway`** (新文件)
   ```bash
   bos gateway p2p status                    # P2P 状态
   bos gateway p2p broadcast <fact>          # 广播事实
   bos gateway p2p query <query>             # 查询事实
   ```

### 阶段 3: 低优先级扩展功能（覆盖率 85% → 100%）

8. **扩展 `bos gateway`** (添加 federation/swarm)
9. **扩展 `bos immunity`** (添加 quarantine/release)
10. **创建跨域命令** (如 `bos system status` 整合所有域)

---

## 三、实现细节

### 3.1 命令文件结构

每个新命令文件应包含：

```python
"""
---
Type: Command
Status: ACTIVE
Version: 1.0.0
Owner: "@Prime"
Layer: L3
Summary: B-OS CLI command for <DOMAIN>
---
"""

import argparse
from .ui import console, print_table, print_error
from .api_client import bos_call

def register_<domain>_parser(subparsers):
    """Register <domain> subcommand group."""
    parser = subparsers.add_parser(
        "<domain>",
        help="<Domain> management",
        description="<Full description>"
    )
    subs = parser.add_subparsers(dest="<domain>_cmd", required=True)

    # bos <domain> <subcommand>
    p_subs = subs.add_parser("<subcommand>", help="...")
    p_subs.add_argument("--json", action="store_true")
    p_subs.set_defaults(func=handle_<subcommand>)

    return parser

def handle_<subcommand>(args):
    """Handle <subcommand> command."""
    result = bos_call("bos://<domain>/<resource>/<action>", {})
    # process result...
```

### 3.2 main.py 注册

在 `main.py` 中添加：

```python
# imports
from .immunity import register_immunity_parser
from .genesis import register_genesis_parser
# ...

# registration (在现有注册之后)
register_immunity_parser(subparsers)
register_genesis_parser(subparsers)
# ...
```

### 3.3 BOS URI 调用模式

所有命令通过 `bos_call()` 调用 BOS URI：

```python
result = bos_call("bos://<domain>/<resource>/<action>", params)
```

---

## 四、优先级实施顺序

### 第一批（立即实施）

1. `bos economy market` - 核心经济功能
2. `bos economy amm` - AMM 交易
3. `bos immunity status` - 安全状态

### 第二批（本周完成）

4. `bos genesis archetype` - 原型管理
5. `bos immunity check-trace` - 追踪检查
6. `bos gateway p2p` - P2P 网络

### 第三批（下周完成）

7. `bos genesis ego/spore` - Ego/Spore 引擎
8. `bos monitoring topology` - 拓扑监控
9. `bos logos fault` - 故障容错

### 第四批（后续迭代）

10. 联邦/群体功能
11. 跨域整合命令
12. 高级分析命令

---

## 五、验证标准

每个新命令必须满足：

1. ✅ `--help` 选项工作正常
2. ✅ `--json` 选项支持机器可读输出
3. ✅ 错误处理友好
4. ✅ 与现有命令风格一致
5. ✅ 通过 `bos <domain> <subcommand>` 可调用

---

## 六、覆盖率追踪

| 阶段 | 新增命令 | 预期覆盖率 |
|------|---------|-----------|
| 当前 | - | 25% |
| 阶段 1 完成 | 3 文件扩展 + 3 子命令 | 60% |
| 阶段 2 完成 | 4 新文件 | 85% |
| 阶段 3 完成 | 3 新文件 + 跨域命令 | 100% |

---

**计划完成**

下一步：开始实施阶段 1 - 高优先级核心功能
