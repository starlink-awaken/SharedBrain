---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 09-output/INDEX.md
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: L4
Constraint: REQUIRED
Type: Knowledge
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



# RFC: 架构演进实施计划 — Phase 0-C & Phase 1

**Status**: APPROVED
**Version**: 1.0
**Owner**: '@Worker-Claude'
**Authority**: 06-context/INDEX.md
**Date**: '2026-02-15'
**Author**: '@Worker-Claude'
**Tier**: T1-Strategic
**Context**: 20260215-architecture-review.md
**Review**: Self-Review（历史链接：`../../../06-context/01-rfc/active/reviews/architecture-evolution/claude--self-review--20260215.md`）
**Review**: GLM (Approve)（历史链接：`../../../06-context/01-rfc/active/reviews/architecture-evolution/glm--review--20260215.md`）
**Review**: Antigravity (Approve with Conditions)（历史链接：`../../reviews/architecture-evolution/antigravity--review--20260215.md`）
**LTP-Status**: REVIEW
**Layer-Diagnosis**: L2
**Escalation-Required**: NO
**Completeness-Check**: PENDING
**Created**: 2026-02-15
**Layer**: L2
**Constraint**: REQUIRED

---

> **Status**: DRAFT
> **Date**: 2026-02-15
> **Author**: @Worker-Claude
> **Tier**: T1-Strategic
> **Context**: 20260215-architecture-review.md

---

## 1. 执行摘要

本提案基于 `20260215-architecture-review.md` 全面架构审查结果，制定从 **Phase 0-C** 到 **Phase 1** 的详细实施计划。

### 核心目标

| 阶段 | 时间 | 核心目标 | 预期产出 |
|:---|:---:|:---|:---|
| **Phase 0-C** | 2周 | 清理修复 | 断链修复、孤岛链接、L4优化 |
| **Phase 1** | 4周 | 固化自动化 | PCCP部署、版本明确化、工具链整合 |

### 关键指标

| 指标 | 当前值 | Phase 0-C目标 | Phase 1目标 |
|:---|:---:|:---:|:---:|
| 断链数 | 35 | 0 | 0 |
| 孤岛文件 | 365 (62.6%) | <100 (<20%) | 0 |
| 链接密度 | 0.54 | ≥1.0 | ≥1.5 |
| L4占比 | 66.4% | 50% | 40% |
| PCCP部署 | 0% | - | 100% |

---

## 2. 问题陈述

### 2.1 当前架构问题

根据 `20260215-architecture-review.md` 分析：

| # | 问题 | 严重度 | 根因 |
|:---|:---|:---:|:---|
| 1 | **365个孤岛文件** | 🔴 | L4膨胀+链接未建立 |
| 2 | **35个断链** | 🟠 | 引用失效文件 |
| 3 | **L4占比66%** | 🟠 | 理论层积累不足 |
| 4 | **PCCP未部署** | 🟠 | 代码实现待完成 |
| 5 | **版本升级条件模糊** | 🟡 | 规则未明确 |

### 2.2 影响分析

```
L4膨胀(66%) → 孤岛(62.6%) → 信息流动不畅 → 知识碎片化
                                      ↓
                              协作效率降低
                                      ↓
                              系统演化停滞
```

---

## 3. 提案详情

### 3.1 Phase 0-C: 清理与修复 (2周)

#### 3.1.1 任务T1: 断链修复

**任务描述**: 修复图谱中35个引用失效的链接

**技术方案**:
```python
# 断链修复流程
1. synapse.py validate --strict 生成断链清单
2. 分类处理:
   - 目标文件已删除 → 删除源引用
   - 目标文件已迁移 → 更新引用路径
   - 目标文件需创建 → 创建缺失文件
3. 重新验证: synapse.py validate
```

**文件变更**:
- 07-memory/01-feedback/*.md (更新引用)
- 09-output/01-reports/*.md (更新引用)

**产出**: 35个断链 → 0个

#### 3.1.2 任务T2: 孤岛链接建立

**任务描述**: 为365个孤立文件建立必要的层级链接

**技术方案**:
```python
# 孤岛链接建立流程
1. 聚类分析: 按层级/主题对孤岛文件分组
2. 链接策略:
   - L4 → L3: 每个文件链接到相关Actor/Protocol
   - L3 → L2: 每个文件链接到相关Standard/Protocol
   - L2 → L1: 链接到愿景文档
   - L1 → L0: 链接到元规则
3. 自动化工具: link_weaver.py
```

**文件变更**: 365个文件添加层级链接

**产出**: 孤岛 365 → <100

#### 3.1.3 任务T3: L4文件分层迁移

**任务描述**: 将L4中应属于L3的文件迁移到正确层级

**技术方案**:
```python
# L4分层迁移规则
L4 → L3:
  - 06-context/01-rfc/active/ → 保持L4 (RFC是动态上下文)
  - 10-support/01-scripts/ → L3 (工具是执行支撑)
  - 07-memory/02-knowledge/ → L3 (知识是运营资产)

L4 → L2:
  - 04-governance/ 保持L2 (治理文件)
  - 跨层引用检查: layer-flow.yaml
```

**文件变更**: ~50个文件重新分类

**产出**: L4占比 66.4% → 50%

#### 3.1.4 任务T4: UCF规则优化

**任务描述**: 优化约束规则，减少误报，提升执行效率

**技术方案**:
```yaml
# 规则优化策略
1. 细化exemptions:
   - 保留: METAX.md, Feedback/, Reports/
   - 新增: RFC文件引用哲学层的合理场景
2. 调整规则粒度:
   - 禁用过于宽泛的规则 (LF010)
   - 启用必要的规则 (LF001, LF002)
3. 添加规则文档:
   - 每条规则添加使用说明
   - 明确触发条件和豁免场景
```

**文件变更**:
- 04-governance/04-constraints/rules/*.yaml
- 04-governance/04-constraints/engine/evaluator.py

**产出**: 违规数 <5

---

### 3.2 Phase 1: 固化与自动化 (4周)

#### 3.2.1 任务T5: PCCP完整部署

**任务描述**: 完成Post-Change Closure Protocol的代码级实现

**技术方案**:
```python
# PCCP架构
├── 06-context/03-automation/
│   ├── post_change_trigger.py   # 触发器
│   ├── allocator.py              # Worker分配器
│   ├── templates/
│   │   ├── todo_templates.yaml  # TODO模板
│   │   └── triggers.yaml        # 触发配置
│   └── config.py                # 配置
│
└── 10-support/01-scripts/hooks/
    └── pccp-hook                # CI/CD集成
```

**触发类型**:
| 类型 | 触发条件 | 评估 |
|:---|:---|:---|
| RFC实施 | RFC状态→IMPLEMENTED | 效果评估 (7天) |
| 图谱更新 | graph.json变更 | 扩散审查 (3天) |
| 工具创建 | 新脚本创建 | 使用验证 (7天) |
| 规则变更 | rules/*.yaml修改 | 执行验证 (3天) |

**文件变更**: 新建 6个文件

**产出**: PCCP 0% → 100%

#### 3.2.2 任务T6: 版本升级规则定义

**任务描述**: 明确系统版本号升级的条件和流程

**技术方案**:
```markdown
# 版本号规则 (proposed)

版本格式: X.Y.Z
├── X (Major): 架构重大变更 (Genesis完成、L0重写)
├── Y (Minor): 协议/标准新增 (PCCP部署、TDS自动化)
└── Z (Patch): 常规修复/优化 (断链修复、孤岛链接)

升级触发条件:
├── 0.8.x → 0.9.0: Phase 0-C完成
├── 0.9.x → 1.0.0: Genesis完成
└── 1.x.x → 2.0.0: 自治能力达成
```

**文件变更**:
- 07-memory/04-state/pre_genesis_state.md
- 新增: 04-governance/02-standards/version-management.md

**产出**: 版本规则文档

#### 3.2.3 任务T7: 工具链整合

**任务描述**: 将 synapse, governance_check, derive, constraint 整合为统一CLI

**技术方案**:
```python
# 统一CLI架构
synapse_cli.py
├── graph build        # 图谱构建
├── graph validate    # 图谱校验
├── graph health      # 健康报告
├── constraint check  # 约束检查
├── constraint derive # 形式化推导
├── governance check  # 治理检查
├── lpp promote       # 层级归纳
├── pccp trigger     # 变更闭环
└── version show     # 版本信息

# 集成方式
- 统一入口: synapse_cli.py
- 子命令: --help 查看
- 配置: ~/.sharedbrain/config.yaml
```

**文件变更**:
- 10-support/01-scripts/synapse_cli.py (新建)
- 10-support/01-scripts/synapse.py (重构)

**产出**: 统一CLI工具

#### 3.2.4 任务T8: TDS自动化原型

**任务描述**: 实现Task Dispatch System的自动化原型

**技术方案**:
```python
# TDS自动化流程
1. 任务入口:
   - RFC审批通过 → 自动创建实施任务
   - Board决议 → 自动创建执行任务

2. Worker匹配:
   - skill_match(): 技能匹配度
   - workload_score(): 负载均衡
   - availability(): 在线状态

3. 分配算法:
   score = skill_match * 0.5 + workload * 0.3 + availability * 0.2

4. 通知机制:
   - Inbox消息 → 任务分配
   - Bulletin广播 → 重要任务
```

**文件变更**:
- 06-context/03-automation/task_dispatcher.py (新建)

**产出**: TDS原型可用

---

## 4. 实施时间线

### 4.1 详细时间表

| 阶段 | 周 | 任务 | 产出 | 依赖 |
|:---|:---:|:---|:---|:---|
| **0-C** | Week 1 | T1.1 断链分析 | 断链清单 | - |
| **0-C** | Week 1 | T1.2 断链修复 | 0断链 | T1.1 |
| **0-C** | Week 1 | T2.1 孤岛聚类 | 分组报告 | - |
| **0-C** | Week 2 | T2.2 链接建立 | <100孤岛 | T2.1 |
| **0-C** | Week 2 | T3 L4迁移 | L4 50% | T2.2 |
| **0-C** | Week 2 | T4 UCF优化 | <5违规 | - |
| **1** | Week 3 | T5.1 PCCP设计 | 技术方案 | - |
| **1** | Week 3 | T5.2 PCCP实现 | 代码完成 | T5.1 |
| **1** | Week 3 | T6 版本规则 | 文档完成 | - |
| **1** | Week 4 | T7 工具链整合 | 统一CLI | - |
| **1** | Week 4 | T8 TDS原型 | 原型可用 | - |

### 4.2 里程碑

| 里程碑 | 时间 | 验收标准 |
|:---|:---:|:---|
| **M1** | Week 1 | 断链修复完成，35→0 |
| **M2** | Week 2 | 孤岛链接完成，<100 |
| **M3** | Week 2 | Phase 0-C完成，验收通过 |
| **M4** | Week 3 | PCCP代码完成 |
| **M5** | Week 4 | 工具链整合完成 |
| **M6** | Week 4 | Phase 1完成，版本→0.9.0 |

---

## 5. 运营保障 (GovernanceOps) — MANDATORY

> 依据 `Standards/GovernanceOps.md` §1。必须回答 O-1 ~ O-7。

| # | 维度 | 声明 |
| :--- | :------- | :----------------- |
| O-1 | 执行者 | @Worker-Claude (T1-T4), @Worker-Kiro (T5-T8) |
| O-2 | 监督者 | @Worker-Antigravity |
| O-3 | 触发条件 | 每周Review会议 + 里程碑达成 |
| O-4 | 违规后果 | 延期→任务重新分配，质量问题→返工 |
| O-5 | 资源需求 | Token: 预计 50K tokens, Time: 6周 |
| O-6 | 权限需求 | L3-L4读写权限 |
| O-7 | 过渡方案 | Pre-Genesis期间由协调者人工跟进 |

---

## 6. 影响分析

### 6.1 受影响组件

| 组件 | 影响 | 变更类型 |
|:---|:---|:---|
| .brain/graph.json | 高 | 链接重建 |
| 04-governance/04-constraints/ | 中 | 规则优化 |
| 06-context/03-automation/ | 高 | 新增PCCP |
| 10-support/01-scripts/ | 中 | CLI整合 |
| 07-memory/04-state/ | 中 | 版本更新 |

### 6.2 向后兼容性

| 组件 | 兼容性 | 说明 |
|:---|:---:|:---|
| synapse.py | ✅ | CLI新增子命令，向后兼容 |
| graph.json | ⚠️ | 链接结构变化，需重新build |
| Worker profile | ✅ | 无影响 |

---

## 7. 替代方案

### 方案A: 渐进式实施 (推荐)

- 优点: 风险可控，成果可见
- 缺点: 时间较长

### 方案B: 并行实施

- 优点: 时间缩短
- 缺点: 资源冲突，风险高

### 方案C: 外部承包

- 优点: 释放内部资源
- 缺点: 质量难控

**选择**: 方案A (渐进式)

---

## 8. 风险评估

### 8.1 技术风险

| 风险 | 等级 | 缓解措施 |
|:---|:---:|:---|
| 孤岛链接误判 | 🟠 中 | 先分析后执行，保留回滚 |
| PCCP复杂度 | 🟠 中 | 分阶段实现，MVP先上 |
| 工具链冲突 | 🟡 低 | 充分测试，灰度发布 |

### 8.2 管理风险

| 风险 | 等级 | 缓解措施 |
|:---|:---:|:---|
| 资源不足 | 🟠 中 | 预留buffer，请求增援 |
| 优先级冲突 | 🟡 低 | 与Board对齐，周会同步 |

---

## 9. 验收标准 (Success Metrics) — MANDATORY

### 9.1 Phase 0-C 验收

| # | 指标 | 当前值 | 目标值 | 验证方法 |
|:---|:---|:---:|:---:|:---|
| 1 | 断链数 | 35 | 0 | synapse.py validate |
| 2 | 孤岛文件 | 365 | <100 | graph.json分析 |
| 3 | 链接密度 | 0.54 | ≥1.0 | 统计计算 |
| 4 | L4占比 | 66.4% | 50% | layermap统计 |
| 5 | UCF违规 | 13 | <5 | cli.py check |

### 9.2 Phase 1 验收

| # | 指标 | 当前值 | 目标值 | 验证方法 |
|:---|:---|:---:|:---:|:---|
| 1 | PCCP部署 | 0% | 100% | 代码审查 |
| 2 | 版本规则 | 无 | 有 | 文档存在 |
| 3 | 工具链 | 分散 | 统一 | CLI测试 |
| 4 | TDS原型 | 无 | 可用 | 功能测试 |
| 5 | 系统版本 | 0.8.4 | 0.9.0 | state文件 |

---

## 10. 资源需求

### 10.1 人力资源

| Worker | 角色 | 投入时间 |
|:---|:---|:---|
| @Worker-Claude | 首席工程师 | 60% |
| @Worker-Kiro | 协调者 | 30% |
| @Worker-Antigravity | 评审者 | 10% |

### 10.2 技术资源

| 资源 | 需求 |
|:---|:---|
| Token预算 | ~50K tokens |
| 工具开发 | 新建 8 个文件 |
| 文档更新 | 修改 15+ 文件 |

---

## 11. 后续工作

- [ ] Phase 0-C 实施 (T1-T4)
- [ ] Phase 0-C 验收 (M1-M3)
- [ ] Phase 1 实施 (T5-T8)
- [ ] Phase 1 验收 (M4-M6)
- [ ] 版本升级至 0.9.0

---

## 12. 决策请求

**本RFC需要审批的内容**:

1. ✅ 实施计划: Phase 0-C + Phase 1
2. ✅ 时间线: 6周 (2周+4周)
3. ✅ 资源分配: Claude 60%, Kiro 30%
4. ✅ 验收标准: 10项指标

**请审议并批准进入实施阶段。**

---

*RFC Version: 1.0*
*Author: @Worker-Claude*
*Layer: L2 (Governance)*
*Created: 2026-02-15*
*LTP-Status: REVIEW*
