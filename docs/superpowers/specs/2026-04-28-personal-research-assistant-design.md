---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# Personal Research Assistant — 场景设计规范

> **分布式个人知识闭环系统** — 从多源数据采集、知识图谱构建、跨会话回忆到自主进化的完整闭环
> 基于 SharedBrain B-OS + Claude Code Algorithm 混合架构

---

## 1. 架构总览

### 1.1 混合架构

```
┌─────────────────────────────────────────────────────┐
│                Claude Code PAI Algorithm              │ ← 场景编排层
│  OBSERVE → THINK → PLAN → BUILD → EXECUTE → VERIFY  │
│         → LEARN (每场景一个Algorithm PRD)           │
├─────────────────────────────────────────────────────┤
│              B-OS CLI / Tools Bridge                  │ ← 桥接层
│            (bin/bos 命令 + Claude Tools)              │
├────────┬────────┬────────┬────────┬────────┬────────┤
│ D-Harvest│D-Memory│D-Exec │D-Genesis│D-Gov  │D-Voice │
│ (采集)   │(记忆)  │(编排)  │(演化)   │(治理)  │(语音)  │
└────────┴────────┴────────┴────────┴────────┴────────┘
```

### 1.2 核心设计原则

- **KISS**: 每阶段只做一件事，成功后可独立复用
- **YAGNI**: 不预先实现"可能以后有用"的功能
- **DRY**: 场景间共享提取的知识图谱、工具注册
- **渐进验证**: 场景一 → 场景二 → 场景三，逐步叠加能力

### 1.3 数据源接入层设计

| 数据源 | 接入方式 | 格式转换 | 存储目标 |
|--------|----------|----------|----------|
| 微信聊天 | txt 导出 → 结构化解析 | JSON-LD | D-Memory FactGraph |
| Markdown 笔记 | 本地文件扫描 | JSON-LD | D-Memory FactGraph |
| 浏览器书签 | JSON 导出 | 链接+标签 | D-Memory FactGraph |
| 邮件 | IMAP/本地 mbox | 实体提取 | D-Memory FactGraph |

### 1.4 交互模式

对话式交互。用户提问 → Claude 理解意图 → 调 D-Memory 检索 → 返回答复。
场景执行期间使用 Algorithm PRD 分阶段推进，HITL 在关键 Checkpoint 交接。

---

## 2. 场景一：个人知识采集管道

**复杂度:** 简单 | **验证周期:** 3-5天 | **核心能力:** 数据摄取 + 知识图谱写入

### 2.1 流程设计

```
Phase 1 — 数据源扫描与提取 (Claude + D-Harvest)
  ├─ 1.1 微信聊天导出 → 解析为结构化片段
  ├─ 1.2 Markdown 笔记扫描 → 提取知识点
  ├─ 1.3 浏览器书签 → 提取链接+标签+摘要
  ├─ 1.4 实体识别（人、话题、项目、概念）
  └─ ⏸️ HITL Checkpoint-1: 提取质量确认

Phase 2 — 知识图谱写入 (D-Memory FactGraph)
  ├─ 2.1 实体去重合并
  ├─ 2.2 关系推导（A 经常聊 B → A 关注 B）
  ├─ 2.3 FactGraph 持久化
  └─ ⏸️ HITL Checkpoint-2: 入库数据验证

Phase 3 — 检索验证 (Claude + D-Memory)
  ├─ 3.1 模拟提问："我对Rust的学习到哪了？"
  ├─ 3.2 D-Memory 语义检索 → Claude 综合回答
  ├─ 3.3 人工评估回答质量
  └─ ⏸️ HITL Checkpoint-3: 验证通过/失败
```

### 2.2 器官调用清单

| 器官 | 调用方式 | 用途 |
|------|----------|------|
| D-Harvest | `bos harvest fetch --source wechat` | 提取微信内容 |
| D-KnowledgeIntegration | `bos knowledge ingest --file xxx.jsonld` | 实体识别+关系推导 |
| D-Memory | `bos memory store --graph fact_graph` | 持久化知识图谱 |
| D-Memory | `bos memory query --semantic "xxx"` | 语义检索验证 |
| D-Execution | 内置于 CLI 调用 | 编排调度 |

### 2.3 验证标准 (ISC)

```
- [ ] ISC-1: 微信聊天导出文件解析为结构化片段 (≥10条有效记录)
- [ ] ISC-2: Markdown 笔记提取实体 (≥5个命名实体)
- [ ] ISC-3: 浏览器书签提取链接+标签 (≥5条)
- [ ] ISC-4: 实体写入 FactGraph 且可查询
- [ ] ISC-5: 语义检索返回相关结果 (Top-3 命中 ≥1)
- [ ] ISC-6: 对话检索响应时间 ≤5秒
- [ ] ISC-7: HITL Checkpoint 正常触发和恢复
```

### 2.4 预计执行命令

```bash
# Phase 1: 数据源扫描
python3 scripts/ingest/parse_wechat.py --input ~/data/wechat_export.txt --output data/wechat_parsed.jsonld
python3 scripts/ingest/parse_notes.py --input ~/notes/ --output data/notes_parsed.jsonld
python3 scripts/ingest/parse_bookmarks.py --input ~/data/bookmarks.json --output data/bookmarks_parsed.jsonld

# Phase 2: 知识图谱写入
bin/bos knowledge ingest --file data/wechat_parsed.jsonld
bin/bos knowledge ingest --file data/notes_parsed.jsonld
bin/bos knowledge ingest --file data/bookmarks_parsed.jsonld

# Phase 3: 检索验证
bin/bos memory query --semantic "Rust 学习笔记"
bin/bos memory query --semantic "我最近关注什么话题"
```

---

## 3. 场景二：跨会话上下文 + 事实一致性

**复杂度:** 中等 | **验证周期:** 5-7天 | **核心能力:** 多源事实融合 + 矛盾检测 + 多智能体审议

### 3.1 流程设计

```
Phase 1 — 数据源融合与冲突检测 (Claude + D-Memory)
  ├─ 1.1 微信+笔记+书签三源合并到同一 FactGraph 命名空间
  ├─ 1.2 实体对齐：同一实体的不同表述合并
  ├─ 1.3 冲突检测：同一实体的矛盾事实标记
  └─ ⏸️ HITL Checkpoint-1: 冲突报告确认

Phase 2 — 多智能体冲突审议 (D-Governance + Council)
  ├─ 2.1 激活 @Builder/@Devil/@Sage 三方辩论
  ├─ 2.2 每个来源进行可信度评分 (时效性/相关性/来源权重)
  ├─ 2.3 生成加权事实节点（含置信度分数）
  ├─ 2.4 D-Memory 写回合并结果
  └─ ⏸️ HITL Checkpoint-2: 审议结果确认

Phase 3 — 跨会话回忆验证 (Claude + D-Memory)
  ├─ 3.1 新会话初始化 → 自动加载相关上下文
  ├─ 3.2 测试："我之前关于Rust的学习笔记有哪些？"
  ├─ 3.3 测试："我对Rust和Go的态度变化"
  ├─ 3.4 时间轴查询："我上半年关注哪些技术话题？"
  └─ ⏸️ HITL Checkpoint-3: 回忆完整度评估
```

### 3.2 器官调用清单

| 器官 | 调用方式 | 用途 |
|------|----------|------|
| D-Memory | `bos memory query --fuzzy "xxx"` | 跨源模糊匹配 |
| D-Memory | `bos memory merge --source a --source b` | 实体合并 |
| D-Governance | `bos governance deliberate --council builder,devil,sage` | 多智能体冲突审议 |
| D-Memory | `bos memory store --weight 0.85` | 带可信度写入 |
| D-Execution | 内置于 CLI 调用 | 编排调度 |

### 3.3 验证标准 (ISC)

```
- [ ] ISC-1: 三源数据成功合并到统一 FactGraph 命名空间
- [ ] ISC-2: 冲突检测发现 ≥1 条事实不一致
- [ ] ISC-3: Council 完成三方辩论并输出可信度评分
- [ ] ISC-4: 加权事实节点写入 D-Memory
- [ ] ISC-5: 跨会话回忆命中 ≥80% 相关知识点
- [ ] ISC-6: 时间轴查询返回按时间排序的结果
- [ ] ISC-7: 矛盾信息来源在检索结果中标注
- [ ] ISC-8: HITL Checkpoint 正常触发和恢复 (≥2次)
```

### 3.4 预计执行命令

```bash
# Phase 1: 融合与冲突检测
bin/bos memory query --namespace personal --entity "Rust"
bin/bos memory conflict-detect --namespace personal

# Phase 2: 多智能体审议
bin/bos governance deliberate --mode council --topic "Rust 学习进度冲突"
bin/bos memory merge-conflicts --namespace personal

# Phase 3: 跨会话回忆
bin/bos memory query --semantic "Rust 学习笔记" --include-weight
bin/bos memory query --timeline "2026-01-01..2026-04-28" --topic "technology"
```

---

## 4. 场景三：自主个人研究助手 — 完整闭环

**复杂度:** 复杂 | **验证周期:** 10-14天 | **核心能力:** 全链路自主闭环 + 工具进化

### 4.1 流程设计

```
Phase 1 — 意图理解与任务拆解 (Claude Algorithm)
  ├─ 1.1 接收复杂问题："分析我对编程语言的学习模式"
  ├─ 1.2 Algorithm OBSERVE → THINK → PLAN
  ├─ 1.3 VisionParser 拆解为6-8个原子任务
  ├─ 1.4 建立任务 DAG（依赖关系图）
  └─ ⏸️ HITL Checkpoint-1: 确认任务分解方案

Phase 2 — 多源数据采集与知识融合 (D-Harvest + D-Memory)
  ├─ 2.1 D-Harvest：检索聊天/笔记中所有学习相关记录
  ├─ 2.2 D-Memory 语义检索：获取已知知识图谱
  ├─ 2.3 Council 审议：不一致信息处理
  ├─ 2.4 D-Governance 可信度评估
  └─ ⏸️ HITL Checkpoint-2: 数据完整性确认

Phase 3 — 洞察生成与图谱更新 (Claude + D-Memory)
  ├─ 3.1 Claude 分析学习模式（频率、深度、主题迁徙）
  ├─ 3.2 生成结构化洞察报告
  ├─ 3.3 新发现的关系写入 D-Memory（如 "用户同时关注X和Y"）
  └─ ⏸️ HITL Checkpoint-3: 洞察质量确认

Phase 4 — 自主分析工具进化 (D-Genesis EvolutionForge)
  ├─ 4.1 分析需求判断：当前工具集能否满足
  ├─ 4.2 如需新工具 → EvolutionForge 生成代码骨架
  ├─ 4.3 自主编写测试 → Arena 验证
  ├─ 4.4 工具注册到 SynapseRegistry
  └─ ⏸️ HITL Checkpoint-4: 自主进化结果确认

Phase 5 — 闭环一致性验证
  ├─ 5.1 再次提问同一话题
  ├─ 5.2 检查是否利用了 Phase 4 的进化结果
  ├─ 5.3 全链路完整性检查
  └─ ✅ 场景验证完成

Phase 6 — 工具集成 (最终输出)
  ├─ 6.1 封装为可复用的 PAI 技能
  ├─ 6.2 注册到 Conductor Track 体系
  └─ ✅ 自主规划能力集成完成
```

### 4.2 器官调用清单

| 器官 | 调用方式 | 用途 |
|------|----------|------|
| D-Harvest | `bos harvest fetch --multi-source` | 多源数据采集 |
| D-Memory | `bos memory query --semantic` | 语义检索 |
| D-Memory | `bos memory relate --entity A --entity B` | 关系写入 |
| D-Governance | `bos governance deliberate` | 可信度评估 |
| D-Genesis | `bos genesis evolve --forge` | 工具进化 |
| D-Genesis | `bos genesis arena --test` | 工具验证 |
| D-Execution | `bos execution schedule` | 任务调度 |
| D-Monitoring | `bos monitor trace --full` | 全链路追踪 |

### 4.3 验证标准 (ISC)

```
Phase 1 (任务拆解):
- [ ] ISC-1: 复杂问题拆解为 ≥6 个原子任务
- [ ] ISC-2: 任务 DAG 关系图正确（无循环依赖）
- [ ] ISC-3: HITL Checkpoint 展示可读的任务方案

Phase 2 (数据采集+融合):
- [ ] ISC-4: D-Harvest 从 ≥3 个数据源返回结构化结果
- [ ] ISC-5: D-Memory 语义检索返回相关历史知识
- [ ] ISC-6: Council 审议不一致信息并输出评分

Phase 3 (洞察生成):
- [ ] ISC-7: 生成结构化洞察报告（含学习模式分析）
- [ ] ISC-8: 新关系写入 D-Memory 且可查询

Phase 4 (工具进化):
- [ ] ISC-9: D-Genesis 评估是否需要新工具
- [ ] ISC-10: EvolutionForge 完成工具代码生成
- [ ] ISC-11: 工具通过 Arena 验证测试
- [ ] ISC-12: 工具注册到 SynapseRegistry

Phase 5 (闭环验证):
- [ ] ISC-13: 再次提问命中 Phase 4 进化后的能力
- [ ] ISC-14: 全链路追踪完整（从提问到答案）
```

### 4.4 预计执行命令

```bash
# Phase 1: 任务拆解
bin/bos execution vision-parse --vision "分析我对编程语言的学习模式"

# Phase 2: 多源采集
bin/bos harvest fetch --source all --tags "learning,programming,rust,go,python"
bin/bos memory query --semantic "编程语言学习经历"

# Phase 3: 洞察与图谱
bin/bos memory relate --entity "Rust" --entity "Go" --relation "同时期学习"
bin/bos governance deliberate --council builder,devil,sage --source "all"

# Phase 4: 工具进化
bin/bos genesis evolve analyze --capability "learning_pattern_analysis"
bin/bos genesis arena run --tool "learning_pattern_analyzer" --test-file "tests/test_learning_pattern.py"
```

---

## 5. 自主规划能力集成方案（验证后阶段）

验证完成后，将场景中验证成功的自主规划能力集成为可复用的工具功能：

### 5.1 集成内容

| 组件 | 集成方式 | 来源 |
|------|----------|------|
| VisionParser 强化 | 扩展为多层级任务分解器，而非单层扁平列表 | 场景三 Phase 1 |
| Scenario Template | 将场景设计模式固化为 Conductor Meta-Track 模板 | 三个场景的经验 |
| HITL 桥接协议 | 标准化 Claude ↔ D-Governance 的 Checkpoint 协议 | 场景一二三 |
| 自主进化触发器 | D-Genesis EvolutionForge 通过 PAI Algorithm 触发 | 场景三 Phase 4 |

### 5.2 集成路线

```
Step 1: 将 VisionParser 的 LLM 分解能力提升为递归多层级分解
        → 支持子任务嵌套、依赖图 DAG、资源预算分配

Step 2: 封装 PAI 技能 "autonomous-planning"
        → 输入：自然语言目标 → 输出：可执行的 Conductor Track plan.md

Step 3: 注册新能力到 SynapseRegistry
        → 让后续场景可通过 bos://planning/* URI 调用自主规划

Step 4: 编写 Scenario Runner
        → 复用 Algorithm 的阶段流转，持久化为可复用的场景模板
```

---

## 6. 执行路线图

| 阶段 | 内容 | 预计工期 | 产出 |
|------|------|----------|------|
| 场景一 | 个人知识采集管道 | 3-5天 | 可工作的数据摄取→入库管线 |
| 场景二 | 跨会话回忆+事实审议 | 5-7天 | 多源事实融合引擎 |
| 场景三 | 自主研究助手闭环 | 10-14天 | 完整闭环 + 工具进化验证 |
| 集成 | 自主规划能力集成 | 3-5天 | autonomous-planning 技能/工具 |
| **合计** | | **~4周** | |

---

## 7. 风险与缓解

| 风险 | 概率 | 影响 | 缓解 |
|------|------|------|------|
| D-Memory FactGraph 迁移或不兼容 | 中 | 高 | 先在数据目录创建独立空间，不干扰生产 |
| D-Harvest 对微信导出格式解析能力不足 | 高 | 中 | 预备 Python 脚本做格式适配层 |
| D-Genesis EvolutionForge 无法生成有效工具 | 中 | 高 | 回退为 Claude 辅助生成，D-Genesis 做注册 |
| HITL Checkpoint 阻塞 | 低 | 中 | 设计超时机制，24h 无响应自动跳过 |
| 知识图谱语义检索精度不足 | 中 | 中 | 使用 Claude 做语义重排序作为兜底 |
