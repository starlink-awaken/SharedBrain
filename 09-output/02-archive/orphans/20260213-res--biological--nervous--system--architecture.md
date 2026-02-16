---
Status: 'ACTIVE'
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: '09-output/INDEX.md'
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: 'L4'
Constraint: 'REQUIRED'
Entropy: '输出分布熵 < 阈值 → 高置信'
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



# SharedBrain 生物神经系统架构深度调研报告


---



> **任务编号**: R-1  
> **执行者**: @Worker-OpenCode  
> **日期**: 2026-02-13  
> **状态**: ✅ 完成  
> **评审人**: @Worker-Claude @Worker-Kiro

---

## 目录

- [§0 概述](#0-概述)
- [§1 本地小模型 + 端云协同（脊髓/小脑/反射神经）](#1-本地小模型--端云协同脊髓小脑反射神经)
- [§2 RAG + 海马体记忆索引](#2-rag--海马体记忆索引)
- [§3 副交感自治 Agent 网络](#3-副交感自治-agent-网络)
- [§4 混合检索 + 重排序](#4-混合检索--重排序)
- [§5 SharedBrain 架构融合方案](#5-sharedbrain-架构融合方案)
- [§6 具体落地实施方案（分阶段路线图）](#6-具体落地实施方案分阶段路线图)
- [§7 技术选型对比矩阵](#7-技术选型对比矩阵)
- [§8 风险评估与缓解](#8-风险评估与缓解)
- [§9 结论与建议](#9-结论与建议)

---

## §0 概述

### 0.1 调研背景

SharedBrain 采用生物隐喻架构，拥有六大功能系统（骨骼肌肉/免疫/神经/记忆DNA/感官/进化）。当前系统以 Markdown 文件为基础，依赖人工导航和云端大模型处理所有认知任务。

**核心问题**: 所有智能处理都依赖「主脑」（云端 LLM），导致：
- 高频简单任务延迟高、成本高
- 记忆检索靠人工遍历文件系统
- 缺乏自动化后台维护能力
- 检索能力单一（仅文件名/路径）

### 0.2 调研目标

设计「分层混合智能」架构，实现端云协同的生物神经系统：

| 生物隐喻 | 技术对应 | 核心功能 |
|----------|---------|---------|
| 脊髓 + 小脑 + 反射神经 | 本地小模型 + MCP API | 高频反射性任务，无需调用主脑 |
| 海马体 | RAG + 多级缓存 | 记忆的快速存储与检索 |
| 副交感神经 | 自治 Agent 网络 | 自动巡检、知识预处理、记忆加工 |
| 感觉皮层 | 混合检索 + 重排序 | 多策略信息检索与排序 |

### 0.3 调研方法

- 4 个 Oracle 研究 Agent 并行执行深度调研
- 覆盖技术选型、架构设计、实施方案、风险评估
- 以 SharedBrain 现有架构（三界六系统）为融合锚点

---

## §1 本地小模型 + 端云协同（脊髓/小脑/反射神经）

### 1.1 核心理念

建立本地「反射弧」，让高频、低复杂度的任务在本地小模型上直接完成，对上层屏蔽实现细节，仅暴露 MCP 协议 API。类似于脊髓反射——膝跳反射不需要经过大脑皮层。

**任务分类**:
| 层级 | 类似生物结构 | 处理内容 | 延迟要求 |
|------|------------|---------|---------|
| L0 反射 | 脊髓反射弧 | 格式校验、模板填充、简单分类 | <100ms |
| L1 小脑 | 小脑协调 | 摘要生成、关键词提取、相似度计算 | <2s |
| L2 协同 | 丘脑中继 | 置信度不足时路由到云端主脑 | <30s |

### 1.2 运行时选型

| 运行时 | 优势 | 劣势 | 推荐场景 |
|-------|------|------|---------|
| **Ollama** | 一键部署、模型管理简单、REST API 即用 | 性能不如 llama.cpp 原生 | ⭐ 开发/原型阶段首选 |
| **llama.cpp** | 极致性能、GGUF 量化、Metal GPU 加速 | 需手动管理模型 | ⭐ 生产部署 |
| **MLX** | Apple 原生框架、M系列最大吞吐 | 生态年轻、模型格式转换 | 长期演进方向 |

**推荐路径**: Ollama（快速验证）→ llama.cpp（性能优化）→ MLX（长期）

### 1.3 模型选型

| 模型 | 参数量 | 中文能力 | 推理能力 | 内存需求(Q4) | 推荐度 |
|------|-------|---------|---------|-------------|-------|
| **Qwen2.5-3B** | 3B | ⭐⭐⭐ 最佳 | ⭐⭐ | ~2.5GB | ⭐⭐⭐ 首选 |
| Qwen2.5-7B | 7B | ⭐⭐⭐ 最佳 | ⭐⭐⭐ | ~5GB | 32GB+ 设备推荐 |
| Phi-3-mini | 3.8B | ⭐ | ⭐⭐⭐ 推理强 | ~2.8GB | 英文推理任务 |
| Gemma-2-2B | 2B | ⭐⭐ | ⭐⭐ | ~1.5GB | 极低资源场景 |
| Llama-3.2-3B | 3B | ⭐ | ⭐⭐ | ~2.5GB | 英文为主场景 |

**首选**: **Qwen2.5-3B**（中文能力最强，与 SharedBrain 中文语料最匹配）

### 1.4 MCP Server 设计

```
┌─────────────────────────────────────┐
│         MCP Server (FastAPI)         │
│                                      │
│  POST /infer   ← 推理请求            │
│  POST /classify ← 任务分类            │
│  POST /embed   ← 文本嵌入            │
│  GET  /health  ← 健康检查            │
│  POST /load    ← 加载模型            │
│  POST /unload  ← 卸载模型            │
│                                      │
│  ┌──────────────────────────────┐    │
│  │    Confidence Router          │    │
│  │  logit_gap > θ → 本地返回     │    │
│  │  logit_gap < θ → 转发云端     │    │
│  └──────────────────────────────┘    │
│                                      │
│  ┌──────────────────────────────┐    │
│  │    Model Pool                 │    │
│  │  Qwen2.5-3B (primary)        │    │
│  │  BGE-large-zh (embedding)    │    │
│  └──────────────────────────────┘    │
└─────────────────────────────────────┘
```

### 1.5 路由策略：置信度分流

```python
def route_request(prompt, task_type):
    # Step 1: 任务分类器快速判断
    if task_type in REFLEX_TASKS:  # 格式校验、模板填充等
        return local_infer(prompt)  # 直接本地处理
    
    # Step 2: 本地推理 + 置信度检查
    result = local_infer(prompt)
    confidence = calculate_confidence(result)  # logit gap / entropy
    
    if confidence > THRESHOLD_HIGH:  # >0.85
        return result  # 本地结果足够好
    elif confidence > THRESHOLD_LOW:  # >0.6
        return result  # 返回本地结果，标记"低置信度"
    else:
        return cloud_infer(prompt)  # 转发云端主脑
```

**置信度计算**:
- **Logit Gap**: top-1 与 top-2 token 概率差 > 阈值 → 高置信
- **Entropy**: 输出分布熵 < 阈值 → 高置信
- **Task Classifier**: 基于历史数据训练的轻量分类器，直接判断路由

### 1.6 Apple Silicon 资源规划

| 内存 | 可运行模型 | 建议配置 |
|------|----------|---------|
| 16GB | 1个 Q4 量化 3B 模型 | Qwen2.5-3B 单模型 |
| 32GB | 2-3个小模型并行 | Qwen2.5-3B + BGE-large-zh |
| 64GB | 多个 7B 模型 | Qwen2.5-7B + Qwen2.5-3B + BGE |

**部署方式**: macOS launchd 守护进程，开机自启，空闲时待机

---

## §2 RAG + 海马体记忆索引

### 2.1 核心理念

海马体是大脑的记忆索引器——它不存储记忆本身，而是维护一个索引，知道「什么记忆在哪里」。RAG + 多级缓存实现了这个功能：快速定位知识位置，按需加载完整内容。

### 2.2 RAG 框架选型

| 框架 | 优势 | 劣势 | 推荐度 |
|-----|------|------|-------|
| **LlamaIndex** | 文档索引抽象好、单用户友好 | 抽象层较厚 | ⭐⭐⭐ 首选 |
| LangChain | 强 orchestration/agent | 文档索引非核心 | ⭐⭐ 备选 |
| Haystack | 企业级、管道架构 | 过重 | ⭐ |
| 自研 | 完全可控 | 开发量大 | 长期方向 |

### 2.3 Embedding 模型选型

| 模型 | 维度 | 中文能力 | 大小 | 推荐度 |
|-----|------|---------|------|-------|
| **BGE-large-zh-v1.5** | 1024 | ⭐⭐⭐ 最佳 | ~1.3GB | ⭐⭐⭐ 首选 |
| M3E-large | 768 | ⭐⭐⭐ | ~400MB | ⭐⭐ 轻量备选 |
| multilingual-e5-large | 1024 | ⭐⭐⭐ | ~1.3GB | ⭐⭐ 多语言场景 |
| all-MiniLM-L12-v2 | 384 | ⭐ | ~120MB | 快速原型 |

### 2.4 向量数据库选型

| 数据库 | 优势 | 劣势 | 推荐度 |
|-------|------|------|-------|
| **Qdrant** | Payload 过滤强、稳定、Apple Silicon 友好 | 需运行服务进程 | ⭐⭐⭐ 主选 |
| ChromaDB | 超易用、Python 原生 | 复杂过滤/大规模性能差 | ⭐⭐ 原型 |
| FAISS | 最快相似度计算 | 无内建 metadata filtering | ⭐ 组件 |
| LanceDB | Arrow/Parquet IO 优化 | 生态快速变化 | ⭐ 长期 |

### 2.5 海马体三层缓存架构

```
┌─────────────────────────────────────────────────────┐
│                   查询请求                            │
└──────────────────────┬──────────────────────────────┘
                       ▼
┌─────────────────────────────────────────────────────┐
│  L1 Hot Cache (内存 LRU)                             │
│  TTL: 30-300s | 延迟: <10ms                          │
│  内容: 最近查询 top-k chunks、预生成 summary、         │
│       query embedding 缓存                           │
│  实现: Python dict + heapq/lru_cache                 │
└──────────────┬───────────────────┬──────────────────┘
               │ MISS              │ HIT → 返回
               ▼                   │
┌─────────────────────────────────────────────────────┐
│  L2 Warm Cache (SQLite/LMDB)                         │
│  TTL: 数小时 | 延迟: <50ms                            │
│  内容: chunk_id → summary → quantized embedding →    │
│       访问统计 (count, last_access, score)            │
│  实现: SQLite WAL mode + 量化向量存储                  │
└──────────────┬───────────────────┬──────────────────┘
               │ MISS              │ HIT → 返回 + 提升L1
               ▼                   │
┌─────────────────────────────────────────────────────┐
│  L3 Cold Storage (Qdrant)                            │
│  延迟: <200ms                                        │
│  内容: Full embeddings + payload (全文、metadata、     │
│       文件位置、frontmatter、outbound links)          │
│  实现: Qdrant 本地模式                                │
└─────────────────────────────────────────────────────┘
```

### 2.6 升降级策略

**评分公式**:
```
score = w1 × recency + w2 × log(1 + access_count) - w3 × age_hours × decay_rate
```

**遗忘曲线**:
```
f(t) = e^(-λt), λ = ln2/168  (半衰期 7 天)
```
- 可与主题权重叠加（用户 pin 的主题半衰期 ×3）
- 手动 pin 的记忆不衰减

### 2.7 Markdown 分块策略

```
文档 → mistletoe AST 解析 → Header 层级切分 (H1/H2/H3)
                                    ↓
                        每 chunk 400-800 tokens
                        重叠 50-100 tokens
                                    ↓
                    小片段合并 | 超大段递归分割 + 上下文摘要
                                    ↓
                    保留元数据: 文件路径、header 路径、
                    frontmatter tags、last_modified、outbound links
```

### 2.8 增量索引

```
watchdog 监听文件变化 → 事件去抖 (500ms)
                           ↓
                SHA256 哈希差异检测
                           ↓
            仅变更文件触发 re-chunk → re-embed → upsert
                           ↓
            批量处理 (每 50 chunks 一批)
            SQLite 事务日志支持回滚
```

### 2.9 存储估算

| 规模 | 文本量 | Chunks 数 | 向量存储 | 总存储 |
|-----|-------|----------|---------|-------|
| 500 篇 md | 5-50MB | 1.5k-10k | 50-100MB | ~200MB |
| 5000 篇 md | 50-500MB | 15k-100k | 500MB-1GB | ~2GB |

### 2.10 MCP 接口

| 端点 | 功能 | 参数 |
|-----|------|------|
| `POST /memory/query` | 语义检索 | q, filters, k, cache_hint |
| `POST /memory/upsert` | 写入/更新记忆 | doc_id, path, content, metadata |
| `POST /memory/invalidate` | 使缓存失效 | doc_id 或 path |
| `GET /memory/stats` | 系统状态 | hit_rate, l1/l2/l3_sizes, latencies |

---

## §3 副交感自治 Agent 网络

### 3.1 核心理念

副交感神经不受大脑意识直接控制，依赖本能运作。对应到 SharedBrain，就是一组自动运行的后台 Agent，负责系统维护和知识加工——用户无需关注，系统自行保持健康。

### 3.2 五大自治 Agent

```
┌─────────────────────────────────────────────────────────┐
│              Parasympathetic Agent Fleet                  │
│                                                          │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐                │
│  │ GM Patrol │ │Knowledge │ │ Memory   │                │
│  │  巡检      │ │Preproc.  │ │Consolid. │                │
│  │ 每4h+变更  │ │ 文件变更  │ │ 每日+批量 │                │
│  └────┬─────┘ └────┬─────┘ └────┬─────┘                │
│       │            │            │                        │
│  ┌────┴─────┐ ┌────┴─────┐                              │
│  │   Log    │ │  Index   │                              │
│  │ Analyst  │ │Maintainer│                              │
│  │  每日     │ │ 定时+变更 │                              │
│  └──────────┘ └──────────┘                              │
│                                                          │
│  调度: launchd + watchdog | 状态: SQLite | 协调: DAG     │
└─────────────────────────────────────────────────────────┘
```

#### Agent 1: GM Patrol（巡检 Agent）

| 属性 | 值 |
|-----|-----|
| 触发 | 每 4 小时 + 文件变更事件 |
| 功能 | 调用 `_validate.sh` 契约检查、链接有效性验证、孤立文档检测、结构异常发现 |
| 输出 | 健康报告 → Bulletin + GLOBAL_TODO |
| LLM 需求 | ❌ 纯脚本 |

#### Agent 2: Knowledge Preprocessor（知识预处理 Agent）

| 属性 | 值 |
|-----|-----|
| 触发 | 文件变更事件（watchdog） |
| 功能 | 自动摘要生成、tag/关键词提取、分类建议、frontmatter 自动富化 |
| 输出 | 更新文档 frontmatter + 索引元数据 |
| LLM 需求 | ✅ 需要本地小模型（摘要、分类） |

#### Agent 3: Memory Consolidation（记忆加工 Agent）

| 属性 | 值 |
|-----|-----|
| 触发 | 每日 + 批量变更后 |
| 功能 | 交叉引用发现、知识图谱构建/更新、近似重复检测、关系推断、重要性评分 |
| 输出 | 知识图谱更新 + 重要性排序 |
| LLM 需求 | ✅ 关系推断需要 LLM |

**重要性评分公式**:
```
importance = freq × recency × link_count
```

#### Agent 4: Log Analyst（日志分析 Agent）

| 属性 | 值 |
|-----|-----|
| 触发 | 每日 |
| 功能 | 解析 Agent 操作日志、任务完成率追踪、异常模式检测、健康报告生成 |
| 输出 | 周期性健康报告 + 异常告警 |
| LLM 需求 | ⚠️ 复杂异常解释需要 LLM，基础统计纯脚本 |

#### Agent 5: Index Maintainer（索引维护 Agent）

| 属性 | 值 |
|-----|-----|
| 触发 | 定时 + 文件变更后 |
| 功能 | 向量索引更新/重建、缓存预热、索引性能优化 |
| 输出 | 索引状态报告 |
| LLM 需求 | ❌ 纯脚本 + API 调用 |

### 3.3 调度与协调架构

**launchd 配置** (macOS 原生):
```xml
<!-- com.sharedbrain.parasympathetic.plist -->
<key>ProgramArguments</key>
<array>
    <string>/path/to/venv/bin/python</string>
    <string>-m</string>
    <string>sharedbrain</string>
    <string>--agent</string>
    <string>all</string>
</array>
<key>StartInterval</key>
<integer>14400</integer>  <!-- 4小时 -->
<key>WatchPaths</key>
<array>
    <string>/path/to/SharedBrain</string>
</array>
<key>Nice</key>
<integer>10</integer>  <!-- 低优先级 -->
<key>ThrottleInterval</key>
<integer>600</integer>  <!-- 最小间隔10分钟 -->
```

**DAG 依赖**:
```
文件变更 → Knowledge Preprocessor → Index Maintainer
                                  → Memory Consolidation (延迟批处理)
定时触发 → GM Patrol (独立)
        → Log Analyst (独立)
```

### 3.4 资源管理策略

| 策略 | 实现 |
|------|------|
| CPU 限制 | `nice -n 10` 运行 |
| 电源感知 | `pmset -g batt` 检测，电池模式暂停 |
| 空闲检测 | `ioreg HIDIdleTime` > 5min 才运行重任务 |
| iCloud 冲突 | 原子写入 + `.lock` 文件 |
| 内存控制 | 每个 Agent 进程内存上限监控 |

### 3.5 LLM 策略

| 维度 | 策略 |
|------|------|
| 需要 LLM 的任务 | 摘要、分类、关系推断、复杂异常解释 |
| 纯脚本的任务 | SHA/mtime 检查、链接解析、embedding API 调用、统计聚合 |
| 批处理 | 积累 n 个文档或等待 T 秒后批量发送，减少冷启动 |
| 降级回退 | LLM 不可用时：extractive summary（首段 + sentence-rank）、TF-IDF 关键词 |

### 3.6 SQLite Schema 核心表

```sql
CREATE TABLE documents (
    id TEXT PRIMARY KEY,
    path TEXT UNIQUE,
    mtime REAL,
    sha256 TEXT,
    frontmatter JSON,
    last_indexed REAL
);

CREATE TABLE tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    agent TEXT,
    type TEXT,
    status TEXT DEFAULT 'pending',  -- pending/running/done/failed
    created REAL,
    attempts INTEGER DEFAULT 0,
    depends_on TEXT,  -- JSON array of task IDs
    meta JSON
);

CREATE TABLE agents (
    name TEXT PRIMARY KEY,
    last_run REAL,
    status TEXT,
    heartbeat REAL
);

CREATE TABLE logs (
    ts REAL,
    agent TEXT,
    level TEXT,
    message TEXT,
    meta JSON
);
```

### 3.7 通信协议

Agent 发现的问题通过现有 SharedBrain 通信基础设施传递：
- **低优先级**: 写入 `Hive/Bulletin.md`
- **高优先级**: 写入 `Hive/Inbox/Worker-*.md`
- **紧急**: 更新 `GLOBAL_TODO.md` + 系统通知

**升级策略**:
- 24h 内错误率 > 10% → 高优先级 alert 并暂停相关 Agent
- 结构性问题（文件缺失/格式错误）→ 自动修复
- 语义冲突 → 标记待人工确认

---

## §4 混合检索 + 重排序

### 4.1 核心理念

单一检索方式（纯关键词或纯向量）都有盲区。混合检索如同大脑同时动用视觉、听觉、触觉多个感官通道来识别物体——多策略并行，互补增强。

### 4.2 检索策略全景

```
              查询输入
                │
        ┌───────┼───────┐
        ▼       ▼       ▼
    ┌──────┐ ┌──────┐ ┌──────┐
    │ BM25 │ │Dense │ │ KG   │
    │稀疏检索│ │密集检索│ │图谱检索│
    │top-100│ │top-100│ │top-20 │
    └──┬───┘ └──┬───┘ └──┬───┘
       │        │        │
       └────────┼────────┘
                ▼
        ┌──────────────┐
        │  RRF 融合     │
        │  k=60         │
        │  top-20       │
        └──────┬───────┘
               ▼
        ┌──────────────┐
        │ Cross-Encoder │
        │   Reranker    │
        │   top-5~10    │
        └──────┬───────┘
               ▼
            最终结果
```

### 4.3 稀疏检索 (BM25)

| 方案 | 优势 | 推荐度 |
|-----|------|-------|
| **rank_bm25** | 纯 Python、小数据集最快 | ⭐⭐⭐ 原型首选 |
| Whoosh | 内建倒排索引、可持久化 | ⭐⭐ 生产推荐 |
| Elasticsearch | 功能最全 | ⭐ 过重 |

**中文分词**: pkuseg（精度高）或 jieba（速度快）

### 4.4 密集检索（向量搜索）

| 模型 | C-MTEB 排名 | 维度 | 推荐度 |
|-----|------------|------|-------|
| **BGE-large-zh-v1.5** | Top-3 | 1024 | ⭐⭐⭐ 首选 |
| M3E-large | Top-10 | 768 | ⭐⭐ 中英混合备选 |
| multilingual-e5-large | Top-5 多语言 | 1024 | ⭐⭐ 多语言场景 |

**相似度**: cosine（归一化后等价于 dot product）

### 4.5 知识图谱检索

- **工具**: NetworkX（内存图，足够 5000 节点规模）
- **流程**: 实体链接 → 图遍历 → 多跳推理
- **场景**: "和 X 相关的所有主题" → 从 X 节点出发 1-2 hop 遍历
- **存储**: pickle 序列化到本地

### 4.6 RRF 融合策略

**Reciprocal Rank Fusion**:
```
score(doc) = Σ 1/(k + rank_i(doc))
```
- `k = 60`（经典值，平衡 head vs tail）
- 简单鲁棒，不需要分数归一化
- 无需训练数据

**备选**:
- 加权线性组合：`score = α × bm25_score + β × dense_score + γ × kg_score`
- Learn-to-rank：LightGBM/RankNet（需标注数据，长期方向）

### 4.7 重排序模型

| 模型 | 类型 | 大小 | 推荐度 |
|-----|------|------|-------|
| **bge-reranker-base** | Cross-encoder | ~300MB | ⭐⭐⭐ 首选 |
| bge-reranker-v2-m3 | Cross-encoder | ~560MB | ⭐⭐ 高精度 |
| bce-reranker-base_v1 | Cross-encoder | ~300MB | ⭐⭐ 备选 |

**本地化部署**: 导出 ONNX → onnxruntime 或 CoreMLTools 转换

**K/N 配置**: 融合后 rerank top-K=20 → 返回 top-N=5~10

### 4.8 查询理解

| 环节 | 技术 |
|------|------|
| 查询扩展 | 同义词注入（本地同义词表）、相关词添加 |
| 查询分解 | 复杂查询拆分为子查询（LLM 辅助） |
| 查询分类 | 事实型/探索型/导航型 → 不同检索策略 |
| 中文预处理 | 分词、停用词移除、实体识别 |

### 4.9 延迟预算

| 阶段 | 延迟目标 | 累计 |
|------|---------|------|
| 查询理解 | <5ms | 5ms |
| BM25 召回 | <20ms | 25ms |
| 向量检索 | <30ms | 55ms |
| RRF 融合 | <5ms | 60ms |
| Cross-encoder rerank (20条) | <100ms | 160ms |
| **总计** | **<200ms** | ✅ |

### 4.10 评估体系

- **指标**: MRR, NDCG@5/10, Recall@50, Precision@5
- **标注集**: 50-200 条 query + 人工相关性标注（后期积累）
- **在线信号**: 点击/打开/停留时间 → 弱监督标签
- **A/B 测试**: 随机路由两套权重，对比 2 周

---

## §5 SharedBrain 架构融合方案

### 5.1 生物隐喻映射

SharedBrain 已有六大功能系统，生物神经系统架构的四大支柱自然映射到现有体系：

```
┌─────────────────────────────────────────────────────────────┐
│                    SharedBrain 三界 + 生物神经系统              │
│                                                              │
│  ┌─────────────────────────────────────────────────────┐    │
│  │                    Origin (起源界)                     │    │
│  │    SOUL.md → 指导所有系统行为                           │    │
│  └─────────────────────────────────────────────────────┘    │
│                                                              │
│  ┌─────────────────────────────────────────────────────┐    │
│  │                   Heaven (天界)                        │    │
│  │    Blueprint + Cosmology → 架构定义                     │    │
│  │                                                        │    │
│  │    ★ Pillar 1 路由策略定义在此层                         │    │
│  │    ★ Pillar 4 检索策略配置在此层                         │    │
│  └─────────────────────────────────────────────────────┘    │
│                                                              │
│  ┌─────────────────────────────────────────────────────┐    │
│  │                    Earth (地界)                        │    │
│  │    具体实现 + 日常运行                                   │    │
│  │                                                        │    │
│  │    ★ Pillar 1 本地模型实例运行在此                       │    │
│  │    ★ Pillar 2 RAG 索引/缓存运行在此                     │    │
│  │    ★ Pillar 3 自治 Agent 运行在此                       │    │
│  │    ★ Pillar 4 检索引擎运行在此                          │    │
│  └─────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────┘
```

### 5.2 六大功能系统映射

| 功能系统 | 生物隐喻 | 对应支柱 | 融合点 |
|---------|---------|---------|-------|
| **Gateway 交互系统** | 感官系统 | Pillar 1 MCP API | 本地模型 MCP Server 作为新的感官入口 |
| **Nexus 综合系统** | 神经系统 | Pillar 1 路由层 | 置信度路由器作为"丘脑中继"，决定本地还是云端处理 |
| **Archive 守护系统** | 记忆/DNA | Pillar 2 RAG + 缓存 | 海马体索引增强现有记忆系统 |
| **Crucible 批判系统** | 免疫系统 | Pillar 3 GM Patrol | 自动巡检扩展免疫/批判功能 |
| **Genesis 演化系统** | 进化系统 | Pillar 3 Memory Consolidation | 记忆加工驱动知识进化 |
| **（全系统）** | 感觉皮层 | Pillar 4 混合检索 | 作为底层能力，支撑所有系统的信息检索需求 |

### 5.3 与一致性引擎融合

SharedBrain 的一致性引擎三层架构（Cosmology §7）完美对接副交感神经系统：

| 一致性层级 | 副交感对接 |
|-----------|----------|
| Layer 1: 静态契约 (`_contract.md`) | GM Patrol 自动执行 `_validate.sh` |
| Layer 2: 自动化验证 | Knowledge Preprocessor + Index Maintainer |
| Layer 3: 智能一致性 | Memory Consolidation 的关系推断和冲突检测 |

### 5.4 数据流架构

```
用户/Agent 输入
      │
      ▼
┌─────────────────┐
│  Gateway (MCP)   │ ← Pillar 1: MCP Server 统一入口
└────────┬────────┘
         │
    ┌────┴────┐
    ▼         ▼
┌──────┐  ┌──────┐
│本地LLM│  │云端LLM│ ← Pillar 1: 置信度路由
│Qwen3B│  │Claude │
└──┬───┘  └──┬───┘
   │         │
   └────┬────┘
        ▼
┌─────────────────┐
│  Hybrid Search   │ ← Pillar 4: 混合检索
│  BM25+Dense+KG   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Memory System   │ ← Pillar 2: 三层缓存
│  L1→L2→L3        │
└────────┬────────┘
         │
    ┌────┴────┐ (后台异步)
    ▼         ▼
┌──────┐  ┌──────┐
│巡检   │  │知识   │ ← Pillar 3: 副交感 Agent
│预处理 │  │加工   │
└──────┘  └──────┘
```

### 5.5 目录结构融合

```
SharedBrain/
├── L0/                          # Origin + Heaven (不变)
├── Infrastructure/               # 新增: 基础设施层
│   ├── LocalLLM/                 # Pillar 1: 本地模型
│   │   ├── mcp_server.py         # MCP Server (FastAPI)
│   │   ├── router.py             # 置信度路由器
│   │   ├── models/               # 模型文件 (Qwen2.5-3B 等)
│   │   └── config.yaml           # 模型配置
│   ├── Memory/                   # Pillar 2: 记忆系统
│   │   ├── rag_server.py         # RAG MCP Server
│   │   ├── embedder.py           # 向量化引擎
│   │   ├── cache_manager.py      # 三层缓存管理
│   │   ├── indexer.py            # 增量索引器
│   │   └── data/                 # 向量库 + SQLite
│   ├── Search/                   # Pillar 4: 检索引擎
│   │   ├── search_server.py      # 搜索 MCP Server
│   │   ├── sparse.py             # BM25 检索
│   │   ├── dense.py              # 向量检索
│   │   ├── kg.py                 # 图谱检索
│   │   ├── fusion.py             # RRF 融合
│   │   └── reranker.py           # 重排序
│   └── Parasympathetic/          # Pillar 3: 自治 Agent
│       ├── __main__.py           # 调度入口
│       ├── agents/               # 5 个 Agent 实现
│       ├── scheduler.py          # DAG 调度器
│       ├── state.db              # SQLite 状态
│       └── plists/               # launchd 配置
├── Agents/                      # 现有 Agent 系统 (不变)
├── Hive/                        # 通信系统 (不变)
├── Report/                      # 报告 (不变)
└── ...
```

---

## §6 具体落地实施方案（分阶段路线图）

### Phase 0: 基础验证 (1-2 天)

**目标**: 最小可行验证，确认技术栈可行性

| 任务 | 产出 | 耗时 |
|------|------|------|
| 安装 Ollama + Qwen2.5-3B | 本地推理可用 | 30min |
| 简单 FastAPI MCP wrapper | `/infer` 端点可调用 | 2h |
| ChromaDB + BGE embedding 原型 | 10 篇 md 可语义检索 | 3h |
| BM25 基线 | rank_bm25 可检索 | 1h |
| 端到端验证 | 输入问题→返回相关文档 | 1h |

**验收标准**: 能输入自然语言问题，从 SharedBrain 文档中返回相关段落

### Phase 1: 核心能力构建 (1-2 周)

**目标**: 四大支柱基础版本可用

#### 1.1 本地模型层 (Pillar 1)
- [ ] MCP Server 完整实现（/infer, /classify, /embed, /health）
- [ ] 置信度路由器原型（logit gap 阈值）
- [ ] launchd 守护进程配置
- [ ] 模型切换支持（Qwen2.5-3B ↔ 7B）

#### 1.2 记忆系统 (Pillar 2)
- [ ] Qdrant 本地部署 + 全量索引构建
- [ ] L1/L2/L3 三层缓存实现
- [ ] watchdog 增量索引
- [ ] 遗忘曲线 + 升降级逻辑
- [ ] Memory MCP Server

#### 1.3 混合检索 (Pillar 4)
- [ ] BM25 + 向量检索并行
- [ ] RRF 融合实现
- [ ] bge-reranker 本地部署 (ONNX)
- [ ] Search MCP Server

#### 1.4 自治 Agent (Pillar 3)
- [ ] GM Patrol 基础版（调用 _validate.sh）
- [ ] Knowledge Preprocessor（摘要 + 关键词）
- [ ] Index Maintainer（增量索引调度）
- [ ] SQLite 状态管理
- [ ] launchd 调度配置

**验收标准**: 
- 混合检索延迟 <200ms
- 自治 Agent 后台运行稳定
- 缓存命中率 >30%

### Phase 2: 能力增强 (2-4 周)

**目标**: 生产级质量，完整功能

| 任务 | 支柱 |
|------|------|
| 置信度路由器调优（收集数据优化阈值） | P1 |
| MLX 运行时评估与迁移 | P1 |
| 知识图谱构建 (NetworkX) | P2+P4 |
| Memory Consolidation Agent 完整版 | P3 |
| Log Analyst Agent | P3 |
| 查询理解模块（扩展、分解、分类） | P4 |
| 评估数据集建设（50+ query 标注） | P4 |
| Dashboard（可选，Flask 简易版） | P3 |

**验收标准**: 
- 检索 MRR >0.6
- 自治 Agent 错误率 <5%
- 端云路由准确率 >80%

### Phase 3: 优化与进化 (持续)

| 任务 | 支柱 |
|------|------|
| Learn-to-rank 融合权重优化 | P4 |
| A/B 测试框架 | P4 |
| 用户反馈闭环（点击信号 → 检索优化） | P4 |
| 多模型协同（专家混合） | P1 |
| 跨设备同步策略 | 全局 |
| 性能基准测试与持续监控 | 全局 |

### 资源总估算

| 阶段 | 工作量 | 产出 |
|------|-------|------|
| Phase 0 | 1-2 天 | 技术可行性验证 |
| Phase 1 | 1-2 周 | 四支柱基础版 |
| Phase 2 | 2-4 周 | 生产级完整版 |
| Phase 3 | 持续 | 优化迭代 |

---

## §7 技术选型对比矩阵

### 7.1 运行时 / 推理引擎

| 维度 | Ollama | llama.cpp | MLX | vLLM |
|------|--------|-----------|-----|------|
| 易用性 | ⭐⭐⭐ | ⭐⭐ | ⭐⭐ | ⭐ |
| 性能 | ⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐ |
| Apple Silicon | ✅ Metal | ✅ Metal | ✅ 原生 | ❌ CUDA |
| 模型管理 | 内建 | 手动 | 手动 | 内建 |
| 推荐阶段 | 开发/原型 | 生产 | 长期 | 服务器 |

### 7.2 Embedding 模型

| 维度 | BGE-large-zh | M3E-large | multilingual-e5 | MiniLM-L12 |
|------|-------------|-----------|-----------------|------------|
| 中文能力 | ⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐ | ⭐ |
| 模型大小 | 1.3GB | 400MB | 1.3GB | 120MB |
| C-MTEB | Top-3 | Top-10 | Top-5 | - |
| 推荐度 | ⭐⭐⭐ 首选 | ⭐⭐ 轻量 | ⭐⭐ 多语言 | 快速原型 |

### 7.3 向量数据库

| 维度 | Qdrant | ChromaDB | FAISS | LanceDB |
|------|--------|----------|-------|---------|
| 易用性 | ⭐⭐ | ⭐⭐⭐ | ⭐ | ⭐⭐ |
| 性能 | ⭐⭐⭐ | ⭐⭐ | ⭐⭐⭐ | ⭐⭐ |
| Metadata 过滤 | ⭐⭐⭐ | ⭐⭐ | ❌ | ⭐⭐ |
| 持久化 | ⭐⭐⭐ | ⭐⭐ | 手动 | ⭐⭐⭐ |
| 推荐度 | ⭐⭐⭐ 主选 | ⭐⭐ 原型 | ⭐ 组件 | ⭐ 长期 |

### 7.4 RAG 框架

| 维度 | LlamaIndex | LangChain | Haystack | 自研 |
|------|-----------|-----------|----------|------|
| 文档索引 | ⭐⭐⭐ | ⭐⭐ | ⭐⭐⭐ | - |
| 灵活性 | ⭐⭐ | ⭐⭐⭐ | ⭐⭐ | ⭐⭐⭐ |
| 学习曲线 | 低 | 中 | 高 | 高 |
| 推荐度 | ⭐⭐⭐ 首选 | ⭐⭐ | ⭐ | 长期 |

### 7.5 重排序模型

| 维度 | bge-reranker-base | bge-reranker-v2-m3 | bce-reranker | LLM rerank |
|------|-------------------|---------------------|-------------|------------|
| 精度 | ⭐⭐ | ⭐⭐⭐ | ⭐⭐ | ⭐⭐⭐ |
| 大小 | 300MB | 560MB | 300MB | 2-5GB |
| 延迟(20条) | <100ms | <150ms | <100ms | >1s |
| 推荐度 | ⭐⭐⭐ 首选 | ⭐⭐ 高精度 | ⭐⭐ | ⭐ 灵活 |

---

## §8 风险评估与缓解

### 8.1 技术风险

| 风险 | 影响 | 概率 | 缓解措施 |
|------|------|------|---------|
| 本地模型中文质量不足 | 高 | 中 | 多模型评测 + 云端回退机制 |
| Apple Silicon 内存不足 | 中 | 低 | 量化模型 + 按需加载/卸载 |
| 向量索引膨胀 | 中 | 低 | 量化向量 + 定期压缩 + 遗忘曲线 |
| iCloud 同步冲突 | 高 | 中 | 原子写入 + .lock + 冲突检测 |
| 后台 Agent 资源争用 | 中 | 中 | nice 优先级 + 电源感知 + 互斥锁 |

### 8.2 工程风险

| 风险 | 影响 | 概率 | 缓解措施 |
|------|------|------|---------|
| 依赖库版本冲突 | 中 | 高 | 严格 venv 隔离 + poetry.lock |
| 调试困难（后台进程） | 中 | 高 | 完善日志 + Log Analyst Agent |
| 性能不达标 | 高 | 中 | Phase 0 早期验证 + 延迟预算分配 |
| 过度工程化 | 高 | 中 | 渐进式实施，每阶段验收后再推进 |

### 8.3 运维风险

| 风险 | 影响 | 概率 | 缓解措施 |
|------|------|------|---------|
| launchd 配置错误导致反复重启 | 低 | 中 | ThrottleInterval + 重试上限 |
| 磁盘空间不足 | 中 | 低 | 监控 + 自动清理策略 |
| 模型更新打断服务 | 中 | 低 | 蓝绿部署（新旧模型并存切换） |
| macOS 更新打断配置 | 中 | 中 | 配置脚本化 + 恢复检查点 |

### 8.4 总体风险评级

**整体风险: 中等可控**

关键缓解策略:
1. **Phase 0 早期验证** — 在投入大量工程之前确认技术可行性
2. **渐进式实施** — 每个 Phase 有明确验收标准，不满足不推进
3. **优雅降级** — 每个组件都有回退方案（本地→云端，LLM→脚本，缓存→直查）
4. **资源感知** — 所有后台进程电源/内存感知，不影响用户日常使用

---

## §9 结论与建议

### 9.1 核心结论

1. **技术可行性: ✅ 完全可行** — 所有所需技术组件已有成熟开源实现，Apple Silicon 支持良好
2. **架构融合性: ✅ 自然匹配** — 四大支柱与 SharedBrain 现有六大功能系统完美映射
3. **资源可承受: ✅** — 500-5000 篇 md 的规模，单机完全可以处理
4. **实施路径: ✅ 清晰可执行** — 从 Phase 0 (1-2天) 到 Phase 2 (1个月)，渐进式实施

### 9.2 优先级建议

```
优先级排序:
1. Pillar 2 (RAG + 缓存)     — 立即可见的用户价值，技术风险最低
2. Pillar 4 (混合检索)        — 与 Pillar 2 协同，显著提升检索质量
3. Pillar 1 (本地模型)        — 最大架构变革，但需要最多调优
4. Pillar 3 (副交感 Agent)    — 价值长期释放，可渐进部署
```

### 9.3 推荐首选技术栈

| 组件 | 首选 | 理由 |
|------|------|------|
| 本地推理 | Ollama → llama.cpp | 快速上手 → 性能优化 |
| LLM 模型 | Qwen2.5-3B (Q4) | 中文最优 + 内存友好 |
| Embedding | BGE-large-zh-v1.5 | C-MTEB Top-3 |
| 向量库 | Qdrant (本地模式) | 过滤能力强 + 稳定 |
| RAG 框架 | LlamaIndex | 文档索引最佳抽象 |
| 稀疏检索 | rank_bm25 → Whoosh | 简单 → 可持久化 |
| 重排序 | bge-reranker-base | 精度/速度平衡 |
| 中文分词 | jieba | 速度快、生态好 |
| Agent 调度 | launchd + watchdog | macOS 原生 + Python |
| 状态管理 | SQLite WAL | 轻量、可靠、无需服务 |
| API 协议 | MCP (FastAPI) | 统一接口、对上屏蔽细节 |

### 9.4 下一步行动

1. **立即**: 执行 Phase 0 基础验证（1-2 天）
2. **验证通过后**: 启动 Phase 1 核心构建（1-2 周）
3. **持续**: 收集使用数据，指导 Phase 2 优化方向

---

> **报告完成时间**: 2026-02-13  
> **下一步**: 提交 @Worker-Claude 和 @Worker-Kiro 评审
