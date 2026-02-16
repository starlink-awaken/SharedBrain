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



# 📋 SharedBrain Protocols 目录

> **协议总览与职责边界定义**
> **版本**: v1.0
> **最后更新**: 2026-02-12
> **Status**: Pre-v2 遗产 — Architecture v2 后协议体系将重新整合

---

> ⚠️ **Pre-v2 说明**: 本目录的协议定义来自 Architecture v2 之前的旧 B.D.S.K. 四角色模型。
> Architecture v2 Genesis (APPROVED) 引入了 L0-L4 五层架构和 Soul Interface 角色接口标准。
> 协议中引用的 @Builder/@Devil/@Sage/@Keeper 角色将在 Task 0-A-6 (孵化董事会) 后按新架构升级。
> 协议的核心理念 (Research First、状态对齐等) 仍然有效，已被 L0 元规则继承。

---

## 快速参考

| 协议 | 用途 | 触发条件 | 复杂度 | 参与角色 |
|:---|:---|:---|:---:|:---|
| **[MultiWorkerFramework](MultiWorkerFramework.md)** | 多Worker协作 | /演化等命令触发 | 高 | Worker集群 |
| **[Protocol A](Protocol_A.md)** | 深度决策 (Deep-Dive) | 战略规划 | 高 | 全员 |
| **[Protocol B](Protocol_B.md)** | 快速迭代 (Sprint) | 具体功能 | 中 | Builder+Devil+Sage |
| **[Protocol C](Protocol_C.md)** | 复盘 (Review) | 周期结束 | 中 | Keeper+Devil+Sage |
| **[Protocol R](R-Research.md)** | 调研 (Research) | A/B 前置 | 低 | 单人 |
| **[D](D-Etch.md)** | 知识沉淀 | 新发现 | 低 | Sage+Keeper |
| **[H](H-Heartbeat.md)** | 状态对齐 | 每3-5轮 | 低 | Keeper |
| **[C-Hive](C-Hive.md)** | 多 Agent 通信 | 任务/RFC/标准事件 | 中 | 所有 Agent |

---

## 协议选择决策树

```
                        用户发起议题
                              │
                              ↓
              ┌───────────────┴───────────────┐
              │                               │
          "需要调研吗？"                  "已有数据"
              │                               │
        ┌─────┴─────┐                 ┌───────┴───────┐
        │           │                 │               │
       Yes         No           "问题复杂度？"
        │           │                 │               │
        ↓           ↓            ┌────┴────┐    ┌────┴────┐
       [R]       "是执行      低         中        高
        │         还是战略？"      │           │          │
        ↓           │           [B]         [B]        [A]
        │           │             │           │          │
        ↓           ↓             ↓           ↓          ↓
   调研完成？      [B]          复盘？      复盘？      复盘？
        │           │             │           │          │
   ┌────┴────┐      │            [C]         [C]        [C]
   │         │      │             │           │          │
  Yes        No     │             └────┬──────┴────┬─────┘
   │         │      │                  │           │
   ↓         ↓      │                  ↓           ↓
[D沉淀]   继续调研   │               [D沉淀]     [D沉淀]
                    │
                    ↓
               [C复盘]
```

---

## 职责边界详细说明

### 1. Protocol R (Research) - 调研

**核心职责**: 为决策提供数据基础

| 维度 | 说明 |
|:---|:---|
| **输入** | 议题/问题描述 |
| **输出** | 调研报告 (Memories/Knowledge/) |
| **强制前置** | Protocol A/B 启动前必须执行 |
| **角色** | 用户或AI独立执行 |
| **深度选项** | shallow / medium / deep |

**边界区分**:
- ✅ R 负责收集信息，不做决策建议
- ❌ R 不产出 Action Items（那是 B 的事）

---

### 2. Protocol A (Deep-Dive) - 深度决策

**核心职责**: 战略级问题的多角色博弈

| 维度 | 说明 |
|:---|:---|
| **输入** | 调研报告 + 战略议题 |
| **输出** | 决策备忘录 + 任务清单 |
| **参与角色** | Builder → Devil → Sage → Keeper |
| **适用场景** | 架构选型、人生方向、重大投资 |

**流程阶段**:
```
Proposal → Divergence(Builder/Devil对抗) → Clarification(Sage追问) → Convergence(Sage输出+Keeper归档)
```

**边界区分**:
- ✅ A 处理战略问题（Why/What）
- ❌ A 不处理具体实现（How to code） → 转 Protocol B

---

### 3. Protocol B (Sprint) - 快速迭代

**核心职责**: 高效执行具体任务

| 维度 | 说明 |
|:---|:---|
| **输入** | 任务清单 (from A) 或明确需求 |
| **输出** | 代码 / 产品 / 文档 |
| **参与角色** | Builder (主导) + Devil (Review) |
| **适用场景** | 功能开发、Bug修复、常规文档 |

**流程阶段**:
```
Analysis → Implementation → Verification → Delivery
```

**边界区分**:
- ✅ B 关注交付速度和质量
- ❌ B 不重新讨论战略方向（那是 A 的事）

---

### 4. Protocol C (Review) - 复盘

**核心职责**: 持续改进与学习

| 维度 | 说明 |
|:---|:---|
| **输入** | 过程数据 / 结果反馈 |
| **输出** | 复盘报告 + 改进项 (Action Items) |
| **参与角色** | Keeper (主导) + 全员 |
| **适用场景** | 阶段结束、故障复盘 |

**边界区分**:
- ✅ C 关注过程改进 (Process Improvement)
- ❌ C 不做具体执行 → 产出 Action Items 进 Inbox

---

### 5. Protocol D (Etch) - 刻蚀/内化

**核心职责**: 将非结构化知识转化为结构化知识

| 维度 | 说明 |
|:---|:---|
| **输入** | 非结构化对话/笔记 |
| **输出** | 结构化 Markdown 存入 Knowledge/ |
| **参与角色** | Sage → Keeper |
| **触发条件** | 发现新知识时 |

**边界区分**:
- ✅ D 转化知识，不评估价值
- ❌ D 不做决策建议（那是 A/B 的事）

---

### 6. Protocol H (Heartbeat) - 状态对齐

**核心职责**: 确保多轮对话后的状态同步

| 维度 | 说明 |
|:---|:---|
| **输入** | 当前对话状态 |
| **输出** | 对齐总结 |
| **参与角色** | Keeper（单方面） |
| **触发条件** | 每 3-5 轮或议题切换 |

**边界区分**:
- ✅ H 确认状态，不改变方向
- ❌ H 不产出任何实质性产出（那是其他协议的事）

---

## 常见问题：协议选择

### Q1: 什么时候用 A 而不是 B？

| 判断维度 | Protocol A | Protocol B |
|:---|:---|:---|
| **决策影响** | 长期/不可逆 | 短期/可逆 |
| **回退成本** | 高 | 低 |
| **时间投入** | 多轮讨论 | 单轮交锋 |
| **典型问题** | "要不要做微服务？" | "用哪个库实现？" |

### Q2: 可以跳过 R 直接执行 A/B 吗？

**绝对不可以！**

```
❌ 错误示范:
用户: "我们要不要用 Rust？"
AI: "好啊，用 Protocol A 讨论！"
[没有调研数据]
→ 产出: 基于猜测的决策备忘录
→ 问题: 违背 Research First 原则

✅ 正确示范:
用户: "我们要不要用 Rust？"
AI: "好问题！先用 Protocol R 调研 Rust 在我们场景的适用性。"
[执行 R 调研]
→ 产出: 调研报告
→ 下一步: 基于数据启动 Protocol A
```

### Q3: H 和 C 有什么区别？

| 对比维度 | Protocol H | Protocol C |
|:---|:---|:---|
| **时间尺度** | 即时（每3-5轮） | 周期性（每周/项目） |
| **范围** | 当前对话 | 历史周期 |
| **产出** | 状态对齐总结 | Learnings 归档 |
| **主动性** | 自动触发 | 手动触发 |

### Q4: 多个协议可以并行吗？

**不建议**。协议之间存在数据依赖：

```
正确顺序:
R → A → C → D
R → B → C → D

不建议:
A → R (没有数据怎么做决策？)
C → A (没有决策复盘什么？)
```

---

## 协议文件索引

| 协议 | 文件 | 状态 |
|:---|:---|:---|
| R | [R-Research.md](R-Research.md) | ✅ 已实现 |
| A | [Protocol_A.md](Protocol_A.md) | ✅ 已实现 |
| B | [Protocol_B.md](Protocol_B.md) | ✅ 已实现 |
| C | [Protocol_C.md](Protocol_C.md) | ✅ 已实现 |
| D | [D-Etch.md](D-Etch.md) | ✅ 已实现 |
| H | [H-Heartbeat.md](H-Heartbeat.md) | ✅ 已实现 |
| C-Hive | [C-Hive.md](C-Hive.md) | ✅ 已实现 (v1.0 — 公告板/收件箱/影响传播/RFC 流转) |

---

## 实施检查清单

在执行任何 Protocol 之前，确认以下条件：

### 启动 R
- [ ] 议题已明确
- [ ] 深度级别已确定

### 启动 A
- [ ] R 协议已完成且数据充足
- [ ] 议题属于战略级别
- [ ] 有足够时间进行多轮讨论

### 启动 B
- [ ] 议题已明确（可选 R）
- [ ] 议题属于战术级别
- [ ] 需要快速产出 CheckList

### 启动 C
- [ ] 上一个周期已结束
- [ ] 有足够的 Memories/产出可复盘

### 启动 D
- [ ] 有新的非结构化知识
- [ ] 知识尚未存入 Knowledge/

### 启动 H
- [ ] 对话已达 3-5 轮
- [ ] 或议题即将切换

---

*最后更新: 2026-02-12*
*维护者: @Worker-Kiro (Pre-Genesis)*

*索引义务：新增或修改协议文件时必须更新本文件。*
