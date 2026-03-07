---
Type: ModuleNavigator
Layer: L2
Domain: organs
Module: D-Economy
Status: ACTIVE
Updated: 2026-03-07
Authority: 3
Compiled-From: [README.md]
Keywords: [economy, EU, energy, ledger, Nectar, reward, billing, budget]
---

# 💰 D-Economy — 能量代谢域 (EU Ledger & Resource Metabolism)

## ⚡ 快查

- 查询 EU 余额 → `organs/ledger.py` 或 `bos://economy/ledger/balance`
- 计费/扣费逻辑 → `organs/billing.py` 或 `organs/eu_accounting.py`
- Nectar 奖励规则 → `organs/nectar_engine.py`
- 预算配额检查 → `organs/quota_manager.py`

## 🗺️ 位置与职责

> D-Economy 是 B-OS 的能量代谢系统，管理所有 Agent Workers 的 EU（能量单位）账本、Nectar 奖励机制和资源配额控制，实现能量守恒与健康代谢，确保公平的资源分配。

**位置**: `organs/D-Economy/`
**Layer**: D — Domain Organ
**Constraint**: `[!!] Metabolic_Integrity_Preservation` — 系统总能量守恒，禁止无授权的能量创造或消灭。

---

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `metabolism.py` | 代谢核心，执行 EU 扣税和充值的主要逻辑 | 任何 EU 扣费或充值操作时 |
| `energy_ledger.py` | EU 账本，SQLite 持久化存储，原子事务 | 查询余额、记录交易流水时 |
| `energy_optimizer.py` | 能量优化器，最小化操作 EU 消耗 | 选择最节能的操作路径时 |
| `energy_distributor.py` | 能量分发器，向多个 Agents 分发 EU | 批量充值或奖励分发时 |
| `eu_monitor.py` | EU 使用监控，检测异常消耗模式 | 实时监控各 Agent 能量使用率时 |
| `nectar_engine.py` | Nectar 奖励引擎，计算和发放奖励 EU | Agent 完成高价值任务后发放奖励时 |
| `reward_engine.py` | 通用奖励引擎，管理信誉与奖励政策 | 更新 Agent 信誉分、发放奖励时 |
| `economic_governor.py` | 经济治理器，执行系统级经济政策 | 触发代谢降级、应急借贷等系统政策时 |
| `metabolic_watchdog.py` | 代谢看门狗，监控异常代谢状态 | 检测代谢健康，触发告警时 |
| `metabolic_models.py` | 代谢数据模型（事务记录、账单格式） | 序列化/反序列化 EU 交易记录时 |
| `quality_judge.py` | 质量评判器，评估操作结果质量（0.0–1.0） | `process_experience()` 计算效用值时 |
| `economy_synapse_adapter.py` | 经济突触适配器，连接 Economy 与外部系统 | 与外部计费系统或监控系统集成时 |
| `sync_usage_to_eu.py` | 将外部资源使用量同步为 EU 消耗 | 对接 LLM API 调用量等外部计量时 |
| `main_controller.py` | 域控制器，对外统一 RPC 入口 | 从外部域调用经济服务时 |
| `models/` | 域数据模型定义 | 序列化经济实体时 |
| `services/` | 服务层（高阶业务编排） | 对外提供经济服务 API 时 |
| `organs/adapters/` | 外部系统适配器（预留扩展） | 集成外部计费/结算系统时 |
| `organs/core/` | 核心逻辑（预留扩展） | 下沉核心经济算法时 |
| `data/` | 静态配置（`eu_cost_table.json` 操作成本表） | 加载各操作类型的 EU 成本规则时 |
| `rules/` | 域特定规则（代谢降级触发条件、借贷政策） | 应用经济边界规则时 |

---

## ✍️ 操作规范

### EU 成本与代谢规则

```
初始余额:     100,000 EU（创世注入）
正常税率:     查询 data/eu_cost_table.json
代谢降级:     余额 < 10,000 EU → 低优先级操作税率 × 1.2
应急借贷:     关键操作 ∧ 余额 < 成本 → 借贷 = max(cost×10, 1,000 EU)
信誉更新:     成功操作 +0.1 信誉；失败操作 -0.5 信誉
效用值范围:   process_experience() 必须返回 [0.0, 1.0]
```

### 命名规范

- 所有 Python 模块：`snake_case`，必须包含模块 docstring，含 `Contracts` 部分
- 能量单位：始终使用 `EU`（Energy Units）作为单位标识
- 账本事务 ID：UUID v4，所有财务记录必须携带
- 成本表键名：`{domain}.{operation}` 格式（如 `d_memory.write`）
- 奖励类型：`NECTAR_*`、`REWARD_*` 前缀常量

### 约束

| 约束 | 规则 |
|------|------|
| **能量守恒** | `Σ balance = initial_balance + Σ credits - Σ debits`，`validate_internal_state()` 必须验证 |
| **SQLite 原子性** | 所有账本操作必须在 SQLite 事务中执行，禁止裸写 |
| **成本表优先** | 操作成本必须从 `data/eu_cost_table.json` 加载，禁止硬编码 EU 值 |
| **代谢降级保护** | 余额低于 10,000 EU 时系统自动触发降级模式，不可绕过 |
| **借贷上限** | 应急借贷仅允许关键操作，且必须经 `economic_governor.py` 审批 |
| **BOS-URI 合规** | 必须支持 `bos://economy/ledger/*` 和 `bos://economy/reward/*` 路径 |

---

## 🔗 依赖关系

- **依赖于**:
  - `nucleus/Z-Core/` — 基础类型和系统原语
  - `organs/D-Immunity/` — 经济操作的权限验证
  - SQLite — EU 账本持久化存储
  - `data/eu_cost_table.json` — 操作成本配置表
- **被依赖于**:
  - 所有 D-* 域 — 执行操作前扣除 EU，完成后获得 Nectar 奖励
  - `conductor/` — 编排层在任务调度时查询 EU 余额
  - `organs/D-Genesis/` — 器官孵化和进化消耗 EU
  - `nucleus/Z-Spore/` — 系统启动时注入初始 EU 余额
- **对外接口**:
  - `metabolism.py` — EU 扣费/充值核心 API
  - `energy_ledger.py` — 余额查询和流水查询 API
  - `nectar_engine.py` — 奖励发放 API
  - `economic_governor.py` — 系统经济政策控制 API
  - BOS-URI: `bos://economy/ledger/*`, `bos://economy/reward/*`, `bos://economy/metabolism/*`

---

## 📐 标准器官模式

所有 D-* 域遵循相同的目录结构：

```
D-Economy/
├── __init__.py              ← 导出域主类（EconomicGovernor / Metabolism）
├── main_controller.py       ← 对外统一 RPC 入口
├── metabolism.py            ← EU 代谢核心逻辑
├── energy_ledger.py         ← SQLite 账本实现
├── organs/                  ← 内部实现子模块
│   ├── adapters/            ← 外部系统适配器（计费系统、监控平台）
│   ├── core/                ← 核心逻辑（预留扩展）
│   └── services/            ← 服务层（预留扩展）
├── data/                    ← 静态配置（eu_cost_table.json）
├── rules/                   ← 域特定规则（代谢降级、借贷政策）
└── README.md                ← 人类可读文档
```

---

## ✅ 验证与测试

```bash
python3 -m pytest tests/unit/organs/D-Economy/ -q --override-ini="addopts=" --timeout=60
```

**关键测试场景**:
- EU 扣费后账本余额正确更新（事务原子性）
- 余额低于 10,000 EU 时代谢降级自动触发
- 应急借贷：关键操作在余额不足时获得借贷
- `validate_internal_state()` 能量守恒校验通过
- `process_experience()` 效用值始终在 [0.0, 1.0] 范围内
- Nectar 奖励正确计入账本

---

## 📚 文档位置

- `organs/D-Economy/README.md` — 完整 EU 数学模型和 API 参考
- `organs/D-Economy/data/eu_cost_table.json` — 操作成本配置表
- `docs/` — B-OS 能量经济系统架构文档

---

## 🔄 如何更新本文件

新增计费/奖励机制时同步**路由表**；更新 `Updated:` 字段（`YYYY-MM-DD`）。
验证：`python3 organs/D-Logos/organs/context_compiler.py --validate organs/D-Economy/AGENTS.md`
