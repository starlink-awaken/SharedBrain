---
Status: 'ACTIVE'
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: '09-output/INDEX.md'
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: 'L4'
Constraint: 'REQUIRED'
Author: '@Worker-Trae (Acting as Architect & Sage)'
Check: '`pre-commit` 钩子运行扫描。'
Context: 'Sprint-1 Day 3, 3RA Architecture Approved'
Date: '2026-02-13'
Review: 'CI 报告图谱变化 (e.g., "新增 5 个孤岛")。'
Subject: 'Synapse Protocol Phase 3 (Neural Network) Feasibility & Strategy'
Type: 'Research'
Write: '编写文档时，遵循 `TYPE-SUBJECT-NAME` 锚点规范。'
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



# 🧠 深度架构评估：全面神经网络化 (Day 8+)


---



**Report ID**: ARCH-EVAL-20260213-001

---

## 1. 核心问题回答

### 1.1 这项工作是否要做？ (Necessity)
**结论：必须做，但需重新定义“做”的含义。**
**理由**：
1.  **对抗熵增 (Entropy Reduction)**：依据 `L0/Worldview.md` (W-1)，孤立的文档是高熵状态。没有神经网络，SharedBrain 只是一个“文件堆”，而非“大脑”。
2.  **认知连续性**：当前断链率曾高达 44%，说明仅靠人工记忆维护连接是不可持续的。必须有系统级的“神经胶质”来自动维护连接。
3.  **AI 友好性**：Agent (如我) 依赖显式的语义路径来遍历上下文。神经网络化是提升 Agent 智商的最高杠杆。

### 1.2 是否适合现在做？ (Timing)
**结论：基础设施适合现在做，应用层需缓行。**
**理由**：
1.  **数据就绪**：`synapse_scan.py` 已经能输出结构化图谱数据，Phase 1 & 2 已提前完成。
2.  **需求驱动**：随着 3RA (三界架构) 的引入，概念复杂度爆炸，急需通过图谱来理清“神位-法则-神器”的关系。
3.  **风险**：如果在“语义词表 (Subject Vocabulary)”尚未收敛时强行构建大规模图谱，会产生大量垃圾连接。

### 1.3 要做到什么地步？ (Scope)
**结论：做到“辅助增强 (Augmented)”而非“全自动托管 (Autopilot)”。**
**边界**：
-   **Must (必做)**：
    -   CI 级断链阻断 (已部分实现)。
    -   语义锚点 (Semantic Anchors) 的全库覆盖。
    -   **IDE 级实时提示** (这是 Day 8+ 的核心增量)。
-   **Should (应做)**：
    -   基于图谱的“相关文件推荐”。
-   **Won't (暂不做)**：
    -   引入重型图数据库 (Neo4j/GraphDB)。
    -   全自动修改文档内容 (风险太大)。

---

## 2. 方案与决策

### 2.1 可行的方案 (Options)

| 方案 | 描述 | 优点 | 缺点 | 适用性 |
| :--- | :--- | :--- | :--- | :--- |
| **A. 静态生成 (Static Site Gen)** | 使用 MkDocs/Obsidian 插件生成静态 HTML 图谱。 | 简单、可视效果好。 | 交互性差，无法反哺编辑过程。 | ❌ 仅适合展示 |
| **B. 实时语言服务器 (LSP)** | 开发 VSCode 插件/LSP，实时扫描并提供补全。 | 开发者体验极佳，源头治理。 | 开发成本高，需维护 IDE 插件。 | 🟡 长期目标 |
| **C. 钩子与脚本 (Hooks & Scripts)** | 利用 Git Hooks 和 CLI 工具 (`synapse_scan.py`) 生成中间数据，配合简单 IDE 任务。 | **成本低、见效快、不依赖特定 IDE。** | 体验不如 LSP 丝滑。 | ✅ **当前最佳** |
| **D. 外部知识库 (External KB)** | 导入 RAG/Vector DB。 | 语义搜索能力强。 | **数据源分裂 (Source of Truth 问题)**，维护成本高。 | ❌ 架构反模式 |

### 2.2 我们的约束 (Constraints)
1.  **Local-First**：所有数据必须在本地文件系统，不依赖云端 DB。
2.  **Text-Based**：Markdown 是唯一的 Source of Truth。JSON/Graph 数据必须是**衍生品 (Derived Artifact)**。
3.  **Agent-Agnostic**：不能仅为 Trae 或 Cursor 优化，需兼容所有 Worker。

### 2.3 选择哪个方案？ (Decision)
**选择方案 C (Hooks & Scripts) + 轻量级可视化。**
**具体路径**：
1.  完善 `synapse_scan.py`，使其成为标准的“神经递质生成器” (JSON Output)。
2.  利用 `Tools/patrol.py` 作为“免疫系统”，在 Commit 前拦截断链。
3.  (Day 8+) 开发一个简单的 **Recommendation Agent**，它读取 JSON，在 PR 评论中建议“你可能还想修改...”。

---

## 3. 演进与治理

### 3.1 和当前项目如何融合？ (Integration)
-   **融入 3RA**：Synapse 系统被定义为 **The Weaver (编织者)** 的神经系统。
-   **融入 Workflow**：
    -   **Write**: 编写文档时，遵循 `TYPE-SUBJECT-NAME` 锚点规范。
    -   **Check**: `pre-commit` 钩子运行扫描。
    -   **Review**: CI 报告图谱变化 (e.g., "新增 5 个孤岛")。

### 3.2 未来它会怎样发展？ (Evolution)
1.  **L1 (连接)**: 现在的状态，物理链接。
2.  **L2 (语义)**: 引入 `relationship_type` (e.g., `implements`, `refutes`, `supersedes`)。
3.  **L3 (推理)**: Agent 基于图谱发现逻辑矛盾 (e.g., "A 推导 B，但 C 反驳 B，故 A 可能有误")。

### 3.3 如何防止腐败？ (Anti-Rot)
**原则：Map is NOT Territory.**
-   **衍生性原则**：图谱数据 (JSON) **永远不进版本控制** (或由 CI 自动生成)。永远不要手动编辑 JSON。
-   **CI 强制**：任何 PR 如果导致断链率上升，CI 红灯。

### 3.4 如何防止无人运维？ (Sustainability)
-   **去中心化维护**：不仅是 @Keeper 的责任。每个提交代码的人都必须修复自己引入的断链 (You build it, you run it)。
-   **工具极简主义**：工具代码行数控制在 500 行以内 (Python)，确保任何 Python 工程师都能维护。

### 3.5 如何防止被滥用？ (Anti-Abuse)
**风险**：SEO Spamming (为了增加权重而乱加链接)。
**对策**：
-   **受控词汇表 (Controlled Vocabulary)**：只有在 `Standards/Terminology.md` 注册的术语才允许高频链接。
-   **链接密度监测**：如果某文档 Out-degree > 50，触发报警。

---

## 4. 终极架构拷问

### 4.1 架构层面上，还有更优解吗？
**有，但目前不可行。**
更优解是 **"双向链接文件系统"** (如 Xanadu 计划或 Notion 的底层模型)，即文件系统本身就支持细粒度引用，而不是靠 Markdown 解析。
但在 **"以文件为中心 (File-Centric)"** 的通用计算环境下，基于文本锚点的方案是**兼容性最好、迁移成本最低**的局部最优解。

### 4.2 长远来看，这个问题还是个问题吗？
**是的，它是永恒的问题。**
只要人类（和 Agent）的知识以离散单元（文档/文件）存储，**"连接" (Connection)** 就是对抗 **"遗忘" (Forgetting)** 的唯一手段。
神经网络化不是为了“解决”问题，而是为了**管理**问题 —— 将“无序的熵增”转化为“有序的复杂度”。

---

## 5. 结论与建议

**立即行动 (Now)**：
1.  保持 `synapse_scan.py` 在 CI 中的运行。
2.  严格执行 `CONTRIBUTING.md` 中的锚点规范。

**Day 8+ 规划 (Next)**：
1.  不要急于做大而全的图谱 UI。
2.  开发 **"Context Recommender"** (基于图谱的上下文推荐脚本)，这才是对 Agent 最实用的功能。

---
*Signed by @Worker-Trae (Architect/Sage)*
