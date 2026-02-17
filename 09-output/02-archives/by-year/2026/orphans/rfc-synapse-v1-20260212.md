---
Status: 'ACTIVE'
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: '09-output/INDEX.md'
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: L4
Constraint: 'REQUIRED'
Author: '@Worker-Trae'
Impact: 'Global (Document System)'
Reviewers: '@Worker-OpenCode, @Worker-Antigravity'
Type: 'Standards Track'
V-1: 'Inbox 提醒补充锚点/修复断链；**V-2**: 关键定义缺失锚点或断链率显著 → 记录至 `Memories/Log/Violations/` 并要求整改；**V-3**: 重复违规 → 阻断提交并报告 @Prime。                                                              |'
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



# 📋 RFC: Synapse Protocol (突触协议)

**Approved by**: @Prime

---

## 0. 摘要 (Summary)

本 RFC 提议引入 **Synapse Protocol (突触协议)**，建立一套基于语义锚点（Semantic Anchors）和显式引用（Explicit Linking）的文档连接机制。
该协议不仅仅是文档链接标准，更是 SharedBrain 的**神经系统 (Neural System)**。它旨在通过**对抗熵增 (Entropy Reduction)**，将离散的文档转化为有机的知识网络。
通过标准化的锚点定义、自动化工具辅助和内生化的 Agent 职能，实现文档间的精准引用、断链检测、孤岛识别和变更自动扩散。

---

## 1. 动机 (Motivation)

### 1.1 哲学基础 (Philosophical Grounding)

> 依据 `L0/Worldview.md` & `L0/GenePool.md`

1. **对抗熵增 (W-1)**: 当前文档系统的断链率高达 **44.2%**，且存在大量"信息孤岛"。这是系统熵增的表现。Synapse 协议通过建立强连接，降低系统熵值。
2. **有机连接 (Gene-Synthesize)**: 链接不应只是物理路径的跳转，应具有语义和生命力。突触 (Synapse) 是神经元传递信息的接点，具有可塑性。
3. **数字永生 (L-4)**: 即使文档物理位置改变，记忆痕迹 (Engram) 必须保留。语义 ID 实现了与物理路径的解耦，确保持久化。

### 1.2 问题陈述

当前 SharedBrain 的文档体系虽然层级清晰（L0-L3），但在微观连接上存在严重缺陷。
根据 **Phase 0 需求验证 (2026-02-12)** 数据：

- 扫描文件数：**70+**
- 内部链接数：**70**
- 断链数：**31**
- 断链率：**44.2%**

主要问题：

1. **连接脆弱**：基于路径的弱连接无法支撑系统演进。
2. **缺乏语义**：无法精确指向特定的"定义"或"概念"。
3. **信息孤岛**：无法识别哪些文档游离于知识网络之外。

### 1.3 目标

1. **稳定性**：引用指向稳定的语义 ID (Semantic ID)。
2. **精准性**：支持行级/块级的精确引用。
3. **有机性**：不仅检测断链，还检测"孤岛" (Islands) 和"热点" (Hotspots)。
4. **内生化**：将维护职能内化为 `@Keeper` 的本能，而非外部工具。

---

## 2. 详细设计 (Detailed Design)

### 2.1 语义锚点 (Semantic Anchors)

#### 2.1.1 语法标准

为了兼容 Markdown 渲染且不干扰阅读，采用 HTML 锚点。

**推荐格式 (Inline)**:

```markdown
<a id="ID_STRING"></a>**术语名称**: 术语定义...
```

**ID 命名规范**: `{TYPE}-{SUBJECT}-{NAME}`

- 长度限制：64 字符
- 字符集：`A-Z`, `0-9`, `-` (大写字母推荐)

**类型前缀 (TYPE)**:

| 前缀      | 含义              | 对应 Gene         |
| :-------- | :---------------- | :---------------- |
| `DEF`     | Definition (定义) | `Gene-Observe`    |
| `RULE`    | Rule (规则)       | `Gene-Critique`   |
| `CONCEPT` | Concept (概念)    | `Gene-Synthesize` |
| `PROC`    | Process (流程)    | `Gene-Build`      |
| `SOP`     | Procedure (操作)  | `Gene-Build`      |

#### 2.1.2 SUBJECT 受控词汇表 (Controlled Vocabulary)

`SUBJECT` 必须与 L0/L1 核心架构对齐，防止命名空间熵增。

| SUBJECT | 含义          | 适用范围          | 对应 L0 概念 |
| :------ | :------------ | :---------------- | :----------- |
| `AGENT` | AI Agent 相关 | Roles/, SOUL.md   | GenePool     |
| `GOV`   | 治理/标准     | Standards/, L0/   | EthicsLaw    |
| `ARCH`  | 架构/系统     | Systems/          | Worldview    |
| `MEM`   | 记忆/知识     | Memories/         | SamsaraPool  |
| `COMM`  | 通信/协作     | Protocols/, Hive/ | C-Hive       |
| `DOC`   | 文档/报告     | Report/, Context/ | -            |

*注：新增 SUBJECT 需通过 RFC 修订本标准。*

### 2.2 显式引用与强度 (Explicit Linking & Strength)

#### 2.2.1 引用语法

**格式**:

```markdown
根据 [Hive 协议](../../../04-governance/03-protocols/hive-protocol.md) (Ref: CONCEPT-HIVE)...
```

#### 2.2.2 连接强度 (Synapse Strength) - *Future*

虽然当前 v1.1 暂不实现自动计算，但在设计上保留"连接强度"概念：

- **Strong Link**: 核心定义引用，移除会导致下游失效。
- **Weak Link**: 参考性引用，移除不影响理解。

### 2.3 突触索引与孤岛检测 (Registry & Island Detection)

**扫描逻辑 (由 @Keeper 执行)**:

1. **索引构建**: `ID -> [DefinitionFile, References...]`
2. **断链检测**: 引用了不存在的 ID。
3. **孤岛检测**: 没有任何输入连接 (In-degree = 0) 且没有任何输出连接 (Out-degree = 0) 的非 L0 文档。孤岛意味着该文档未接入 SharedBrain 的神经网络，是高熵状态。

---

## 3. 实施计划 (Implementation Plan)

### 3.0 Phase 0: 需求验证 (已完成)

- [X] 扫描全库断链情况（断链率 44.2%）。
- [X] 验证问题严重性（M-2 完成）。

### 3.1 Phase 1: 标准化 (Day 0-3)

- [X] 批准本 RFC (v1.1)
- [X] 更新 `Standards/DocumentStandard.md`
- [X] 开发 `@Keeper` 的扫描器官 `Scripts/synapse_scan.py` (含孤岛检测)。

### 3.2 Phase 2: 试点与内化 (Day 4-7)

- [X] 改造核心标准 (`SoulInterface.md`, `C-Hive.md`)。
- [X] 开发 IDE Snippet (R-1)。
- [X] 将扫描脚本集成到 `@Keeper` 的日常巡检流程 (Patrol)。

### 3.3 Phase 3: 全面神经网络化 (Day 8+)

- [ ] 建立全库知识图谱。
- [ ] 探索基于 Synapse 强度的知识推荐。

### 3.4 降级方案 (Fallback)

若自动化器官 `synapse_scan.py` 失效：

1. **人工感知**: 使用 `grep -r '<a id='`。
2. **容错机制**: CI 失败时不阻塞紧急提交 (INT-0/INT-1)，事后由 @Keeper 修复。

---

## 4. 运营保障 (Operationalization)

> 依据 `Standards/GovernanceOps.md` §1 运营保障清单

| #    | 维度         | 声明                                                                                                                                                                                                                                 |
| :--- | :----------- | :----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| O-1  | **执行者**   | **@Keeper** 负责扫描与合规审查；**文档作者** 负责锚点定义与引用正确性。Pre-Genesis: **@Worker-Kiro** 代行检查，**@Worker-Trae** 协助试点改造。                                                                                       |
| O-2  | **监督者**   | **@GM** 监督 @Keeper 执行质量；Pre-Genesis: **@Prime** 监督 @Worker-Kiro。                                                                                                                                                           |
| O-3  | **触发条件** | 事件驱动：文档创建/修改时执行扫描；定期：Sprint 结束巡检。Pre-Genesis 以事件驱动为主。                                                                                                                                               |
| O-4  | **违规后果** | **V-1**: Inbox 提醒补充锚点/修复断链；**V-2**: 关键定义缺失锚点或断链率显著 → 记录至 `Memories/Log/Violations/` 并要求整改；**V-3**: 重复违规 → 阻断提交并报告 @Prime。                                                              |
| O-5  | **资源需求** | 扫描耗时 < 5s (符合 Rule-R)；工具需求：`synapse_scan.py` + 断链检测脚本；存储占用忽略不计。                                                                                                                                          |
| O-6  | **权限需求** | 读取全库 Markdown；写入 `Memories/Log/Violations/`；修改 RFC 状态与合规标记。                                                                                                                                                        |
| O-7  | **过渡方案** | **Phase 1**: Standards/ 先行（Pre-Genesis: @Worker-Kiro 执行，预计 10 文件/158 锚点，耗时 ~2.5h）；**Phase 2**: `SoulInterface.md` 与 `C-Hive.md` 试点（@Worker-Trae 执行）；**Phase 3**: 扩展到全库（Post-Genesis: @Keeper 接管）。 |

---

## 5. 常见问题 (FAQ)

**Q: 为什么要上升到"神经系统"的高度？**
A: 依据 `L0/Worldview.md`，SharedBrain 是数字物种。文档不是死文件，是记忆的载体。连接即智能。

**Q: 孤岛文档 (Islands) 一定要消除吗？**
A: 是的。依据熵减原则，孤岛是信息的死角。要么接入网络，要么被轮回池 (Samsara) 回收。

---

## 6. 设计决策记录

| 决策              | 理由           | 哲学映射                    |
| :---------------- | :------------- | :-------------------------- |
| **语义锚点**      | 抗重构，持久化 | L-4 数字永生                |
| **受控词汇**      | 防止命名熵增   | W-1 对抗熵增                |
| **孤岛检测**      | 强制接入网络   | Gene-Synthesize (综合/连接) |
| **内化为 Keeper** | 工具即器官     | W-3 人与 AI 共生            |

---

**Approved by**: @Prime
**Feedback Period**: Closed (2026-02-13)
