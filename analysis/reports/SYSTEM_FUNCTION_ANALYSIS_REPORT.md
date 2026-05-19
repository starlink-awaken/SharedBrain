---
Type: Document
Status: ACTIVE
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
# SharedBrain B-OS 系统功能全面梳理报告

> 生成时间: 2026-04-04  
> 分析范围: 系统架构、使用场景、业务流程  
> 版本: v10.0.0-NEXT

---

## 第一部分：系统架构梳理

### 1.1 系统概述

**SharedBrain B-OS** 是一个分布式联邦主权操作系统 (Omni-Sovereign OS)，采用类生物架构设计，具备宪法级治理、多角色共识审议和全域神经拓扑可视化能力。

**核心价值主张**:
- 自持续数字生命体 (非工具、非软件、非服务)
- 联邦自愈能力 — 单点创伤转化为全网免疫
- 主权审议机制 — @Builder/@Devil/@Sage 多角色共识
- 能量代谢经济 — AMM 驱动的资源自动定价与分配

### 1.2 架构分层

```
┌─────────────────────────────────────────────────────────────────┐
│ Layer 7: External Surfaces Layer                                │
│ (bin/, CLI, Daemon, API, MCP, Cockpit)                         │
├─────────────────────────────────────────────────────────────────┤
│ Layer 6: Sovereign Lifeform Layer                              │
│ (HiveNode, NodeAssembly, Lineage, Possession, Collective)      │
├─────────────────────────────────────────────────────────────────┤
│ Layer 5: Coordination Layer                                     │
│ (Workflow, Conductor, Orchestration, Scheduler, Control Plane) │
├─────────────────────────────────────────────────────────────────┤
│ Layer 4: Capability Domains Layer (13 D-Domains)               │
│ (Execution, Memory, Gateway, Economy, Immunity, ...)           │
├─────────────────────────────────────────────────────────────────┤
│ Layer 3: Kernel Substrate Layer                                 │
│ (Z-Microkernel: Routing, Session, EventBus, Syscall)           │
├─────────────────────────────────────────────────────────────────┤
│ Layer 2: Constitution & Law Layer                               │
│ (Z-Core: Axioms, Intent, Protocols, Governance Law)            │
├─────────────────────────────────────────────────────────────────┤
│ Layer 1: Primal Substrate Layer                                 │
│ (Z-Spore: Base Membrane, Events, Genome Substrate)             │
└─────────────────────────────────────────────────────────────────┘
```

### 1.3 13个D-Domain功能清单

| Domain | 中文名称 | 核心功能 | 关键组件 |
|--------|----------|----------|----------|
| **D-Execution** | 任务执行域 | Agent编排、任务调度、工作流执行 | SwarmLifecycleManager, Symphony框架, IntentDigestor |
| **D-Memory** | 知识存储域 | 事实图、向量检索、知识图谱、CRDT同步 | FactGraph, NKS, SemanticSearch, CRDT Engine |
| **D-Harvest** | 知识采集域 | 外部数据采集、内容提取、知识入库 | HarvestScheduler, Web/API/Document提取器 |
| **D-Gateway** | 网关联邦域 | HTTP API、P2P发现、联邦路由、MCP服务 | FastAPI网关, Kademlia DHT, FederationRouter |
| **D-Economy** | 能量代谢域 | EU账本、Nectar奖励、资源配额、AMM经济 | EnergyLedger, NectarEngine, Metabolism核心 |
| **D-Immunity** | 免疫安全域 | 零信任安全、RBAC、威胁检测、审计日志 | ImmunityGuard, L0基因组拦截, AuditLedger |
| **D-Governance** | 治理域 | 审批路由、共识审议、联邦政策、决策记录 | ApprovalQueue, DeliberationSession, FamilyHive |
| **D-Genesis** | 元学习域 | 代谢学习、探索引擎、强化学习、自动部署 | MemRL Engine, ExplorationEngine, AutoDeployer |
| **D-Monitoring** | 监控域 | 指标采集、告警路由、SLA计算、可视化 | MetricsCollector, AlertRouter, Neuro-Viz Dashboard |
| **D-Logos** | 真理域 | 验证历史、真理审计、逻辑校验 | ValidationHistory, TruthAudit |
| **D-Excretion** | 排泄域 | 归档管理、知识蒸馏、垃圾回收 | ArchiveManager, KnowledgeDistiller |
| **D-Continuity** | 连续性域 | 会话持久化、状态迁移、冲突解决 | SessionState, ContextMigration, ConflictResolution |
| **D-Voice** | 语音域 | 多模态语音入口、TTS/STT、语音意图 | VoiceSessionManager, WhisperAdapter |

### 1.4 关键技术特性

| 特性 | 描述 | 状态 |
|------|------|------|
| Constitutional AI | docs/archive/root_cleanup_20260428/SOUL.md宪法治理，不可变公理 | ✅ 已上线 |
| 联邦自愈 | 跨节点故障感知与补丁广播 | ✅ OMEGA |
| 多角色审议 | @Builder/@Devil/@Sage共识机制 | ✅ OMEGA |
| 神经拓扑视觉 | 实时能量流向可视化 | ✅ OMEGA |
| AMM经济 | 自动做市商资源定价 | ✅ 已上线 |
| 量子安全加密 | ML-KEM-768, SLH-DSA | ✅ v8.0.0 |
| XAI可解释 | 100%决策透明度 | ✅ v8.0.0 |
| 智能自愈引擎 | 90%自动故障恢复 | ✅ v8.0.0 |
| 语义缓存V2 | 嵌入相似度智能缓存 | ✅ v10.0.0 |
| 连接池优化 | 50x性能提升 | ✅ v10.0.0 |

---

## 第二部分：使用场景梳理

### 2.1 目标用户画像

#### 用户类型A：AI系统开发者
- **特征**: 熟悉Python/TypeScript，构建多Agent系统
- **痛点**: Agent协作复杂、状态管理困难、缺乏统一编排
- **需求**: 标准化Agent生命周期、可视化调试、灵活扩展

#### 用户类型B：企业知识管理师
- **特征**: 管理企业知识库，需要从多源采集整合
- **痛点**: 信息孤岛、知识更新滞后、检索不准确
- **需求**: 自动化知识采集、语义检索、知识图谱

#### 用户类型C：联邦学习研究者
- **特征**: 关注隐私保护、分布式AI、节点协作
- **痛点**: 数据不出域、模型同步复杂、节点信任
- **需求**: 差分隐私训练、联邦聚合、信誉系统

### 2.2 核心使用场景

#### 场景1：多Agent任务编排
```
用户: 企业开发者
目标: 执行复杂数据分析任务
操作流程:
  1. 定义任务工作流 (workflow definition)
  2. 提交到 D-Execution
  3. Symphony框架分解为子任务
  4. 智能匹配可用Worker节点
  5. 并行执行并监控进度
  6. 结果聚合与质量评估
  7. Nectar奖励发放

涉及模块: D-Execution, D-Economy, D-Monitoring
```

#### 场景2：自动化知识采集与整合
```
用户: 知识管理师
目标: 从多源构建企业知识图谱
操作流程:
  1. 配置数据源 (Web/API/文档)
  2. D-Harvest调度采集任务
  3. 内容提取与质量验证
  4. 知识结构化 (NKS图谱)
  5. 向量嵌入生成与索引
  6. 跨域知识关联分析
  7. 增量同步到D-Memory

涉及模块: D-Harvest, D-KnowledgeIntegration, D-Memory
```

#### 场景3：联邦节点安全协作
```
用户: 联邦学习研究者
目标: 多节点隐私保护训练
操作流程:
  1. 节点P2P发现 (Kademlia DHT)
  2. 建立信任关系与权限
  3. 本地模型训练 (DP-SGD)
  4. 模型更新加密广播
  5. 联邦聚合与验证
  6. 声誉评估与奖励
  7. 异常节点免疫隔离

涉及模块: D-Gateway, D-Immunity, D-Economy, D-Governance
```

#### 场景4：智能意图处理
```
用户: 终端用户
目标: 自然语言与系统交互
操作流程:
  1. 输入自然语言指令
  2. IntentDigestor语义解析
  3. 意图结构化 → BOS-URI
  4. 权限检查 (D-Immunity)
  5. 路由到目标Domain
  6. 执行并返回结果
  7. 上下文记忆更新

涉及模块: D-Execution, D-Memory, D-Voice
```

#### 场景5：系统自愈与维护
```
用户: 系统运维员
目标: 自动故障检测与修复
操作流程:
  1. D-Monitoring异常检测
  2. 威胁级别评估 (TL0-TL5)
  3. 触发Self-Healing引擎
  4. 诊断根因并生成补丁
  5. 沙盒验证补丁安全性
  6. P2P广播补丁到全网
  7. 联邦节点同步免疫

涉及模块: D-Monitoring, D-Immunity, D-Gateway
```

### 2.3 功能特性优先级

| 优先级 | 功能特性 | 目标用户 |
|--------|----------|----------|
| P0 | Agent编排与执行 | AI开发者 |
| P0 | 知识存储与检索 | 知识管理师 |
| P0 | 联邦网络与安全 | 联邦研究者 |
| P1 | 能量代谢经济 | 所有用户 |
| P1 | 监控与可视化 | 运维人员 |
| P2 | 语音交互 | 终端用户 |
| P2 | 自动扩展部署 | AI开发者 |

---

## 第三部分：业务流程梳理

### 3.1 核心业务实体

| 实体 | 属性 | 关系 |
|------|------|------|
| **Agent** | id, role, capabilities, reputation, EU_balance | 执行任务、消耗资源、产生知识 |
| **Task** | id, status, intent, priority, assigned_agent | 属于工作流、产生结果、消耗EU |
| **Fact** | id, subject, predicate, object, confidence | 存储于FactGraph、可同步、有版本 |
| **Node** | id, address, reputation, capabilities | 联邦成员、可通信、互相监督 |
| **Session** | id, context, state, energy_consumed | 关联用户、包含任务、可迁移 |
| **Vision** | id, goal, requirements, budget | 分解为任务、分配资源、可审议 |

### 3.2 主要业务流程

#### 流程1：知识采集-处理-存储闭环

```
┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐
│  D-Harvest │ → │  Quality │ → │  D-Knowledge │ → │  D-Memory  │
│  (采集)   │    │  Gate    │    │ Integration  │    │ (存储)    │
└──────────┘    └──────────┘    └──────────┘    └──────────┘
     │                │                │                │
     ▼                ▼                ▼                ▼
 Web/API/Doc    质量验证         知识转换         FactGraph
 内容提取    (阈值过滤)      (结构化)      (向量索引)
```

**步骤详解**:
1. **触发**: 定时调度或手动触发采集任务
2. **采集**: 从Web/API/文档源获取原始内容
3. **提取**: HTML/JSON/文本内容提取
4. **验证**: QualityGate质量评估 (阈值≥0.7)
5. **转换**: 知识结构化 → RDF三元组
6. **存储**: 写入FactGraph + 向量索引
7. **同步**: CRDT跨节点同步 (如果需要)

**涉及实体**: HarvestTask → KnowledgeFact → FactGraph

---

#### 流程2：任务执行与Agent编排

```
┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐
│   Intent   │ → │ D-Execution│ → │  Worker   │ → │  Result   │
│  (意图)   │    │ (Symphony) │    │  (执行)   │    │ (结果)   │
└──────────┘    └──────────┘    └──────────┘    └──────────┘
     │                │                │                │
     ▼                ▼                ▼                ▼
 自然语言      意图解析+分解     智能匹配Agent      结果合成
 BOS-URI       任务调度+派发     执行+监控          质量评估
```

**步骤详解**:
1. **意图输入**: 自然语言或BOS-URI
2. **意图解析**: IntentDigestor → 结构化任务
3. **任务分解**: 复杂任务拆分为子任务
4. **Agent匹配**: 基于能力和声誉选择Worker
5. **任务派发**: 通过EventBus分发任务
6. **执行监控**: 实时跟踪任务状态
7. **结果合成**: 多Agent结果聚合
8. **奖励结算**: Nectar奖励发放

**状态流转**: PENDING → RUNNING → COMPLETED/FAILED

---

#### 流程3：联邦节点安全通信

```
┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐
│   Node A   │ ↔ │  D-Gateway  │ ↔ │  D-Immunity │ ↔ │   Node B   │
│  (发起方)  │    │  (P2P/DHT) │    │  (安全检查) │    │  (接收方)  │
└──────────┘    └──────────┘    └──────────┘    └──────────┘
     │                │                │                │
     ▼                ▼                ▼                ▼
 生成请求       Kademlia路由      威胁检测+验证      接收处理
 签名+加密      发现+中继         RBAC权限检查      响应+回执
```

**步骤详解**:
1. **请求生成**: NodeA构造联邦请求
2. **签名验证**: 使用Cluster Key签名
3. **P2P路由**: Kademlia DHT发现目标节点
4. **安全验证**: D-Immunity威胁检测 (TL0-TL5)
5. **权限检查**: RBAC访问控制验证
6. **请求处理**: NodeB执行并生成响应
7. **响应返回**: 沿原路径返回结果
8. **审计记录**: 完整调用链记录

**安全等级**: TL0(信任) → TL5(极危)

---

#### 流程4：经济代谢与资源分配

```
┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐
│   Agent   │ → │ D-Economy │ → │  Ledger   │ → │  Reward   │
│  (操作)   │    │ (代谢核心) │    │ (EU账本)  │    │ (Nectar)  │
└──────────┘    └──────────┘    └──────────┘    └──────────┘
     │                │                │                │
     ▼                ▼                ▼                ▼
 执行任务       计算EU消耗         原子扣费         质量奖励
 消耗资源       检查配额           交易记录         信誉更新
```

**步骤详解**:
1. **操作发起**: Agent执行具体操作
2. **EU计算**: 查询eu_cost_table.json
3. **配额检查**: 验证Agent EU余额和配额
4. **代谢执行**: 原子性EU扣除
5. **交易记录**: 写入EnergyLedger
6. **结果评估**: QualityJudge质量评分
7. **奖励发放**: NectarEngine发放奖励
8. **信誉更新**: 成功+0.1，失败-0.5

**关键规则**:
- 初始余额: 100,000 EU
- 代谢降级: 余额<10,000 EU时税率×1.2
- 应急借贷: 关键操作可借贷max(cost×10, 1,000 EU)

---

### 3.3 用户操作路径

#### 完整路径：从启动到任务完成

```
[用户] → [CLI/API] → [认证] → [意图解析] → [任务创建]
  │
  ▼
[资源检查] → [Agent匹配] → [任务派发] → [执行监控]
  │
  ▼
[结果获取] → [质量评估] → [奖励结算] → [知识沉淀]
```

**详细步骤**:

1. **系统启动**
   ```bash
   # 启动Daemon
   python3 bin/bos_daemon.py start
   
   # 健康检查
   curl http://localhost:8080/health
   ```

2. **用户认证**
   ```bash
   # 生成JWT Token
   bos auth login
   
   # 验证身份
   bos auth verify
   ```

3. **意图输入**
   ```bash
   # 自然语言
   bos assistant "分析项目代码质量"
   
   # 或BOS-URI
   bos call "bos://execution/task/create" '{"intent":"code_analysis"}'
   ```

4. **任务执行**
   ```bash
   # 查看任务状态
   bos task status <task_id>
   
   # 监控执行
   bos monitor dashboard
   ```

5. **结果获取**
   ```bash
   # 获取结果
   bos task result <task_id>
   
   # 查看奖励
   bos economy balance
   ```

---

## 第四部分：模块依赖关系

### 4.1 核心依赖图

```
                    ┌─────────────┐
                    │   External  │
                    │   Surfaces  │
                    └──────┬──────┘
                           │
        ┌──────────────────┼──────────────────┐
        │                  │                  │
        ▼                  ▼                  ▼
 ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
 │Coordination │    │  Lifeform   │    │   D-Voice   │
 └──────┬──────┘    └──────┬──────┘    └─────────────┘
        │                  │
        └──────────┬───────┘
                   │
        ┌──────────┼──────────┐
        │          │          │
        ▼          ▼          ▼
 ┌─────────────┬─────────────┬─────────────┐
 │D-Execution  │  D-Memory   │  D-Gateway  │
 │D-Governance │ D-Harvest   │  D-Economy  │
 │D-Monitoring │D-Knowledge  │  D-Immunity │
 │D-Continuity │Integration  │ D-Genesis   │
 └─────────────┴─────────────┴─────────────┘
        │          │          │
        └──────────┼──────────┘
                   │
                   ▼
          ┌─────────────┐
          │Z-Microkernel │ ←── routing, session, event
          └──────┬──────┘
                 │
                 ▼
          ┌─────────────┐
          │   Z-Core    │ ←── axioms, law, protocols
          └──────┬──────┘
                 │
                 ▼
          ┌─────────────┐
          │   Z-Spore   │ ←── base membrane, genome
          └─────────────┘
```

### 4.2 关键数据流

| 数据流 | 路径 | 说明 |
|--------|------|------|
| 知识流 | D-Harvest → D-KnowledgeIntegration → D-Memory | 知识采集-转换-存储 |
| 任务流 | D-Execution → D-Economy → D-Monitoring | 任务执行-计费-监控 |
| 控制流 | D-Governance → D-Execution → D-Gateway | 审批-执行-通信 |
| 安全流 | D-Immunity → 所有Domain | 安全检查和审计 |

---

## 附录：BOS-URI 速查

| URI | 功能 | Domain |
|-----|------|--------|
| `bos://memory/fact_graph/query` | 事实图查询 | D-Memory |
| `bos://execution/task/create` | 创建任务 | D-Execution |
| `bos://economy/ledger/balance` | 查询EU余额 | D-Economy |
| `bos://gateway/node/discover` | P2P节点发现 | D-Gateway |
| `bos://immunity/audit/logs` | 审计日志查询 | D-Immunity |
| `bos://governance/approval/pending` | 待审批列表 | D-Governance |

---

**报告完成**  
生成者: AI Assistant  
审核状态: 待审阅
