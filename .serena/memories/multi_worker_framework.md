---
Status: ACTIVE
Version: 1.0
Created: 2026-02-15
Owner: @Worker-Antigravity
Authority: .serena/INDEX.md
Layer: L4
Constraint: REQUIRED
---

# 多Worker协作框架设计 (2026-02-14)

## 核心协议对比

| 协议 | 核心定位 | 适用场景 | 关键特性 |
|:---|:---|:---|:---|
| **MCP** | 模型与工具集成 | Agent→工具 | 上下文注入、工具路由 |
| **ACP** | 本地边缘协作 | Worker集群 | 低延迟、去中心化、事件驱动 |
| **A2A** | 跨平台互操作 | 异构系统 | Agent Card、任务协作 |
| **ANP** | 去中心化网络 | 开放生态 | DID身份、链上声誉 |

## 框架核心架构

1. **入口层 (METAX)**: 解析用户命令
2. **协调层**: 任务分析、Worker匹配、计划生成
3. **消息总线**: ACP协议栈传递Task/Result/Status/Delegate/Confirm
4. **执行层**: Worker独立执行或构建Worker组

## 关键设计

### 任务流转
用户输入 → METAX解析 → 任务分析 → 子任务生成 → Worker匹配 → 任务分发 → Worker自主决策 → 结果聚合 → 输出交付

### Worker自主决策
- 评估: 能力匹配度、资源需求、时间窗口、优先级冲突
- 决策: 独立完成 | 构建Worker组 | 拒绝
- 协作模式: 并行独立/顺序依赖/层级指挥/临时编队

### 约束对齐L-1
- Will: 任务来源必须明确
- Constraint: 资源限制必须遵守
- Cognition: 决策必须可解释
- Fabrication: 产出必须可验证

## L-1 协作能力定义 (2026-02-14 新增)

### Will维度 (will.md)
- 新增内涵: Collaboration
- 新增公理: A4 - 协作能力
- 衍化: → MultiWorkerFramework

### Constraint维度 (constraint.md)
- 新增: 2.4 协作约束 (Collaboration Constraint)
- 定义: CoordinationBoundary, DelegationScope, ResourceSharing
- 对应: L2 MultiWorkerFramework

### 自愈机制
若L2失效，按L-1原则重建：
- Will: 明确协作意图
- Constraint: 定义协作边界
- 重建MultiWorkerFramework

## 约束体系扩展 (2026-02-14)

### 已创建文件

1. **L-1 层** (理论层)
   - `L-1_Philosophy/Constraint/constraint_extended.md`
   - 定义：FileConstraint / ArchitectureConstraint / ModelConstraint
   - 形式化摘要 + 详细解释

2. **L0 层** (规则层)
   - `L0/FileRule.md` - 文件治理规则
   - `L0/ArchitectureRule.md` - 架构约束规则
   - `L0/ModelRule.md` - 模型约束规则

### 约束体系完整性

| 约束类型 | L-1理论 | L0规则 | L1标准 |
|:---|:---:|:---:|:---:|
| 资源约束 | ✅ | ✅ | - |
| 时间约束 | - | ✅ | - |
| 协作约束 | ✅ | - | - |
| 文件约束 | ✅ | ✅ | - |
| 架构约束 | ✅ | ✅ | - |
| 模型约束 | ✅ | ✅ | - |

## 文件位置
- 框架定义: `/SharedBrain/Protocols/MultiWorkerFramework.md`