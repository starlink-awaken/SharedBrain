---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# Unified-Workflow-Hub：统一工作流中心

来源: https://github.com/starlink-awaken/Unified-Workflow-Hub
标签: #github #skills #workflow #agent #orchestration
收集日期: 2026-03-25

## 核心观点

> Unified-Workflow-Hub 是统一 AI 能力平台，整合六大子系统（感知、思考、规划、执行、验证、复盘）提供完整工作流闭环。支持智能路由、灵活组合、容错降级，是连接意图与能力的战略层（前额叶皮层），将严谨执行委托给运动皮层（Genesis Cortex）。

## 系统架构

```
                         ┌──────────────────────────────────────────┐
                         │                   Unified-Workflow-Hub                  │
                         │            (统一入口 + 智能路由)          │
                         └────────────────────┬───────────────────┘
                                                │
        ┌─────────────┬─────────────┬────────────┼─────────────┬─────────────┐
        │             │             │            │             │             │
        ▼             ▼             ▼            ▼             ▼             ▼
   ┌─────────┐   ┌─────────┐   ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐
   │Percep- │   │Thinking │   │Planning  │ │Execution │ │Verifi-   │ │Reflection│
   │tion    │◄─►│System   │◄─►│System    │ │System    │ │cation    │ │System    │
   └─────────┘   └─────────┘   └──────────┘ └──────────┘ └──────────┘ └──────────┘
        │             │             │            │             │             │
        └─────────────┴─────────────┴────────────┴─────────────┴─────────────┘
                                                │
                                       ┌────────▼────────┐
                                       │   State Manager  │
                                       │   状态管理       │
                                       └─────────────────┘
```

## 六大子系统

### PerceptionSystem（感知系统）- AggreResearch

| 能力 | 触发词 | 说明 | 状态 |
|------|--------|------|------|
| QuickSearch | "搜索"、"查一下" | 快速事实查询 | ✅ |
| Research | "调研"、"研究" | 标准研究分析 | ✅ |
| DeepResearch | "深度调研" | 深度系统性研究 | ✅ |
| DeepReport | "深度报告" | Manus级深度报告 | ✅ |
| RAGIndex | "建索引" | 知识索引 | ✅ |
| RAGQuery | "查询笔记" | 知识检索 | ✅ |
| UnifiedSearch | "搜索我" | 跨数据源搜索 | ✅ |
| DataSync | "同步" | 个人数据同步 | ✅ |
| BrowserScrape | "抓取" | 浏览器抓取 | ✅ |
| OSINTInvestigation | "调查" | OSINT调查 | ✅ |

### ThinkingSystem（思考系统）

| 能力 | 触发词 | 说明 | 状态 |
|------|--------|------|------|
| FirstPrinciples | "本质"、"根本原因" | 第一性原理 | ✅ |
| Council | "多角度"、"权衡" | 多角度辩论 | ✅ |
| BeCreative | "创意"、"创新" | 创意发散 | ✅ |
| RedTeam | "风险"、"问题" | 风险分析 | ✅ |
| Science | "验证"、"假设" | 科学验证 | ✅ |
| Synthesis | "综合分析" | 综合分析 | ✅ |

### PlanningSystem（规划系统）

| 能力 | 触发词 | 说明 | 状态 |
|------|--------|------|------|
| TaskDecomposition | "分解任务" | 任务分解 | ✅ |
| DependencyAnalysis | "依赖"、"先后" | 依赖分析 | ✅ |
| TimelinePlanning | "时间安排" | 时间规划 | ✅ |
| ResourcePlanning | "资源"、"成本" | 资源规划 | ✅ |
| RiskAssessment | "风险评估" | 风险评估 | ✅ |
| ComprehensivePlan | "完整计划" | 完整计划 | ✅ |

### ExecutionSystem（执行系统）

| 能力 | 触发词 | 说明 | 状态 |
|------|--------|------|------|
| TaskExecution | "执行"、"开始做" | 任务执行 | ✅ |
| ProgressTracking | "进度" | 进度追踪 | ✅ |
| StateManagement | "暂停"、"继续" | 状态管理 | ✅ |
| ErrorHandling | "重试"、"出错" | 异常处理 | ✅ |
| Completion | "完成" | 完成处理 | ✅ |
| ParallelExecution | "并行" | 并行执行 | ✅ |

### VerificationSystem（验证系统）

| 能力 | 触发词 | 说明 | 状态 |
|------|--------|------|------|
| CodeVerification | "检查代码" | 代码验证 | ✅ |
| LogicVerification | "逻辑对不对" | 逻辑验证 | ✅ |
| QualityVerification | "质量如何" | 质量验证 | ✅ |
| ResultVerification | "结果对不对" | 结果验证 | ✅ |

### ReflectionSystem（复盘系统）

| 能力 | 触发词 | 说明 | 状态 |
|------|--------|------|------|
| ProjectRetro | "复盘"、"总结" | 项目复盘 | ✅ |
| IncidentRetro | "事故" | 事件复盘 | ✅ |
| PrincipleExtraction | "提炼原则" | 原则提炼 | ✅ |
| Knowledge沉淀 | "沉淀"、"知识库" | 知识沉淀 | ✅ |

## 五套核心工作流

### 工作流选择指南

| 场景复杂度 | 适合工作流 | 说明 |
|------------|------------|------|
| ⭐ | QuickCheckWorkflow | 快速验证/检查 |
| ⭐⭐ | ThinkPlanWorkflow | 思考+规划 |
| ⭐⭐⭐ | ExecuteVerifyWorkflow | 执行+验证 |
| ⭐⭐⭐⭐ | AnalysisPlanWorkflow | 深度分析+规划 |
| ⭐⭐⭐⭐⭐ | FullCycleWorkflow | 完整流程 |

### QuickCheckWorkflow - 快速检查
```
触发: "检查一下"、"有没有问题"、"快速验证"
流程: 意图识别 → 选择验证方式 → 执行验证 → 返回结果
复杂度: ⭐
```

### ThinkPlanWorkflow - 思考规划
```
触发: "思考怎么做"、"分析后规划"
流程: 思考(FirstPrinciples/Council/RedTeam) → 规划(ComprehensivePlan)
复杂度: ⭐⭐
```

### ExecuteVerifyWorkflow - 执行验证
```
触发: "做一下然后检查"、"执行并验证"
流程: 规划(Quick) → 执行 → 验证 → 复盘(可选)
复杂度: ⭐⭐⭐
```

### AnalysisPlanWorkflow - 分析规划
```
触发: "深入分析"、"详细调研"、"全面评估"
流程: 深度感知 → 多角度思考 → 完整规划
复杂度: ⭐⭐⭐⭐
```

### FullCycleWorkflow - 完整流程
```
触发: "从头做到尾"、"完整方案"
流程: 感知 → 思考 → 规划 → 执行 → 验证 → 复盘 → 迭代(可选)
复杂度: ⭐⭐⭐⭐⭐
```

## 智能路由规则

### 触发词 → 工作流映射

| 触发词 | 工作流 | 优先级 |
|--------|--------|--------|
| "完整"、"从头到尾" | FullCycleWorkflow | 1 |
| "深入分析"、"详细调研" | AnalysisPlanWorkflow | 1 |
| "规划并执行"、"怎么做" | ExecuteVerifyWorkflow | 1 |
| "思考怎么做" | ThinkPlanWorkflow | 1 |
| "检查"、"有没有问题" | QuickCheckWorkflow | 1 |
| "敏捷"、"迭代" | FullCycleWorkflow(迭代模式) | 1 |
| "赶紧开始"、"马上做" | ExecuteVerifyWorkflow(快速) | 1 |

## 状态管理

### 会话内状态

```
ExecutionSystem/StateManagement 负责管理：
├── 当前任务状态 (pending/running/completed/failed)
├── 执行进度 (X/Y 任务)
├── 中间结果 (临时数据)
└── 断点信息 (失败时的恢复点)
```

### 跨会话持久化

```
状态存储位置: ~/.claude/pai-os/state/
├── projects/
│   └── {project-id}/
│       ├── state.json      # 项目状态
│       ├── progress.json    # 进度详情
│       └── checkpoints/    # 断点列表
└── sessions/
    └── {session-id}/       # 会话状态
```

### 断点续传

```
恢复流程:
1. 加载最近状态
2. 识别最后成功的步骤
3. 从断点继续执行
4. 跳过已完成任务
```

## 错误处理与降级

### 错误类型与策略

| 错误类型 | 处理策略 | 重试次数 |
|----------|----------|----------|
| 网络超时 | 等待+重试 | 3次 |
| 子系统失败 | 降级到备用能力 | 2次 |
| 验证失败 | 记录并继续/回滚 | 1次 |
| 权限错误 | 提示用户 | 0次 |
| 未知错误 | 记录+降级 | 2次 |

### 超时配置

| 子系统 | 超时 | 说明 |
|--------|------|------|
| PerceptionSystem | 60s | 搜索/调研类 |
| ThinkingSystem | 120s | 深度思考类 |
| PlanningSystem | 30s | 规划类 |
| ExecutionSystem | 300s | 执行类(可配置) |
| VerificationSystem | 60s | 验证类 |
| ReflectionSystem | 30s | 复盘类 |

## Genesis Cortex 集成（双脑系统）

Unified-Workflow-Hub 作为 Genesis 系统的**战略层（前额叶皮层）**，通过 Genesis Cortex Bridge 将严谨执行委托给**机械层（运动皮层）**。

### Bridge 工具

| 子系统 | Cortex 工具 | 描述 |
|--------|-------------|------|
| **Perception** | `cortex_perceive` | 使用 Toolkit 搜索引擎执行深度研究 |
| **Thinking** | `cortex_think` | 应用严谨算法（AlgorithmEngine）或认知模式（Fabric） |
| **Planning** | `cortex_plan` | 生成包含资源和约束分析的结构化计划 |
| **Execution** | `cortex_execute` | 通过 TeamManager 将任务分派给子代理 |
| **Verification** | `cortex_verify` | 根据特定标准验证制品 |
| **Reflection** | `cortex_reflect` | 更新长期记忆并提取经验教训（Telos） |

## PAI Algorithm 深度集成

### ISC 传递机制

```
PAI Algorithm                    Unified-Workflow-Hub
    │
    ├── ISC: "代码无语法错误"
    │        │
    │        ▼
    │   VerificationSystem/CodeVerification
    │        │
    │        ▼
    │   返回: 验证结果 + 证据
    │
    ├── ISC: "生成完整计划"
    │        │
    │        ▼
    │   FullCycleWorkflow
    │        │
    │        ▼
    │   返回: 完整计划 + 里程碑
    │
    └── ISC: "确保项目按时完成"
             │
             ▼
         ExecutionSystem + ProgressTracking
             │
             ▼
         返回: 进度状态 + 预测
```

### Phase 映射增强

```
PAI Algorithm      Unified-Workflow-Hub能力              ISC处理
────────────────────────────────────────────────────────
OBSERVE          PerceptionSystem        收集→验证
                  │
THINK    ──────►  ThinkingSystem    ─────► 分析→ISC更新
                  │
PLAN     ──────►  PlanningSystem   ─────► 计划→ISC对齐
                  │
EXECUTE  ──────►  ExecutionSystem  ─────► 执行→状态更新
                  │
VERIFY   ──────►  VerificationSystem ────► 验证→ISC比对
                  │
LEARN    ──────►  ReflectionSystem  ─────► 复盘→原则沉淀
```

## 使用示例

### 直接调用子系统能力

```
用户：帮我用第一性原理分析这个问题
→ Unified-Workflow-Hub → ThinkingSystem/FirstPrinciples
→ 返回: 本质分析

用户：查一下最新的AI新闻
→ Unified-Workflow-Hub → PerceptionSystem/QuickSearch
→ 返回: 新闻列表

用户：检查这段代码有没有bug
→ Unified-Workflow-Hub → VerificationSystem/CodeVerification
→ 返回: 检查报告
```

### 使用工作流

```
用户：帮我从头做到尾
→ Unified-Workflow-Hub → FullCycleWorkflow
→ 感知 → 思考 → 规划 → 执行 → 验证 → 复盘
→ 返回: 完整报告

用户：快速检查一下
→ Unified-Workflow-Hub → QuickCheckWorkflow
→ 返回: 验证结果

用户：帮我分析并规划
→ Unified-Workflow-Hub → AnalysisPlanWorkflow
→ 返回: 分析报告 + 规划方案
```

## 核心价值

- **统一入口**：一个 Skill 解决所有 AI 能力需求
- **智能路由**：自动分析意图，路由到最合适的子系统
- **完整工作流**：支持从思考到复盘的完整闭环
- **灵活组合**：各子系统可独立使用，也可组合使用
- **容错降级**：完善的错误处理和降级机制

---

**作者**: starlink-awaken
**许可证**: 需查看仓库
**分类**: GitHub Skills / Workflow / Agent Orchestration / AI Platform
