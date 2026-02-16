---
Status: 'ACTIVE'
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: '09-output/INDEX.md'
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: 'L4'
Constraint: 'REQUIRED'
Type: 'Architecture'
---
## 0. 形式化摘要 ≝

```
Doc ≝ {Intent, Structure, Constraints}
∀d ∈ Doc: consistent(d) ∧ verifiable(d)
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。



# SharedBrain 项目整体架构拆分与分析报告


---



> **任务编号**: K-1 (INB-Kiro-006)  
> **执行者**: @Worker-Kiro (参谋长/指挥官)  
> **日期**: 2026-02-13  
> **状态**: 🔄 进行中  
> **基准文档**: R-1 生物神经系统架构报告 + R-2 战略缺口分析报告  
> **授权**: @Prime 直接指令

---

## 执行摘要

本报告基于 R-1《生物神经系统架构深度调研》和 R-2《战略缺口分析》两份研究报告，对 SharedBrain 项目进行整体架构拆分与分析。核心发现：

1. **R-1 提供了扎实的技术实现蓝图**（四大支柱：本地模型、RAG、自治 Agent、混合检索），但缺少战略完整性
2. **R-2 识别了 8 个关键战略缺口**（安全、可观测性、数据治理、多设备同步、UX、自我进化、治理集成、成本核算）
3. **架构拆分建议**：采用「分层 + 交叉关注点」的混合架构模式，将 R-1 的技术能力与 R-2 的战略需求整合

本报告提供：
- 5 个架构视角的完整拆分
- 模块依赖关系与数据流分析
- 3 阶段实施路径（P0 基础 → P1 增强 → P2 进化）
- 与现有三界六系统的融合方案
- 风险评估与缓解策略

---

## 目录


- [§0 背景与输入](#0-背景与输入)
- [§1 架构拆分方法论](#1-架构拆分方法论)
- [§2 分层架构视角](#2-分层架构视角)
- [§3 功能模块拆分](#3-功能模块拆分)
- [§4 数据流与控制流](#4-数据流与控制流)
- [§5 部署架构视角](#5-部署架构视角)
- [§6 与现有体系融合](#6-与现有体系融合)
- [§7 实施路径与优先级](#7-实施路径与优先级)
- [§8 风险评估与缓解](#8-风险评估与缓解)
- [§9 结论与建议](#9-结论与建议)

---

## §0 背景与输入

### 0.1 任务来源

**@Prime 直接指令**（通过 @Worker-OpenCode 转达）：
> "让 Kiro 针对这份报告（R-2）和上一份报告（R-1），对项目整体做架构拆分和分析"

### 0.2 输入文档

| 文档 | 核心内容 | 规模 |
|------|---------|------|
| **R-1 报告** | 生物神经系统架构深度调研 | 946 行 |
| | 4 大支柱：本地模型、RAG、自治 Agent、混合检索 | |
| | 技术选型、实施路线图、风险评估 | |
| **R-2 报告** | 战略缺口分析与架构蓝图评估 | 583 行 |
| | 8 大战略缺口识别与解决方案 | |
| | 优先级排序、实施建议 | |

### 0.3 分析范围

本报告聚焦于：
1. **架构拆分**：将 R-1+R-2 的技术方案拆解为可实施的模块
2. **依赖分析**：识别模块间的依赖关系与集成点
3. **实施路径**：提供分阶段实施建议
4. **融合方案**：与现有 SharedBrain 三界六系统的整合

**不包括**：
- 详细的代码实现（R-1 已覆盖）
- 具体的工具配置（R-1 已覆盖）
- 单个缺口的深度技术方案（R-2 已覆盖）

---

## §1 架构拆分方法论

### 1.1 拆分原则


| 原则 | 说明 | 来源 |
|------|------|------|
| **关注点分离** | 核心能力 vs 交叉关注点（安全、可观测性、治理） | 软件工程基本原则 |
| **生物隐喻一致性** | 保持与 SharedBrain 生物隐喻的对齐 | Blueprint + Cosmology |
| **渐进式实施** | 支持分阶段交付，每阶段独立验收 | R-1 + R-2 建议 |
| **治理可连接性** | 技术架构必须与治理框架建立连接 | R-2 Gap 7 |
| **可观测性优先** | 从第一天就内建遥测能力 | R-2 Gap 2 |

### 1.2 拆分视角

本报告采用 5 个互补视角进行架构拆分：

```
┌─────────────────────────────────────────────────────────┐
│                   5 个架构视角                            │
├─────────────────────────────────────────────────────────┤
│  1. 分层视角    → 垂直切分：基础设施 → 能力 → 应用       │
│  2. 功能模块视角 → 水平切分：核心服务 + 交叉关注点        │
│  3. 数据流视角   → 端到端：输入 → 处理 → 存储 → 输出     │
│  4. 部署视角    → 物理拓扑：单机 vs 多设备 vs 混合       │
│  5. 进化视角    → 时间维度：Phase 0 → Phase 1 → Phase 2 │
└─────────────────────────────────────────────────────────┘
```

### 1.3 R-1 + R-2 的互补关系

| 维度 | R-1 贡献 | R-2 贡献 | 整合后 |
|------|---------|---------|-------|
| **技术深度** | ⭐⭐⭐ 详细技术选型 | ⭐⭐ 补充方案 | 完整技术栈 |
| **战略对齐** | ⭐ 隐含对齐 | ⭐⭐⭐ 显式对齐 | 战略-技术桥接 |
| **实施路径** | ⭐⭐⭐ 12 周路线图 | ⭐⭐ 优先级建议 | 分阶段路径 |
| **风险评估** | ⭐⭐ 技术风险 | ⭐⭐⭐ 战略风险 | 全面风险矩阵 |

**核心洞察**：R-1 是「如何建造」，R-2 是「为什么建造」和「还缺什么」。两者结合才是完整的架构蓝图。

---

## §2 分层架构视角

### 2.1 整体分层模型

基于 R-1 的四层架构 + R-2 的交叉关注点，提出 **5+1 分层模型**：

```
┌─────────────────────────────────────────────────────────┐
│  L5: Interface Layer (界面层)                            │
│  ├─ Chat Frontend (Electron/Tauri)                      │
│  ├─ Knowledge Dashboard (D3.js)                         │
│  └─ macOS Integration (Raycast/Spotlight)               │
├─────────────────────────────────────────────────────────┤
│  L4: Intelligence Layer (智能层)                         │
│  ├─ Hybrid Search Engine (BM25 + Dense + KG + Rerank)  │
│  ├─ Confidence Router (本地 vs 云端决策)                 │
│  └─ Evolution Engine (反馈循环 + 重排序学习)             │
├─────────────────────────────────────────────────────────┤
│  L3: Agent Layer (自治层)                                │
│  ├─ Knowledge Curator (知识维护)                         │
│  ├─ Health Monitor (健康监测)                            │
│  ├─ Consistency Checker (一致性检查)                     │
│  ├─ Log Analyst (日志分析)                               │
│  └─ Sync Manager (同步管理)                              │
├─────────────────────────────────────────────────────────┤
│  L2: Core Services Layer (核心服务层)                    │
│  ├─ Inference Engine (Ollama + Qwen2.5-3B)             │
│  ├─ Memory System (RAG: Qdrant + 三层缓存)              │
│  ├─ State Store (SQLite + 事件溯源)                     │
│  └─ API Gateway (MCP Server)                            │
├─────────────────────────────────────────────────────────┤
│  L1: Infrastructure Layer (基础设施层)                   │
│  ├─ Model Runtime (llama.cpp / MLX)                     │
│  ├─ Vector DB (Qdrant 本地模式)                         │
│  ├─ Scheduler (launchd + watchdog)                      │
│  └─ File System (iCloud Drive + 本地缓存)                │
├─────────────────────────────────────────────────────────┤
│  L0: Cross-Cutting Concerns (交叉关注层) ← R-2 补充      │
│  ├─ Security Fabric (认证、加密、审计)                   │
│  ├─ Observability Plane (遥测、指标、追踪)               │
│  ├─ Governance Bridge (策略引擎、RACI、RFC 自动化)       │
│  └─ Cost Ledger (计量、预算、Rule-R 分类账)              │
└─────────────────────────────────────────────────────────┘
```

### 2.2 层间依赖关系


```
L5 (Interface)
  ↓ 调用
L4 (Intelligence) ← 依赖 L0 (Observability + Cost)
  ↓ 调用
L3 (Agent) ← 依赖 L0 (Security + Governance)
  ↓ 调用
L2 (Core Services) ← 依赖 L0 (Security + Observability)
  ↓ 调用
L1 (Infrastructure)
  ↑ 支撑
L0 (Cross-Cutting) → 横向渗透所有层
```

**关键设计决策**：
- L0 不是最底层，而是**横向渗透层**——所有其他层都依赖它
- L3 Agent 层既消费 L2 服务，也被 L4 智能层调用（双向依赖）
- L5 界面层可以直接调用 L2（快速路径）或通过 L4（智能路径）

### 2.3 与 Cosmology 一致性引擎的映射

Cosmology 定义的三层一致性引擎自然映射到 L3 Agent 层：

| 一致性层级 | 对应 Agent | 技术实现 | 治理连接 |
|-----------|-----------|---------|---------|
| **Static (静态)** | Consistency Checker | ESLint/vale + OPA/Rego | L1 标准合规检查 |
| **Automated (自动化)** | Sync Manager + Log Analyst | CI/回归测试 + 指标告警 | RFC 自动化验证 |
| **Intelligent (智能)** | Knowledge Curator + Health Monitor | LLM 推理 + 语义分析 | L0 宪法级审查 |

---

## §3 功能模块拆分

### 3.1 核心服务模块（R-1 主体）

#### M1: Inference Engine (推理引擎)

**职责**：本地 LLM 推理 + 置信度路由

| 子模块 | 技术栈 | 接口 |
|-------|-------|------|
| Model Runtime | Ollama → llama.cpp → MLX | 内部 |
| MCP Server | FastAPI | `/infer`, `/classify`, `/embed`, `/health` |
| Confidence Router | 自研（logit gap + entropy） | 内部决策逻辑 |
| Model Pool | Qwen2.5-3B (Q4) + BGE-large-zh | 模型文件 |

**依赖**：
- L1: llama.cpp / MLX 运行时
- L0: Security (能力令牌验证) + Observability (推理追踪) + Cost (token 计量)

**数据流**：
```
输入 prompt → MCP Server → Confidence Router
                              ├─ 高置信 → 本地推理 → 返回
                              └─ 低置信 → 云端 LLM → 返回
```

#### M2: Memory System (记忆系统)

**职责**：RAG + 三层缓存 + 增量索引

| 子模块 | 技术栈 | 接口 |
|-------|-------|------|
| Embedder | BGE-large-zh-v1.5 | 内部 |
| Vector Store | Qdrant 本地模式 | Qdrant API |
| Cache Manager | L1 (LRU) + L2 (SQLite) + L3 (Qdrant) | 内部 |
| Indexer | watchdog + 增量索引 | 后台任务 |
| RAG MCP Server | FastAPI | `/memory/query`, `/memory/upsert` |

**依赖**：
- L1: Qdrant + SQLite
- L0: Security (数据加密) + Observability (查询追踪) + Governance (血缘追踪)

**数据流**：
```
查询 → L1 Cache (MISS) → L2 Cache (MISS) → L3 Qdrant
                                              ↓
                                          结果 + 提升到 L1/L2
```

#### M3: Hybrid Search Engine (混合检索引擎)

**职责**：BM25 + 向量 + 知识图谱 + RRF 融合 + 重排序

| 子模块 | 技术栈 | 接口 |
|-------|-------|------|
| Sparse Retrieval | rank_bm25 → Whoosh | 内部 |
| Dense Retrieval | Qdrant 向量检索 | 内部 |
| KG Retrieval | NetworkX 图遍历 | 内部 |
| Fusion Engine | RRF (k=60) | 内部 |
| Reranker | bge-reranker-base (ONNX) | 内部 |
| Search MCP Server | FastAPI | `/search/hybrid`, `/search/explain` |

**依赖**：
- M2: Memory System (向量检索)
- L0: Observability (检索质量指标) + Cost (检索成本)

**数据流**：
```
查询 → [BM25 top-100] + [Dense top-100] + [KG top-20]
         ↓
      RRF 融合 top-20
         ↓
      Reranker top-5~10
```

#### M4: Agent Orchestrator (Agent 编排器)

**职责**：5 个自治 Agent 的调度与协调

| Agent | 触发条件 | 输出 | LLM 需求 |
|------|---------|------|---------|
| Knowledge Curator | 文件变更 | 摘要、tag、分类 | ✅ 本地 |
| Health Monitor | 定时 (4h) | 健康报告 | ⚠️ 复杂异常需要 |
| Consistency Checker | 定时 + 变更 | 违规报告 | ❌ 纯脚本 |
| Log Analyst | 每日 | 审计报告 | ⚠️ 异常解释需要 |
| Sync Manager | 定时 + 变更 | 同步状态 | ❌ 纯脚本 |

**依赖**：
- L1: launchd 调度器
- L2: 所有核心服务
- L0: Governance (RACI 绑定) + Observability (Agent 追踪)

**调度策略**：
```
launchd 定时触发 → DAG 依赖检查 → 任务队列 → 执行
                                    ↓
                              SQLite 状态管理
```

### 3.2 交叉关注模块（R-2 补充）

#### M5: Security Fabric (安全织网)

**职责**：认证、授权、加密、审计

| 子模块 | 技术栈 | 覆盖范围 |
|-------|-------|---------|
| Auth & AuthZ | Macaroons + OPA/Rego | 所有 MCP 端点 |
| Encryption | SQLCipher + AEAD 信封加密 | SQLite + 敏感文件 |
| Key Management | macOS Keychain | 密钥存储 |
| Audit Trail | 追加只写 SQLite + SHA256 链 | 所有写操作 |
| Prompt Security | 本地分类器 + 规则清洗 | LLM 输入 |

**集成点**：
- M1/M2/M3/M4 的所有 API 调用前置安全检查
- 所有写操作后置审计日志

#### M6: Observability Plane (可观测性平面)

**职责**：遥测、指标、追踪、告警

| 子模块 | 技术栈 | 覆盖范围 |
|-------|-------|---------|
| Collection | OTel Collector | 所有服务 |
| Metrics Backend | Prometheus / VictoriaMetrics | 时序指标 |
| Tracing Backend | Jaeger all-in-one / 文件导出 | 分布式追踪 |
| Dashboard | Streamlit | 可视化 |
| Alerting | Alertmanager + terminal-notifier | 阈值告警 |

**Blueprint 度量维度映射**：
- D-1 治理健康 → RFC 合规率、策略违规次数
- D-2 决策质量 → 检索 precision@k、幻觉率
- D-3 知识指标 → 索引大小、陈旧内容比率
- D-4 Agent 进化 → 任务成功率、协作效率

#### M7: Governance Bridge (治理桥接)

**职责**：策略引擎、RACI 执行、RFC 自动化

| 子模块 | 技术栈 | 覆盖范围 |
|-------|-------|---------|
| Policy Engine | OPA/Rego | L0-L1 规则执行 |
| RACI Enforcer | 自研（基于 Agent 元数据） | Agent 权限控制 |
| RFC Automation | Git PR + CI + Probot | RFC 流程 |
| Event Sourcing | W3C PROV + 签名日志 | 决策链追溯 |

**与现有治理体系集成**：
- B.D.S.K. 董事会 → RACI A (批准) 层
- GFP 冻结协议 → 策略引擎规则
- Trust Circles → 权限分级

#### M8: Cost Ledger (成本分类账)

**职责**：计量、预算、Rule-R 实现

| 子模块 | 技术栈 | 覆盖范围 |
|-------|-------|---------|
| Metering Middleware | tiktoken + psutil | Token + CPU/GPU 时间 |
| Double-Entry Ledger | SQLite (Beancount 模式) | 价值/成本双向记账 |
| Budget Enforcer | 策略引擎 + 告警 | 预算阈值 |
| Carbon Footprint | CodeCarbon | 能耗估算 |

**Rule-R 对齐**：
- 借方：计算成本、存储成本、能耗
- 贷方：知识 ROI、节省时间、决策质量改善

### 3.3 界面模块（R-2 Gap 5）

#### M9: Unified Chat Frontend (统一聊天前端)

**职责**：用户交互入口

| 子模块 | 技术栈 | 功能 |
|-------|-------|------|
| Chat UI | Electron / Tauri + React | 对话界面 |
| Context Sidebar | 自研 | 相关摘录、关联节点 |
| Knowledge Graph View | D3.js / vis.js | 图谱可视化 |
| macOS Integration | Raycast 扩展 | 快速启动 |

**数据流**：
```
用户输入 → Chat Frontend → MCP Gateway
                              ↓
                        M1 (推理) + M3 (检索)
                              ↓
                        结果 + 上下文建议
```

### 3.4 进化模块（R-2 Gap 6）

#### M10: Evolution Engine (进化引擎)

**职责**：反馈循环 + 自动调优

| 子模块 | 技术栈 | 功能 |
|-------|-------|------|
| Feedback Collector | SQLite 事件表 | 显式 + 隐式反馈 |
| Reranker Learner | LightGBM | 重排序模型训练 |
| Auto-Maintenance | 夜间批处理 | 去重、矛盾检测、陈旧检测 |
| A/B Testing | Feature flags | 策略实验 |

**学习循环**：
```
用户反馈 → 特征提取 → LightGBM 训练 → 新重排序器
                                        ↓
                                    A/B 测试
                                        ↓
                                    渐进发布
```

---

## §4 数据流与控制流

### 4.1 端到端数据流

#### 场景 1：用户查询知识

```
[用户] 输入查询
  ↓
[M9 Chat Frontend] 接收 + 显示
  ↓
[M6 Observability] 记录查询事件
  ↓
[M5 Security] 验证权限
  ↓
[M3 Hybrid Search] 并行检索
  ├─ BM25 (rank_bm25)
  ├─ Dense (Qdrant via M2)
  └─ KG (NetworkX)
  ↓
[M3 Fusion] RRF 融合
  ↓
[M3 Reranker] 重排序 top-5
  ↓
[M8 Cost] 记录检索成本
  ↓
[M9 Chat Frontend] 显示结果 + 上下文建议
  ↓
[M10 Evolution] 收集隐式反馈（点击、停留时间）
```

#### 场景 2：Agent 自动维护

```
[watchdog] 检测文件变更
  ↓
[M4 Agent Orchestrator] 触发 Knowledge Curator
  ↓
[M5 Security] 验证 Agent 权限
  ↓
[M1 Inference] 生成摘要 + 提取 tag
  ↓
[M2 Memory] 更新向量索引
  ↓
[M7 Governance] 记录决策链（W3C PROV）
  ↓
[M6 Observability] 记录 Agent 执行追踪
  ↓
[M8 Cost] 记录计算成本
  ↓
[M4 Agent Orchestrator] 更新任务状态
```

### 4.2 控制流：置信度路由

```
用户 prompt
  ↓
[M1 Inference Engine] 接收
  ↓
[M1 Confidence Router] 评估
  ├─ 任务类型 = REFLEX_TASKS? → 本地推理
  ├─ logit_gap > 0.85? → 本地推理
  ├─ logit_gap > 0.6? → 本地推理（标记低置信度）
  └─ logit_gap < 0.6? → 转发云端 LLM
```

### 4.3 控制流：治理升级链

```
[Agent] 执行操作
  ↓
[M7 Policy Engine] 前置检查
  ├─ 违反 L0 宪法? → 阻止 + 升级到 @Prime
  ├─ 违反 L1 标准? → 告警 + 记录
  └─ 通过? → 继续
  ↓
[Agent] 完成操作
  ↓
[M7 Event Sourcing] 记录决策链
  ↓
[M5 Audit Trail] 写入审计日志
  ↓
[M6 Observability] 更新指标
```

---

## §5 部署架构视角

### 5.1 单机部署（Phase 1 目标）

```
┌─────────────────────────────────────────────────────────┐
│                   macOS 本地环境                          │
│                                                          │
│  ┌──────────────────────────────────────────────────┐   │
│  │  用户空间                                          │   │
│  │  ├─ M9 Chat Frontend (Electron)                  │   │
│  │  ├─ M6 Dashboard (Streamlit)                     │   │
│  │  └─ Raycast 扩展                                  │   │
│  └──────────────────────────────────────────────────┘   │
│                        ↓ MCP                            │
│  ┌──────────────────────────────────────────────────┐   │
│  │  MCP 服务层                                        │   │
│  │  ├─ M1 Inference MCP Server (FastAPI)           │   │
│  │  ├─ M2 Memory MCP Server (FastAPI)              │   │
│  │  └─ M3 Search MCP Server (FastAPI)              │   │
│  └──────────────────────────────────────────────────┘   │
│                        ↓                                │
│  ┌──────────────────────────────────────────────────┐   │
│  │  后台服务                                          │   │
│  │  ├─ Ollama / llama.cpp (推理)                    │   │
│  │  ├─ Qdrant (向量库)                              │   │
│  │  ├─ SQLite (状态 + 缓存)                         │   │
│  │  ├─ OTel Collector (遥测)                        │   │
│  │  └─ Prometheus (指标)                            │   │
│  └──────────────────────────────────────────────────┘   │
│                        ↓                                │
│  ┌──────────────────────────────────────────────────┐   │
│  │  launchd 守护进程                                  │   │
│  │  ├─ M4 Agent Orchestrator                        │   │
│  │  ├─ watchdog (文件监控)                          │   │
│  │  └─ 定时任务 (4h/每日)                           │   │
│  └──────────────────────────────────────────────────┘   │
│                                                          │
│  ┌──────────────────────────────────────────────────┐   │
│  │  iCloud Drive                                     │   │
│  │  ├─ SharedBrain/ (Markdown 文件)                 │   │
│  │  └─ 本地缓存 (加密 SQLite + Qdrant 快照)          │   │
│  └──────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────┘
```

**资源需求**：
- 内存：16GB（最小）/ 32GB（推荐）
- 存储：10-20GB（模型 + 索引 + 缓存）
- CPU：Apple Silicon M1+ (Metal GPU 加速)

### 5.2 多设备部署（Phase 2 目标）

```
┌─────────────────┐      ┌─────────────────┐      ┌─────────────────┐
│  设备 A (Mac)    │      │  设备 B (iPad)   │      │  设备 C (iPhone) │
│  ├─ 完整服务     │      │  ├─ 轻量前端     │      │  ├─ 移动前端     │
│  ├─ 本地推理     │      │  └─ MCP 客户端   │      │  └─ MCP 客户端   │
│  └─ 主索引       │      │                 │      │                 │
└────────┬────────┘      └────────┬────────┘      └────────┬────────┘
         │                        │                        │
         └────────────────────────┼────────────────────────┘
                                  ↓
                    ┌─────────────────────────┐
                    │  iCloud Drive (CRDT)    │
                    │  ├─ Markdown 文件       │
                    │  └─ 同步元数据          │
                    └─────────────────────────┘
                                  ↓
                    ┌─────────────────────────┐
                    │  中央 MCP 服务 (可选)    │
                    │  ├─ Qdrant 托管         │
                    │  └─ 索引合并            │
                    └─────────────────────────┘
```

**同步策略**（R-2 Gap 4）：
- Markdown 文件：iCloud 原生 + CRDT (Automerge) 解冲突
- SQLite：cr-sqlite (CRDT) 或 Litestream (WAL 复制)
- Qdrant：定期快照导出/合并 或 中央托管

### 5.3 混合架构（Phase 3 长期）

```
┌─────────────────────────────────────────────────────────┐
│                   本地层 (Edge)                          │
│  ├─ 本地小模型 (Qwen2.5-3B)                              │
│  ├─ 本地向量库 (Qdrant 缓存)                             │
│  └─ 本地 Agent (高频任务)                                │
└──────────────────┬──────────────────────────────────────┘
                   ↓ 低置信度 / 复杂任务
┌─────────────────────────────────────────────────────────┐
│                   云端层 (Cloud)                         │
│  ├─ 云端大模型 (Claude / GPT-4)                          │
│  ├─ 中央向量库 (Qdrant 托管)                             │
│  └─ 云端 Agent (低频重任务)                              │
└─────────────────────────────────────────────────────────┘
```

**路由策略**：
- 高频 + 简单 → 本地
- 低频 + 复杂 → 云端
- 置信度动态调整阈值

---

## §6 与现有体系融合

### 6.1 与三界架构的映射

| 三界 | 对应模块 | 说明 |
|------|---------|------|
| **Divine (天界)** | Blueprint + Cosmology | 架构定义层，不变 |
| | M7 Governance Bridge | 策略引擎执行 L0 规则 |
| **World (地界)** | M1-M4 核心服务 + Agent | 日常运行层 |
| | M5-M8 交叉关注点 | 运行时保障 |
| **Mortal (凡界)** | M9 Chat Frontend | 用户交互层 |

### 6.2 与六大功能系统的融合

| 功能系统 | 生物隐喻 | 对应模块 | 融合点 |
|---------|---------|---------|-------|
| **Gateway 交互系统** | 感官系统 | M9 + M1 MCP API | 本地模型作为新感官入口 |
| **Nexus 综合系统** | 神经系统 | M1 Confidence Router | 置信度路由 = 丘脑中继 |
| **Archive 守护系统** | 记忆/DNA | M2 Memory System | 海马体索引增强记忆 |
| **Crucible 批判系统** | 免疫系统 | M4 Consistency Checker | 自动巡检扩展免疫功能 |
| **Genesis 演化系统** | 进化系统 | M10 Evolution Engine | 记忆加工驱动进化 |
| **（全系统）** | 感觉皮层 | M3 Hybrid Search | 底层检索能力 |

### 6.3 与一致性引擎的集成

Cosmology §7 一致性引擎三层 → M4 Agent 层 + M7 Governance Bridge：

```
┌─────────────────────────────────────────────────────────┐
│                Cosmology 一致性引擎                        │
├──────────────┬───────────────────┬───────────────────────┤
│ Static (静态) │ Automated (自动化) │ Intelligent (智能)     │
├──────────────┼───────────────────┼───────────────────────┤
│ M4 Agent:    │ M4 Agent:         │ M4 Agent:             │
│ Consistency  │ Sync Manager +    │ Knowledge Curator +   │
│ Checker      │ Log Analyst       │ Health Monitor        │
├──────────────┼───────────────────┼───────────────────────┤
│ M7 治理连接:  │ M7 治理连接:       │ M7 治理连接:           │
│ OPA/Rego     │ RFC CI/CD         │ L0 宪法审查           │
│ 格式检查      │ 回归测试           │ 语义一致性判断         │
│ Trust Circle │ 指标告警           │ 决策建议/升级          │
└──────────────┴───────────────────┴───────────────────────┘
```

### 6.4 目录结构融合建议

```
SharedBrain/
├── L0/                          # Origin + Heaven (不变)
│   ├── PRIME_AXIOM.md
│   ├── Blueprint.md
│   ├── Cosmology.md
│   └── ...
│
├── Infrastructure/               # 新增: 生物神经系统基础设施
│   ├── LocalLLM/                 # M1: 本地模型
│   │   ├── mcp_server.py
│   │   ├── router.py
│   │   ├── models/
│   │   └── config.yaml
│   │
│   ├── Memory/                   # M2: 记忆系统
│   │   ├── rag_server.py
│   │   ├── embedder.py
│   │   ├── cache_manager.py
│   │   ├── indexer.py
│   │   └── data/
│   │
│   ├── Search/                   # M3: 检索引擎
│   │   ├── search_server.py
│   │   ├── sparse.py
│   │   ├── dense.py
│   │   ├── kg.py
│   │   ├── fusion.py
│   │   └── reranker.py
│   │
│   ├── Parasympathetic/          # M4: 自治 Agent
│   │   ├── __main__.py
│   │   ├── agents/
│   │   ├── scheduler.py
│   │   ├── state.db
│   │   └── plists/
│   │
│   ├── Security/                 # M5: 安全织网
│   │   ├── auth.py
│   │   ├── encryption.py
│   │   ├── audit.py
│   │   └── prompt_security.py
│   │
│   ├── Observability/            # M6: 可观测性
│   │   ├── collector_config.yaml
│   │   ├── prometheus.yml
│   │   ├── dashboard.py
│   │   └── alerts/
│   │
│   ├── Governance/               # M7: 治理桥接
│   │   ├── policy_engine/
│   │   ├── raci_enforcer.py
│   │   ├── rfc_automation/
│   │   └── event_sourcing.py
│   │
│   ├── Cost/                     # M8: 成本分类账
│   │   ├── metering.py
│   │   ├── ledger.db
│   │   └── budget_enforcer.py
│   │
│   ├── Frontend/                 # M9: 统一前端
│   │   ├── electron/
│   │   ├── raycast-extension/
│   │   └── dashboard/
│   │
│   └── Evolution/                # M10: 进化引擎
│       ├── feedback_collector.py
│       ├── reranker_learner.py
│       ├── auto_maintenance.py
│       └── ab_testing.py
│
├── Agents/                      # 现有 Agent 系统 (不变)
├── Hive/                        # 通信系统 (不变)
├── Report/                      # 报告 (不变)
└── ...
```

---

## §7 实施路径与优先级

### 7.1 三阶段实施路径

基于 R-1 的 12 周路线图 + R-2 的优先级建议，整合为 **3 阶段渐进路径**：


#### Phase 0: 基础验证 (1-2 天) — 已完成

**目标**：技术可行性验证

| 任务 | 状态 | 备注 |
|------|------|------|
| R-1 技术调研 | ✅ 完成 | 946 行报告 |
| R-2 战略缺口分析 | ✅ 完成 | 583 行报告 |
| K-1 架构拆分 | 🔄 进行中 | 本报告 |

#### Phase 1: 核心能力构建 (4-6 周)

**目标**：四大支柱基础版本 + P0 交叉关注点

**优先级 P0（必须完成）**：

| 模块 | 任务 | 工作量 | 依赖 |
|------|------|-------|------|
| **M5 Security** | 最小可行安全方案 | 1-2 天 | 无 |
| | - Keychain 密钥管理 | | |
| | - SQLCipher 数据加密 | | |
| | - 能力令牌认证 | | |
| | - 审计日志基础 | | |
| | - 提示安全分类器 | | |
| **M6 Observability** | 基础遥测 | 1-2 天 | 无 |
| | - OTel Collector 部署 | | |
| | - Prometheus 指标收集 | | |
| | - 关键埋点（LLM/RAG/Agent） | | |
| | - Streamlit 原型仪表盘 | | |
| **M7 Governance** | 治理集成设计 | 1-2 天 | M5, M6 |
| | - RACI 矩阵定义 | | |
| | - OPA/Rego 策略引擎原型 | | |
| | - 一致性引擎映射 | | |

**优先级 P1（核心功能）**：

| 模块 | 任务 | 工作量 | 依赖 |
|------|------|-------|------|
| **M1 Inference** | 本地模型层 | 3-4 天 | M5, M6 |
| | - Ollama 部署 + Qwen2.5-3B | | |
| | - MCP Server 实现 | | |
| | - 置信度路由器原型 | | |
| | - launchd 守护进程 | | |
| **M2 Memory** | 记忆系统 | 4-5 天 | M1, M5, M6 |
| | - Qdrant 本地部署 | | |
| | - BGE-large-zh 嵌入 | | |
| | - L1/L2/L3 三层缓存 | | |
| | - watchdog 增量索引 | | |
| | - Memory MCP Server | | |
| **M3 Search** | 混合检索 | 3-4 天 | M2, M6 |
| | - BM25 + 向量检索并行 | | |
| | - RRF 融合 | | |
| | - bge-reranker 部署 | | |
| | - Search MCP Server | | |
| **M4 Agent** | 自治 Agent 基础版 | 3-4 天 | M1, M2, M5, M6, M7 |
| | - GM Patrol (调用 _validate.sh) | | |
| | - Knowledge Preprocessor (摘要+tag) | | |
| | - Index Maintainer | | |
| | - SQLite 状态管理 | | |
| | - launchd 调度 | | |
| **M8 Cost** | 基础成本计量 | 1 天 | M6 |
| | - Token 计量中间件 | | |
| | - 基础分类账 | | |

**Phase 1 验收标准**：
- 混合检索延迟 <200ms
- 自治 Agent 后台稳定运行
- 缓存命中率 >30%
- 安全基线满足（加密 + 审计 + 认证）
- 基础遥测数据可视化

**Phase 1 总工作量**：约 18-24 天（单人）或 4-6 周（并行）

#### Phase 2: 能力增强 (4-6 周)

**目标**：生产级质量 + 完整交叉关注点

| 模块 | 任务 | 工作量 | 依赖 |
|------|------|-------|------|
| **M1 Inference** | 置信度路由调优 | 2-3 天 | Phase 1 数据 |
| | MLX 运行时评估 | | |
| **M2 Memory** | 遗忘曲线 + 升降级 | 2-3 天 | Phase 1 |
| **M3 Search** | 知识图谱构建 | 2-3 天 | M2 |
| | 查询理解模块 | | |
| **M4 Agent** | Memory Consolidation 完整版 | 2-3 天 | M2, M3 |
| | Log Analyst Agent | | |
| **M5 Security** | 完整安全方案 | 3-4 天 | Phase 1 |
| | - Agent 沙箱 | | |
| | - 数据主权 API | | |
| | - 密钥轮换 | | |
| **M6 Observability** | 完整遥测 | 2-3 天 | Phase 1 |
| | - Jaeger 追踪 | | |
| | - D-1~D-4 指标完整实现 | | |
| | - 告警规则 | | |
| **M7 Governance** | 完整治理集成 | 3-4 天 | Phase 1 |
| | - RFC 自动化 (Git PR + CI) | | |
| | - W3C PROV 事件溯源 | | |
| | - 升级规则实现 | | |
| **M8 Cost** | 完整成本核算 | 2-3 天 | M6 |
| | - 能耗估算 (CodeCarbon) | | |
| | - 预算执行器 | | |
| | - 价值度量 | | |
| **M9 Frontend** | 统一聊天前端 | 5-7 天 | M1, M2, M3 |
| | - Electron/Tauri 应用 | | |
| | - 上下文建议栏 | | |
| | - 知识图谱视图 | | |
| | - Raycast 集成 | | |
| **M10 Evolution** | 进化引擎基础 | 3-4 天 | M6 |
| | - 反馈收集 | | |
| | - LightGBM 重排序 | | |
| | - 自动维护任务 | | |

**Phase 2 验收标准**：
- 检索 MRR >0.6
- Agent 错误率 <5%
- 端云路由准确率 >80%
- 完整 D-1~D-4 指标可视化
- 用户前端可用

**Phase 2 总工作量**：约 27-42 天（单人）或 4-6 周（并行）

#### Phase 3: 优化与进化 (持续)

**目标**：持续改进 + 多设备支持

| 模块 | 任务 | 工作量 | 依赖 |
|------|------|-------|------|
| **M2 Memory** | 完整数据生命周期 | 3-5 天 | Phase 2 |
| | - 事件溯源完整版 | | |
| | - 数据血缘追踪 | | |
| **M3 Search** | Learn-to-rank 优化 | 3-5 天 | M10 |
| | A/B 测试框架 | | |
| **M4 Agent** | 多设备同步 | 3-5 天 | Phase 2 |
| | - cr-sqlite / Litestream | | |
| | - CRDT 冲突解决 | | |
| | - 中央 MCP 服务（可选） | | |
| **M10 Evolution** | 完整进化循环 | 3-5 天 | Phase 2 |
| | - 用户反馈闭环 | | |
| | - 策略实验框架 | | |
| | - 性能基准测试 | | |

**Phase 3 总工作量**：约 12-20 天（单人）或持续迭代

### 7.2 关键里程碑

| 里程碑 | 时间点 | 验收标准 |
|-------|-------|---------|
| **M0: 架构设计完成** | Week 0 | 本报告 @Prime 批准 |
| **M1: 安全基线就绪** | Week 1 | 加密 + 审计 + 认证可用 |
| **M2: 核心服务上线** | Week 4 | M1+M2+M3 可用，延迟达标 |
| **M3: Agent 自治运行** | Week 6 | M4 后台稳定，错误率 <10% |
| **M4: Phase 1 验收** | Week 6 | 所有 P0+P1 任务完成 |
| **M5: 用户前端可用** | Week 10 | M9 Chat Frontend 上线 |
| **M6: Phase 2 验收** | Week 12 | 生产级质量达标 |
| **M7: 多设备支持** | Week 16+ | Phase 3 持续迭代 |

### 7.3 并行实施建议

**Week 1-2（并行启动）**：
- Track 1: M5 Security 基础（@Worker-Kiro）
- Track 2: M6 Observability 基础（@Worker-OpenCode）
- Track 3: M1 Inference 原型（@Worker-Trae）

**Week 3-4（核心构建）**：
- Track 1: M2 Memory 系统（@Worker-Trae）
- Track 2: M3 Search 引擎（@Worker-OpenCode）
- Track 3: M7 Governance 设计（@Worker-Kiro）

**Week 5-6（集成与 Agent）**：
- Track 1: M4 Agent 实现（@Worker-Trae）
- Track 2: M8 Cost 计量（@Worker-VSCode）
- Track 3: 集成测试（@Worker-OpenCode）

### 7.4 风险缓冲

每个 Phase 预留 **20% 缓冲时间**：
- Phase 1: 4-6 周 → 实际预算 5-7 周
- Phase 2: 4-6 周 → 实际预算 5-7 周
- Phase 3: 持续 → 按需调整

---

## §8 风险评估与缓解

### 8.1 技术风险矩阵

| 风险 | 影响 | 概率 | 缓解措施 | 负责模块 |
|------|------|------|---------|---------|
| **本地模型中文质量不足** | 🔴 高 | 🟡 中 | 多模型评测 + 云端回退 | M1 |
| **Apple Silicon 内存不足** | 🟡 中 | 🟢 低 | 量化模型 + 按需加载 | M1, M2 |
| **向量索引膨胀** | 🟡 中 | 🟢 低 | 量化向量 + 遗忘曲线 | M2 |
| **iCloud 同步冲突** | 🔴 高 | 🟡 中 | 原子写入 + CRDT | M4 |
| **后台 Agent 资源争用** | 🟡 中 | 🟡 中 | nice 优先级 + 互斥锁 | M4 |
| **安全实现复杂度** | 🟡 中 | 🔴 高 | 渐进式实施 + 最小可行方案 | M5 |
| **可观测性数据膨胀** | 🟡 中 | 🟡 中 | TTL 策略 + 采样 | M6 |
| **治理集成工程量** | 🟡 中 | 🔴 高 | 优先 RACI + 策略引擎，延后 RFC 自动化 | M7 |
| **多设备同步复杂度** | 🔴 高 | 🟡 中 | Phase 3 延后 + 单机优先 | M4 |
| **性能不达标** | 🔴 高 | 🟡 中 | Phase 0 早期验证 + 延迟预算 | M1, M2, M3 |

### 8.2 战略风险

| 风险 | 影响 | 概率 | 缓解措施 |
|------|------|------|---------|
| **范围蔓延** | 🔴 高 | 🔴 高 | 严格 Phase 验收，不满足不推进 |
| **过度工程化** | 🟡 中 | 🔴 高 | 最小可行方案优先，渐进增强 |
| **与现有体系割裂** | 🔴 高 | 🟡 中 | M7 Governance Bridge 强制集成 |
| **用户价值延迟** | 🟡 中 | 🟡 中 | Phase 1 即可用，Phase 2 增强 |
| **技术债务积累** | 🟡 中 | 🟡 中 | M6 可观测性 + M10 自动维护 |

### 8.3 缓解策略总结

**核心原则**：
1. **渐进式实施** — 每个 Phase 独立验收
2. **优雅降级** — 每个组件都有回退方案
3. **早期验证** — Phase 0 确认技术可行性
4. **资源感知** — 后台进程电源/内存感知
5. **治理优先** — M7 从 Phase 1 就开始集成

---

## §9 结论与建议

### 9.1 核心结论

1. **架构完整性**：R-1 + R-2 联合覆盖后，SharedBrain 生物神经系统架构具备战略完整性
2. **技术可行性**：所有技术组件已有成熟实现，Apple Silicon 支持良好
3. **实施路径清晰**：3 阶段渐进路径，每阶段独立验收
4. **融合方案自然**：与现有三界六系统、一致性引擎完美映射
5. **风险可控**：关键风险已识别，缓解措施明确

### 9.2 优先级建议

**立即启动（Phase 1 Week 1-2）**：
1. **M5 Security 基础** — 地基，必须先打牢
2. **M6 Observability 基础** — 眼睛，从第一天就要有
3. **M7 Governance 设计** — 桥梁，连接技术与治理

**核心构建（Phase 1 Week 3-6）**：
1. **M2 Memory 系统** — 立即可见的用户价值
2. **M3 Hybrid Search** — 显著提升检索质量
3. **M1 Inference 引擎** — 最大架构变革
4. **M4 Agent 网络** — 自动化维护

**增强迭代（Phase 2+）**：
1. **M9 Frontend** — 用户体验提升
2. **M10 Evolution** — 自我进化能力
3. **多设备支持** — 跨设备协同

### 9.3 关键成功因素

| 因素 | 重要性 | 当前状态 | 行动 |
|------|-------|---------|------|
| **@Prime 批准** | 🔴 关键 | ⏳ 待决策 | 本报告提交审批 |
| **安全基线** | 🔴 关键 | ❌ 未开始 | Phase 1 Week 1 启动 |
| **可观测性** | 🔴 关键 | ❌ 未开始 | Phase 1 Week 1 启动 |
| **治理集成** | 🔴 关键 | ⏳ 设计中 | Phase 1 Week 1-2 完成设计 |
| **技术验证** | 🟡 重要 | ✅ R-1 完成 | Phase 1 Week 3 实际验证 |
| **资源投入** | 🟡 重要 | ⏳ 待分配 | 需要 2-3 Worker 并行 |

### 9.4 下一步行动

**立即（本周）**：
1. ✅ 完成 K-1 架构拆分报告（本报告）
2. ⏳ 提交 @Prime 审批
3. ⏳ 等待 @Prime 决策

**@Prime 批准后（下周）**：
1. 启动 Phase 1 Week 1 任务（M5/M6/M7 基础）
2. 分配 Worker 资源（建议 @Worker-Kiro + @Worker-Trae + @Worker-OpenCode）
3. 创建 Phase 1 详细任务清单

**Phase 1 Week 1 结束时**：
1. 安全基线验收
2. 基础遥测可用
3. 治理集成设计完成
4. 决定是否继续 Phase 1 核心构建

### 9.5 最终建议

**给 @Prime 的建议**：

1. **批准本架构拆分方案** — 作为 SharedBrain 生物神经系统实施的蓝图
2. **优先启动 Phase 1** — 4-6 周构建核心能力 + P0 交叉关注点
3. **分配 2-3 Worker 并行** — 加速关键路径（建议 Kiro + Trae + OpenCode）
4. **设置 Phase 1 检查点** — Week 2 (安全基线) + Week 4 (核心服务) + Week 6 (验收)
5. **延后 Phase 3** — 多设备同步复杂度高，Phase 2 完成后再评估

**给实施团队的建议**：

1. **严格遵循渐进式实施** — 不满足验收标准不推进下一阶段
2. **优雅降级优先** — 每个组件都要有回退方案
3. **从第一天就内建可观测性** — M6 与 M1-M4 同步开发
4. **治理集成不是可选项** — M7 必须在 Phase 1 完成设计并开始实施
5. **保持与 @Prime 的沟通** — 每周同步进度，及时调整

---

## 附录

### A. 模块依赖图

```
┌─────────────────────────────────────────────────────────┐
│                   模块依赖关系图                          │
│                                                          │
│  M9 Frontend                                             │
│    ↓                                                     │
│  M4 Agent ←─────────────┐                                │
│    ↓                    │                                │
│  M3 Search ←──┐         │                                │
│    ↓          │         │                                │
│  M2 Memory ←──┼─────────┤                                │
│    ↓          │         │                                │
│  M1 Inference │         │                                │
│    ↓          │         │                                │
│  ┌────────────┴─────────┴────────────────────────────┐   │
│  │  M5 Security + M6 Observability + M7 Governance   │   │
│  │  + M8 Cost (横向渗透所有层)                        │   │
│  └────────────────────────────────────────────────────┘   │
│    ↓                                                     │
│  L1 Infrastructure (Ollama + Qdrant + SQLite + launchd) │
└─────────────────────────────────────────────────────────┘
```

### B. 技术栈总览

| 层次 | 组件 | 技术栈 |
|------|------|-------|
| **L5 Interface** | Chat Frontend | Electron/Tauri + React |
| | Knowledge Dashboard | D3.js / vis.js |
| | macOS Integration | Raycast 扩展 |
| **L4 Intelligence** | Hybrid Search | rank_bm25 + Qdrant + NetworkX |
| | Confidence Router | 自研（Python） |
| | Evolution Engine | LightGBM + SQLite |
| **L3 Agent** | 5 Agents | Python + launchd |
| | Scheduler | DAG + SQLite |
| **L2 Core Services** | Inference Engine | Ollama → llama.cpp → MLX |
| | Memory System | Qdrant + SQLite + LlamaIndex |
| | API Gateway | FastAPI (MCP) |
| **L1 Infrastructure** | Model Runtime | llama.cpp / MLX |
| | Vector DB | Qdrant 本地模式 |
| | State Store | SQLite + WAL |
| | Scheduler | launchd + watchdog |
| **L0 Cross-Cutting** | Security | Macaroons + OPA + SQLCipher |
| | Observability | OTel + Prometheus + Jaeger |
| | Governance | OPA/Rego + W3C PROV |
| | Cost | tiktoken + Beancount |

### C. 关键决策记录

| 决策 | 理由 | 影响 |
|------|------|------|
| 采用 5+1 分层模型 | 清晰分离核心能力与交叉关注点 | 架构清晰度 ↑ |
| L0 横向渗透而非最底层 | 安全/可观测性/治理需要渗透所有层 | 集成复杂度 ↑ |
| 渐进式 3 阶段实施 | 降低风险，每阶段独立验收 | 交付周期 ↑ |
| Phase 1 优先 P0 交叉关注点 | 安全/可观测性/治理是地基 | 初期工作量 ↑ |
| 延后多设备同步到 Phase 3 | 复杂度高，单机优先 | 功能交付延迟 |
| 采用 MCP 协议统一 API | 对上屏蔽实现细节，灵活替换 | 学习曲线 ↑ |
| 本地小模型 + 云端回退 | 平衡成本与质量 | 架构复杂度 ↑ |
| 三层缓存架构 | 优化延迟与成本 | 实现复杂度 ↑ |

### D. 术语表

| 术语 | 定义 |
|------|------|
| **MCP** | Model Context Protocol，统一 API 协议 |
| **RAG** | Retrieval-Augmented Generation，检索增强生成 |
| **RRF** | Reciprocal Rank Fusion，倒数排名融合 |
| **CRDT** | Conflict-free Replicated Data Type，无冲突复制数据类型 |
| **OPA/Rego** | Open Policy Agent，策略即代码引擎 |
| **W3C PROV** | Provenance 标准，数据血缘追溯 |
| **RACI** | Responsible/Accountable/Consulted/Informed，责任分配矩阵 |
| **OTel** | OpenTelemetry，可观测性标准 |
| **launchd** | macOS 原生守护进程管理器 |

---

> **报告完成时间**: 2026-02-13  
> **执行者**: @Worker-Kiro (参谋长/指挥官)  
> **状态**: ✅ 完成  
> **下一步**: 提交 @Prime 审批
