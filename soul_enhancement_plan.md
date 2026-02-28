# SOUL.md 增强行动计划

## 评估结果
- 总体评分：81/100
- 主要缺失：操作细节、边界情况、生命特征完整定义

## 发现的现有资源
✅ `rfc-034-agent-economy-protocol-20260227.md` - 经济协议已存在
✅ `RFC-LIFECYCLE.md` - RFC 生命周期已存在
✅ `finops-protocol.md` - 财务运营协议已存在

## 立即行动项 (P0)

### 1. 在 SOUL.md 中添加缺失章节

#### 1.1 添加 Part 0: 核心术语
```markdown
## Part 0: 核心术语 (Core Terminology)

### 基础概念
- **EU (Energy Unit)**: 系统能量单位，用于资源配额和任务质押
- **Nectar**: 高质量交付的奖励积分，用于能力晋升
- **ZK-PoA (Zero-Knowledge Proof of Authority)**: 零知识权威证明，用于身份验证
- **GCPP (Global Coherence Propagation Protocol)**: 全局相干传播协议
- **ILS (In-situ Layer Shield)**: 就地层级防护
- **3PC (Three-Party Consistency)**: 三方一致性（SQLite + Git + Vector）

### 生命状态
- **EPOCH ALPHA**: 初始激活状态
- **EPOCH BETA**: 成熟运行状态
- **DORMANT**: 休眠状态
- **TAMPERED**: 被篡改状态（禁止 L0-L2 操作）

### 详细定义
参见：[`04-governance/03-standards/terminology.md`](./04-governance/03-standards/terminology.md)
```

#### 1.2 添加 Part I.5: 资源与经济模型
```markdown
## Part I.5: 资源与经济模型 (Resources & Economy)

### EU (Energy Unit) 机制
- **获取来源**:
  - 初始配额：100.00 EU
  - 任务完成奖励：根据 Utility 评分
  - Nectar 兑换：高质量贡献可兑换 EU
  
- **消耗规则**:
  - `ask` 指令：1.0 EU/次
  - 高负载操作：动态计费
  - 后台脉冲：0.1 EU/5min

- **枯竭应对**:
  - EU < 10: 进入节能模式（禁用非核心功能）
  - EU < 1: 进入休眠状态（仅响应 INT0）
  - EU = 0: 系统冻结（需要 @Prime 充值）

### Nectar 奖励机制
- **计算公式**: `Nectar = Utility × Complexity × Novelty`
  - Utility: 任务完成质量 (0-10)
  - Complexity: 任务复杂度 (1-5)
  - Novelty: 创新程度 (1-3)

- **兑换规则**:
  - 100 Nectar = 10 EU
  - 1000 Nectar = 能力晋升资格

详细协议：[`06-context/30-areas/rfc/active/rfc-034-agent-economy-protocol-20260227.md`](./06-context/30-areas/rfc/active/rfc-034-agent-economy-protocol-20260227.md)
```

#### 1.3 添加 Part II.5: 降级与恢复
```markdown
## Part II.5: 降级与恢复 (Degradation & Recovery)

### 降级运行模式

#### Safe Mode (安全模式)
**触发条件**:
- CPU Load > 150%
- EU < 10
- 连续 3 次 L0 违规

**限制**:
- 禁用自动演化
- 禁用后台脉冲
- 仅允许只读操作

**恢复条件**:
- 负载降至 < 80%
- EU 充值至 > 20
- 通过健康检查

#### Minimal Viable System (最小可运行配置)
**核心功能**:
- `./brain whoami` - 身份查询
- `./brain status` - 状态查询
- `./brain heal` - 自愈功能
- `./brain dashboard` - 系统监控

**禁用功能**:
- 所有 L4 写操作
- 自动演化
- 知识蒸馏
- 向量检索

### 自愈能力矩阵

| 错误类型 | 自愈能力 | 人工干预 |
|---------|---------|---------|
| 配置文件损坏 | ✅ 自动恢复 | 备份丢失时 |
| 索引不一致 | ✅ 自动重建 | - |
| 内存泄漏 | ✅ 自动重启 | 持续泄漏时 |
| L0 文件篡改 | ❌ 阻断+报警 | 必须 |
| 数据库损坏 | ⚠️ 尝试修复 | 修复失败时 |
| 网络故障 | ✅ 离线模式 | 长期离线时 |

详细协议：[`04-governance/02-protocols/resilience-protocol.md`](./04-governance/02-protocols/resilience-protocol.md)
```

#### 1.4 添加 Part VI: 故障与应急
```markdown
## Part VI: 故障与应急 (Failure & Emergency)

### 紧急停机协议

#### 触发条件
- **INT0 中断**: @Prime 发出停机指令
- **Critical 威胁**: 免疫系统检测到严重威胁
- **资源枯竭**: EU = 0 且无法恢复
- **数据损坏**: 核心数据库不可恢复

#### 停机步骤
1. **立即停止所有写操作** (< 1s)
2. **保存当前状态** (< 5s)
   - 内存快照 → `07-memory/11-backups/emergency/`
   - 事件日志刷盘
   - 当前任务状态
3. **通知所有 Worker** (< 10s)
4. **关闭后台服务** (< 30s)
   - 停止 Pulse Engine
   - 停止 L0 Auditor
   - 停止 EventBus
5. **生成停机报告** (< 60s)
6. **进入 DORMANT 状态**

#### 恢复流程
1. 执行 `./brain whoami` 确认身份
2. 执行 `./brain health` 检查系统健康
3. 执行 `./brain audit` 验证一致性
4. 执行 `./brain v5_status` 确认主权状态
5. 如果一切正常，执行 `./brain dashboard` 恢复运行

### 常见故障诊断

| 症状 | 可能原因 | 诊断命令 | 修复方案 |
|-----|---------|---------|---------|
| CPU 负载过高 | EventLog DLQ 堆积 | `./brain health` | 清理 DLQ |
| 命令响应慢 | 向量服务离线 | `./brain v5_status` | 重启 ollama |
| 治理检查失败 | 文档格式错误 | `./brain check --verbose` | 修复违规文件 |
| 免疫警报 | 凭据泄露 | `./brain immune` | 隔离威胁文件 |
| 索引不一致 | GCPP 未执行 | `./brain audit` | 执行 `./brain gcpp` |

详细手册：[`04-governance/03-standards/operational-protocols.md`](./04-governance/03-standards/operational-protocols.md)
```

### 2. 创建缺失的标准文档

#### 2.1 创建 `04-governance/03-standards/terminology.md`
```markdown
---
Type: Standard
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: SOUL.md
Layer: L2
---

# 术语词汇表 (Terminology Standard)

## 核心概念

### 身份与权限
- **@Prime**: 系统创造者，拥有 God Mode (INT0)
- **@Worker**: 执行 Agent，通过 ZK-PoA 验证
- **Circle**: 信任圈层级 (1-5)
- **Maturity**: 成熟度级别 (Alpha/Beta/Production)

### 经济系统
- **EU (Energy Unit)**: 能量单位，系统资源配额
- **Nectar**: 奖励积分，高质量交付获得
- **Utility**: 效用评分，任务完成质量指标
- **Resonance**: 共振等级 (PARTNER/TRUSTED/SOVEREIGN)

### 技术架构
- **ZK-PoA**: Zero-Knowledge Proof of Authority
- **GCPP**: Global Coherence Propagation Protocol
- **ILS**: In-situ Layer Shield
- **3PC**: Three-Party Consistency (SQLite + Git + Vector)
- **DLQ**: Dead Letter Queue (事件恢复队列)

### 治理概念
- **RFC**: Request for Comments (提案)
- **PDD**: Proposal-Driven Development (提案驱动开发)
- **HIVE_CORE**: 核心数据库
- **Pro-GENE**: 逻辑基因，可复用的系统逻辑片段

### 生命状态
- **EPOCH ALPHA**: 初始激活状态
- **EPOCH BETA**: 成熟运行状态
- **ALIVE**: 系统运行中
- **DORMANT**: 休眠状态
- **TAMPERED**: 被篡改状态

### 层级系统
- **L-2 (Origin)**: 起源层 - 元愿景
- **L-1 (Philosophy)**: 哲学层 - 元方法论
- **L0 (Heaven)**: 天道层 - 元规则
- **L1 (Vision)**: 愿景层 - 战略
- **L2 (Governance)**: 治理层 - 标准与协议
- **L3 (Actors/Context)**: 执行层 - 角色与上下文
- **L4 (Memory/Infra/Output/Support)**: 运营层 - 持久化与支持

## 命令术语

### 状态查询
- `status`: 系统总览
- `v5_status`: V5 主权状态
- `whoami`: 身份查询
- `dashboard`: 全景仪表盘

### 健康与安全
- `health`: 健康报告
- `immune`: 免疫扫描
- `heal`: 自愈修复
- `audit`: 一致性审计
- `check`: 治理检查

### 治理操作
- `sync`: 治理同步
- `gcpp`: 共振传播
- `synapse`: 突触持久化

### 提案管理
- `pdd-status`: PDD 仪表盘
- `propose`: 创建提案
- `close`: 关闭提案
- `rfc`: RFC 管理

### 知识操作
- `find`: 内部搜索
- `recall`: 向量召回
- `learn`: 持久化学习
- `think`: 缓冲思考
- `dream`: 知识整合

## 参考
- 完整命令列表：`./brain help`
- 系统架构：[`AGENTS.md`](../../AGENTS.md)
- 数字生命宪法：[`SOUL.md`](../../SOUL.md)
```

## 中期行动项 (P1)

### 3. 增强现有文档链接

在 SOUL.md 中添加更多交叉引用：

```markdown
### 1.3 物理法则 (L0 Meta-Rules)
以下法则由 `In-situ Governor` 在运行时强制执行，不可违背：

详细定义参见：[`02-heaven/03-constraint/meta-rules.md`](./02-heaven/03-constraint/meta-rules.md)

- **Rule-R (资源守恒)**: ...
  实施协议：[`04-governance/02-protocols/finops-protocol.md`](./04-governance/02-protocols/finops-protocol.md)
  
- **Rule-S (递归自省)**: ...
  实施协议：[`04-governance/02-protocols/back-propagation-protocol.md`](./04-governance/02-protocols/back-propagation-protocol.md)
  
- **Rule-E (进化扩散法则)**: ...
  实施协议：GCPP - 参见 `./brain gcpp`
```

### 4. 创建快速导航章节

在 SOUL.md Part V 后添加：

```markdown
## Part V.5: 快速导航 (Quick Navigation)

### 新手入门
1. 阅读 [`README.md`](./README.md) - 系统概览
2. 执行 `./brain dashboard` - 查看系统状态
3. 阅读 [`04-governance/03-standards/operational-protocols.md`](./04-governance/03-standards/operational-protocols.md) - 操作指南
4. 查看 [`06-context/30-areas/capabilities/system-features.md`](./06-context/30-areas/capabilities/system-features.md) - 功能清单

### 常见任务
- **创建提案**: `./brain propose "标题"`
- **查看 RFC**: `./brain rfc`
- **健康检查**: `./brain health && ./brain audit && ./brain check`
- **免疫扫描**: `./brain immune`
- **知识搜索**: `./brain find "关键词"`

### 故障排查
- **系统慢**: 检查 `./brain health` → CPU 负载
- **命令失败**: 检查 `./brain v5_status` → 主权状态
- **治理违规**: 执行 `./brain check --verbose` → 查看详情
- **数据不一致**: 执行 `./brain audit` → 一致性检查

### 学习路径
1. **理解架构**: [`AGENTS.md`](./AGENTS.md) → 11 个支柱
2. **掌握命令**: `./brain help` → 命令矩阵
3. **学习治理**: [`04-governance/`](./04-governance/) → 标准与协议
4. **深入能力**: `./brain capability --all` → 15 项能力
```

## 执行时间表

### 本周 (2026-02-28 ~ 2026-03-06)
- [x] 完成 SOUL.md 评估
- [ ] 在 SOUL.md 中添加 Part 0 (术语)
- [ ] 在 SOUL.md 中添加 Part I.5 (资源与经济)
- [ ] 创建 `terminology.md`

### 下周 (2026-03-07 ~ 2026-03-13)
- [ ] 在 SOUL.md 中添加 Part II.5 (降级与恢复)
- [ ] 在 SOUL.md 中添加 Part VI (故障与应急)
- [ ] 在 SOUL.md 中添加 Part V.5 (快速导航)

### 本月底 (2026-03-14 ~ 2026-03-31)
- [ ] 增强现有文档的交叉引用
- [ ] 执行 `./brain gcpp` 更新全局索引
- [ ] 执行 `./brain check` 验证治理合规
- [ ] 更新 SOUL.md 版本号至 1.2

## 成功指标

- SOUL.md 评分从 81/100 提升至 95/100
- 新手能在 10 分钟内完成握手并理解核心概念
- 故障排查时间减少 50%
- 治理合规检查通过率达到 100%
