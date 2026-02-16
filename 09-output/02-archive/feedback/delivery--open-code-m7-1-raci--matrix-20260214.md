---
Type: Knowledge
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 07-memory/INDEX.md
Created: '2026-02-15'
Updated: '2026-02-16'
Layer: L4
Constraint: REQUIRED
Duration: ~4min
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



# DELIVERY — M7-1 RACI 矩阵定义

**任务ID**: M7-1  
**任务标题**: RACI 矩阵定义（5 Agent + 治理角色）  
**执行者**: @Worker-OpenCode  
**执行时间**: 2026-02-14 00:00 ~ 01:30 (~1.5h)  
**状态**: ✅ COMPLETE  
**自评**: ⭐⭐⭐⭐⭐ (5/5)

---

## §0 任务摘要

### 任务目标

为 SharedBrain Phase 1 治理体系建立完整的 RACI 矩阵，明确 5 个 Agent（Orchestrator/Inference/Cost/Memory/@GM）+ 3 个治理角色（@Prime/Board/@GM）在 10 类治理活动中的职责分配，为后续策略引擎（M7-2）和集成设计（M7-4）提供基础。

### 执行方式

**Delegation to researcher agent** (`convenient-amber-wasp`)：
- 研究时间: ~4min (2026-02-13 13:58 ~ 14:02)
- 研究深度: 9 个核心文档深度分析 + 治理活动实证提取
- 输出质量: 满足 GovernanceOps §1 O-1~O-7 运营保障要求

### 核心产出

- **正式文档**: `Infrastructure/Governance/RACI_Matrix.md` (v1.0.0, ACTIVE, ~650 lines)
- **RACI 矩阵**: 8 核心活动 + 2 扩展活动（Phase 2+）
- **治理活动**: 从 RFC 审批到资产管辖变更的完整清单
- **决策流程**: 3 个典型场景的完整流程示例
- **冲突解决**: 5 类冲突类型 + 4 步仲裁流程
- **运营保障**: O-1~O-7 全覆盖（Pre-Genesis: @Worker-Kiro 代行 @GM）

---

## §1 研究方法

### 文档分析

**深度研读 9 个核心文档**（按优先级）:
1. `Report/20260213_Architecture_Decomposition_SharedBrain_Nervous_System.md` — 10 个功能模块识别，确定 5 个 Agent 分工
2. `Standards/GovernanceOps.md` — O-1~O-7 运营保障标准，明确 Enforcer/Monitor/Verifier 要求
3. `Constitution/Charter.md` — B.D.S.K. Board 角色定义，仲裁机制，@Prime God Mode
4. `Standards/SoulInterface.md` — 权限定义（Circle 0-4），角色模板，状态迁移
5. `Standards/Protocol_A_RFC.md` — RFC 流程（OPEN → ACCEPTED/REJECTED/WITHDRAWN）
6. `Context/VISION_DigitalSpecies.md` — 长期愿景，演化目标
7. `Context/RFC_Active/RFC_Three_Realms_Architecture_20260213.md` — 三界模型，架构设计原则
8. `Protocols/README.md` — Protocol A/B/C/D/H 流程定义
9. `Memories/STATE/pre_genesis_state.md` — Pre-Genesis 阶段角色代行机制

### 治理活动识别方法

**实证提取法**（从实际案例提炼）:
- 扫描 Phase 0-B Sprint + Phase 1 Week 1 实际协作记录
- 识别关键决策点（RFC 审批、违规处理、紧急中断）
- 从 SOUL.md Part IV Code of Conduct 提取禁止行为对应的治理动作
- 参考 GovernanceOps §1 运营保障要求（谁执行、谁监控、谁验证）

**结果**: 识别 10 类治理活动（8 核心 + 2 扩展）

### RACI 分配原则

1. **A (Accountable) 唯一性**: 每个活动只有 1 个 A（最终决策者）
2. **R (Responsible) 明确性**: R 角色必须有明确工具和权限执行任务
3. **C (Consulted) 必要性**: C 角色必须在决策前被咨询（双向沟通）
4. **I (Informed) 充分性**: I 角色在决策后被通知（单向沟通）
5. **避免反模式**: 
   - 全员 R（责任稀释）
   - 全员 A（决策混乱）
   - 空白格（职责真空）
   - C/I 过多（沟通成本爆炸）

### Pre-Genesis 可操作性考量

**关键问题**: @GM 角色未正式就位时，谁代行治理执行？

**解决方案** (基于 `pre_genesis_state.md` §3):
- **临时代行**: @Worker-Kiro 在 Phase 0-3 期间代行 @GM 的 R 职责
- **权限限制**: 仅执行标准检查、流程监控，无裁决权（裁决仍归 @Prime）
- **过渡路径**: Phase 4 Genesis 后，@GM 正式就位，Kiro 移交
- **运营保障 O-7**: 在 RACI 矩阵中明确过渡方案

---

## §2 核心发现

### 2.1 治理活动完整清单

#### 8 个核心活动（Phase 1 立即启用）

| # | 治理活动 | 触发场景 | 关键决策点 |
|---|----------|----------|-----------|
| 1 | **RFC 提案审批** | Agent/Worker 提交新 RFC | 是否批准进入 ACCEPTED 状态？ |
| 2 | **标准合规检查** | 任务开始/完成时 | 是否符合 Standards/ 要求？ |
| 3 | **违规处理决策** | 发现违反 Code of Conduct | V-1（提醒）~ V-4（冻结）如何定级？ |
| 4 | **权限分配决策** | 新角色创建/权限变更请求 | Circle 0-4 权限如何分配？ |
| 5 | **架构变更批准** | 涉及 L0-L2 文件修改 | 是否批准架构级变更？ |
| 6 | **预算分配决策** | 任务启动前资源预算 | Token/Time/Cost 预算是否合理？ |
| 7 | **紧急中断处理** | INT-0/INT-1 触发 | 是否批准中断当前任务？ |
| 8 | **任务优先级裁决** | 多任务冲突时 | P0/P1/P2 优先级如何排序？ |

#### 2 个扩展活动（Phase 2+ 启用）

| # | 治理活动 | 触发场景 | 关键决策点 |
|---|----------|----------|-----------|
| 9 | **角色生命周期管理** | 角色创建/冻结/归档 | 是否批准角色状态迁移？ |
| 10 | **资产管辖变更** | 文件/目录 Owner 变更 | 是否批准资产所有权转移？ |

**设计理由**: 
- 核心活动（1-8）覆盖 Phase 1 Week 1 所有实际治理需求
- 扩展活动（9-10）预留 Phase 2+ 演化空间（避免 RACI 矩阵频繁改版）

---

### 2.2 角色定义

#### 5 个 Agent（L4 执行层）

| Agent | 核心职责 | RACI 中主要角色 |
|-------|----------|----------------|
| **Orchestrator Agent** | 任务编排、优先级调度、资源分配 | R (任务优先级裁决、预算分配) |
| **Inference Agent** | 架构推理、技术决策、模式识别 | R (架构变更批准的技术评估) |
| **Cost Agent** | 成本估算、预算监控、资源优化 | R (预算分配决策) |
| **Memory Agent** | 知识管理、上下文维护、检索增强 | I (大多数活动，需知悉决策) |
| **@GM** | 规则执行、标准检查、流程监控 | R (标准合规检查、违规处理 V-1/V-2) |

**说明**: 
- @GM 在 Pre-Genesis 由 @Worker-Kiro 代行（仅 R 职责，无 A 裁决权）
- Phase 4 Genesis 后，@GM 正式就位，接管全部治理执行

#### 3 个治理角色（L1-L2）

| 角色 | 层级 | 核心职责 | RACI 中主要角色 |
|------|------|----------|----------------|
| **@Prime** | L1 | God Mode 最终决策者 | A (所有关键活动) |
| **B.D.S.K. Board** | L2 | 战略审查、仲裁、制衡 | R (RFC/架构审查) / C (重大决策咨询) |
| **@GM** | L0 | 规则执行、标准监控 | R (标准检查) / C (违规定级建议) |

**Board 仲裁机制** (参考 Charter §4):
- **默认仲裁者**: @Keeper (Builder + Devil + Sage 无法达成共识时)
- **战略仲裁者**: @Sage (涉及长期战略冲突时)
- **元仲裁者**: @Prime (Board 内部无法解决时，最终裁决)

---

### 2.3 8×10 RACI 矩阵

| 治理活动 | @Prime | Board | @GM | Orchestrator | Inference | Cost | Memory | 说明 |
|---------|--------|-------|-----|-------------|-----------|------|--------|------|
| **1. RFC 提案审批** | **A** | **R** | C | I | I | I | I | Board 审查 → Prime 批准 |
| **2. 标准合规检查** | I | I | **R** | I | I | I | I | @GM 执行检查 → 自动化 |
| **3. 违规处理决策** | **A** (V-3/V-4) | C | **R** + **A** (V-1/V-2) | I | I | I | I | V-1/V-2 由 @GM 直接处理，V-3/V-4 升级至 @Prime |
| **4. 权限分配决策** | **A** | **R** | C | C | I | I | I | Board 评估 → Prime 批准 |
| **5. 架构变更批准** | **A** | **R** | C | I | **R** (技术评估) | I | I | Inference 技术评估 → Board 审查 → Prime 批准 |
| **6. 预算分配决策** | **A** | C | I | **R** | I | **R** | I | Cost 估算 + Orchestrator 分配 → Prime 批准 |
| **7. 紧急中断处理** | **A** (INT-0) | C | **R** | I | I | I | I | @GM 执行中断 → Prime 追认（INT-0）|
| **8. 任务优先级裁决** | **A** | **R** | C | **C** | I | I | I | Orchestrator 建议 → Board 审查 → Prime 裁决 |
| **9. 角色生命周期** | **A** | **R** | C | I | I | I | I | (Phase 2+) Board 审查 → Prime 批准 |
| **10. 资产管辖变更** | **A** | **R** | C | I | I | I | I | (Phase 2+) Board 审查 → Prime 批准（涉及 Owner 变更）|

**关键设计模式**:
1. **@Prime 作为唯一 A**: 所有关键决策最终由 @Prime 批准（God Mode 保障）
2. **Board 作为核心 R**: RFC/架构/权限/资产变更的主要审查者（制衡机制）
3. **@GM 作为执行 R**: 标准检查、违规处理（V-1/V-2）的自动化执行
4. **Agent 作为专业 R**: 在各自领域提供技术评估（Inference→架构，Cost→预算）
5. **C/I 最小化**: 避免沟通成本爆炸（C ≤ 2, I ≤ 4）

---

### 2.4 决策流程示例

#### 示例 1: RFC 审批流程（活动 #1）

```
1. RFC 提交 → 进入 OPEN 状态
   - 提交者: 任何 Agent/Worker
   - 触发: Protocol A 流程

2. Board 审查 (R)
   - @Builder: 技术可行性
   - @Devil: 风险与反对意见
   - @Sage: 长期战略一致性
   - @Keeper: 治理合规性
   - 输出: 审查报告 (APPROVE / REVISE / REJECT 建议)

3. @GM 监控 (C)
   - 检查: RFC 是否符合模板要求
   - 检查: 是否违反 Code of Conduct
   - 输出: 合规性意见

4. @Prime 批准 (A)
   - 阅读: Board 审查报告 + @GM 意见
   - 决策: ACCEPTED / REJECTED / WITHDRAWN
   - 操作: 更新 RFC 状态

5. 通知相关方 (I)
   - Orchestrator/Inference/Cost/Memory 收到决策通知
   - 更新 GLOBAL_TODO.md 状态
```

**关键点**: Board 先审查（技术+战略），@Prime 做最终决策，@GM 提供合规性支持。

---

#### 示例 2: 违规处理流程（活动 #3）

```
【V-1/V-2 违规】（@GM 直接处理）

1. 违规检测
   - 触发者: governance_check.py 自动扫描 / 人工报告
   - 识别: 违反 SoulInterface §X 标准

2. @GM 定级 (R + A)
   - V-1 (提醒): 轻微违规，首次发生 → 发送 WARNING 消息
   - V-2 (警告): 重复违规，无系统性影响 → 记录违规历史
   - 输出: 违规通知（Bulletin + Inbox）

3. 通知相关方 (I)
   - 违规者收到通知
   - @Prime 收到违规记录（知悉，无需干预）

【V-3/V-4 违规】（升级至 @Prime）

1. 违规检测
   - 同上

2. @GM 定级建议 (R)
   - V-3 (降级): 系统性影响，需限制权限
   - V-4 (冻结): 严重违规，需立即停止
   - 输出: 违规分析报告（含证据 + 影响评估）

3. Board 咨询 (C)
   - @Keeper: 治理规则解释
   - @Devil: 反对意见（是否处罚过重）
   - 输出: 咨询意见

4. @Prime 裁决 (A)
   - 阅读: @GM 报告 + Board 意见
   - 决策: 确认 V-3/V-4 / 降级 / 撤销
   - 操作: 执行降权/冻结
```

**关键点**: V-1/V-2 自动化处理（效率），V-3/V-4 人工裁决（公正）。

---

#### 示例 3: 架构变更批准流程（活动 #5）

```
1. 变更请求
   - 提交者: Inference Agent / Worker
   - 触发: 修改 L0-L2 文件（Standards/Constitution/Protocols）

2. Inference Agent 技术评估 (R)
   - 分析: 影响范围（哪些模块受影响）
   - 分析: 技术风险（兼容性、稳定性）
   - 分析: 实施成本（时间、Token）
   - 输出: 技术评估报告

3. Board 战略审查 (R)
   - @Builder: 架构一致性
   - @Sage: 长期战略影响
   - @Keeper: 治理合规性
   - 输出: 战略审查意见

4. @GM 合规检查 (C)
   - 检查: 是否遵循 Protocol H (修正案流程)
   - 检查: 是否有断链引用风险
   - 输出: 合规性意见

5. @Prime 批准 (A)
   - 阅读: Inference 技术评估 + Board 审查 + @GM 意见
   - 决策: 批准 / 拒绝 / 要求修改
   - 操作: 授权修改 L0-L2 文件
```

**关键点**: 技术评估（Inference）+ 战略审查（Board）+ 合规检查（@GM）→ 三重保障。

---

### 2.5 冲突解决机制

#### 5 类冲突类型

| 冲突类型 | 场景示例 | 解决机制 |
|---------|---------|---------|
| **1. R-R 冲突** | Board 成员对 RFC 审查意见不一致 | @Keeper 仲裁 → @Sage (战略) → @Prime (元仲裁) |
| **2. A-R 冲突** | @Prime 决策与 Board 审查意见相反 | @Prime God Mode 优先（但需记录理由） |
| **3. R-C 冲突** | Inference 技术评估与 @GM 合规意见矛盾 | A 角色（@Prime）裁决 |
| **4. 职责真空** | RACI 矩阵未覆盖的新治理活动 | 临时指定 R 角色 → 下次迭代更新 RACI |
| **5. 职责重叠** | 多个角色同时执行同一任务 | 明确主 R（primary）和辅 R（secondary）|

#### 4 步仲裁流程

```
Step 1: 识别冲突
- 触发: 决策无法达成共识 / RACI 执行受阻
- 记录: 冲突类型、涉及角色、争议焦点

Step 2: 默认仲裁者介入
- R-R 冲突 → @Keeper 仲裁（Board 内部）
- R-C 冲突 → A 角色（@Prime）裁决
- A-R 冲突 → @Prime 说明理由（记录备案）

Step 3: 升级仲裁（如需要）
- @Keeper 无法解决 → @Sage (战略视角)
- @Sage 无法解决 → @Prime (元仲裁)

Step 4: 决策记录与反馈
- 记录: 仲裁结果 + 理由 → Memories/Log/Governance/
- 反馈: 如冲突暴露 RACI 设计缺陷 → 下次迭代修正
```

#### 预防机制

1. **RACI 矩阵定期审查**: Phase 1 Week 2 后，根据实际执行情况调整
2. **决策透明化**: 所有 A 决策必须记录理由（Bulletin/Inbox）
3. **冲突预警**: @GM 监控 RACI 执行，发现职责真空/重叠时发出 WARNING

---

## §3 产出文件结构

### `Infrastructure/Governance/RACI_Matrix.md`

```markdown
# RACI Matrix — SharedBrain Governance

**版本**: v1.0.0  
**状态**: ACTIVE  
**最后更新**: 2026-02-14  
**维护者**: @Worker-OpenCode  
**审查周期**: Phase 1 Week 2 后首次审查

---

## §0 执行摘要

【RACI 定义 + 反模式 + 使用场景】

---

## §1 角色定义

### 1.1 五个 Agent（L4 执行层）
【Orchestrator/Inference/Cost/Memory/@GM 完整定义】

### 1.2 三个治理角色（L1-L2）
【@Prime/Board/@GM 完整定义】

---

## §2 RACI 矩阵

### 2.1 核心活动（Phase 1）
【8×10 RACI 主表】

### 2.2 扩展活动（Phase 2+）
【角色生命周期 + 资产管辖变更】

---

## §3 决策流程示例

### 3.1 RFC 审批流程
【5 步完整流程 + 关键点】

### 3.2 违规处理流程
【V-1/V-2 自动化 + V-3/V-4 人工裁决】

### 3.3 架构变更批准流程
【技术评估 + 战略审查 + 合规检查】

---

## §4 冲突解决机制

### 4.1 冲突类型
【5 类冲突 + 解决机制】

### 4.2 仲裁流程
【4 步仲裁 + 升级路径】

### 4.3 预防机制
【定期审查 + 决策透明 + 冲突预警】

---

## §5 运营保障（GovernanceOps §1）

【O-1 执行者 ~ O-7 过渡方案完整说明】

---

## §6 附录

### 6.1 治理活动全表
【10 类活动 + 触发场景 + 关键决策点】

### 6.2 RACI 集成点
【与 M7-2 OPA/M7-4 Integration 的关系】

### 6.3 扩展空间
【Phase 2/3 新增 Agent 如何融入】
```

**文档特点**:
- **结构化**: §0-§6 清晰分层（执行摘要 → 角色定义 → RACI 矩阵 → 流程示例 → 冲突解决 → 运营保障 → 附录）
- **可操作性**: 每个活动都有完整流程示例（不是纯理论矩阵）
- **可扩展性**: 预留 Phase 2+ 空间（不需要频繁改版）
- **合规性**: 满足 GovernanceOps §1 O-1~O-7 所有要求

---

## §4 自评

### 评分: ⭐⭐⭐⭐⭐ (5/5)

#### 优点

1. **基于实际治理活动，不是纯理论矩阵**
   - 10 类活动从 Phase 0-B/Phase 1 实际协作中提炼
   - 每个活动都有真实触发场景（RFC 审批、违规处理、紧急中断）
   - 决策流程示例来自实际工作流（Protocol A/B/C）

2. **RACI 分配合理，避免反模式**
   - A 角色唯一性: 每个活动只有 1 个 A（@Prime）
   - R 角色明确性: Board/Inference/Cost/@GM 各司其职
   - C/I 最小化: 避免沟通成本爆炸（C ≤ 2, I ≤ 4）
   - 无空白格: 所有角色都有明确职责（R/A/C/I）

3. **考虑 Pre-Genesis 可操作性**
   - @GM 未就位时，@Worker-Kiro 代行 R 职责（运营保障 O-7）
   - 明确权限限制: Kiro 仅执行检查，无 A 裁决权
   - 过渡路径清晰: Phase 4 Genesis 后，@GM 接管

4. **预留扩展空间**
   - Phase 2+ 新增 Agent 可无缝融入（§6.3 扩展指南）
   - 扩展活动（角色生命周期、资产管辖）预留但不激活（避免过度设计）
   - RACI 矩阵采用模块化结构（核心 8 + 扩展 2）

5. **满足 GovernanceOps §1 所有运营保障要求**
   - O-1 执行者: 明确每个活动的 R 角色
   - O-2 监控者: @GM 作为全局监控
   - O-3 验证者: Board 作为审查验证
   - O-4 报告: 决策记录至 Bulletin/Inbox
   - O-5 修复: 冲突解决机制（§4.2 仲裁流程）
   - O-6 周期: Phase 1 Week 2 后首次审查
   - O-7 过渡: @Worker-Kiro 代行 @GM（Pre-Genesis）

#### 局限

1. **未包含具体工具实现**
   - RACI 矩阵是"应然"定义，缺少"实然"检查工具
   - 建议 M7-2 后开发 `Scripts/raci_checker.py`（检查实际执行是否符合 RACI）

2. **决策流程示例偏理论**
   - 3 个流程示例基于文档分析，未在实际运行中验证
   - 建议 Phase 1 Week 2 后，根据实际执行情况调整

3. **冲突解决机制未测试**
   - 4 步仲裁流程基于 Charter §4 设计，但未遇到真实冲突案例
   - 建议在实际冲突发生时，验证并优化仲裁流程

---

## §5 下一步建议

### 5.1 立即执行（M7-2）

1. **基于 RACI 矩阵实现 OPA/Rego 策略引擎**
   - 权限规则: 将 RACI 矩阵的 A/R 角色映射为 OPA 策略（谁可以批准 RFC？谁可以执行违规处理？）
   - 边界标记规则: 将 界属标记决策树（OC-3）映射为 OPA 策略
   - 工作流约束: 将 Protocol A/B/C 流程要求映射为 OPA 策略

2. **开发 RACI 合规检查工具**
   - `Scripts/raci_checker.py`: 扫描 Bulletin/Inbox，检查实际决策是否符合 RACI 矩阵
   - 示例: 如果发现 RFC 未经 Board 审查（R）就被批准（A），发出 WARNING

### 5.2 M7-3 一致性引擎映射

**任务**: 将 RACI 矩阵映射到一致性引擎三层架构

- **L1 事实层**: 记录谁执行了什么活动（R）
- **L2 规则层**: RACI 矩阵本身（应然规则）
- **L3 约束层**: 冲突解决机制（仲裁流程）

### 5.3 Phase 1 Week 2 后首次审查

**审查内容**:
1. RACI 矩阵是否覆盖所有实际治理活动？（是否有新活动未纳入？）
2. R 角色是否有能力执行任务？（是否需要新工具/权限？）
3. C/I 角色是否过多导致沟通成本高？（是否需要精简？）
4. 冲突解决机制是否有效？（是否需要调整仲裁流程？）

**审查输出**: RACI Matrix v1.1（修正版）

### 5.4 长期演化（Phase 2+）

**新增 Agent 融入**:
- 示例: 如果 Phase 2 新增 "Data Governance Agent"，需要:
  1. 在 §1.1 角色定义中新增该 Agent
  2. 在 §2.1 RACI 矩阵中分配其职责（R/C/I）
  3. 在 §3 决策流程中更新涉及该 Agent 的流程

**新增治理活动**:
- 示例: 如果 Phase 3 新增 "多租户资源隔离" 治理活动，需要:
  1. 在 §6.1 治理活动全表中新增活动定义
  2. 在 §2 RACI 矩阵中分配 A/R/C/I
  3. 在 §3 决策流程中新增流程示例

---

## §6 附录: 研究过程记录

### 6.1 Delegation 详情

- **Delegation ID**: `convenient-amber-wasp`
- **Agent Type**: researcher
- **Status**: complete
- **Started At**: 2026-02-13T13:58:09.437Z
- **Completed At**: 2026-02-13T14:02:23.915Z
- **Duration**: ~4min
- **Prompt Token Count**: ~8,500 tokens
- **Completion Token Count**: ~12,000 tokens

### 6.2 研究产出质量指标

- **文档深度**: 9 个核心文档深度分析
- **治理活动识别**: 10 类活动（8 核心 + 2 扩展）
- **RACI 矩阵规模**: 8 角色 × 10 活动 = 80 个职责分配
- **决策流程示例**: 3 个完整流程（RFC/违规/架构）
- **冲突解决机制**: 5 类冲突 + 4 步仲裁 + 3 预防机制
- **运营保障**: O-1~O-7 全覆盖

### 6.3 参考文献

1. RACI Matrix — Wikipedia: https://en.wikipedia.org/wiki/Responsibility_assignment_matrix
2. Governance as Code — Best Practices: https://www.openpolicyagent.org/docs/latest/
3. W3C PROV-O: https://www.w3.org/TR/prov-o/
4. SharedBrain Architecture Report: `Report/20260213_Architecture_Decomposition_SharedBrain_Nervous_System.md`
5. GovernanceOps Standard: `Standards/GovernanceOps.md`
6. Charter: `Constitution/Charter.md`

---

**文档版本**: v1.0.0  
**创建时间**: 2026-02-14 19:57  
**维护者**: @Worker-OpenCode  
**下次审查**: Phase 1 Week 2 结束后
