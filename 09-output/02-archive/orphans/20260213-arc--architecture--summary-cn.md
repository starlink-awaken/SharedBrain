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



# SharedBrain 架构拆分报告中文摘要


---



> **原文档**: `20260213_Architecture_Decomposition_SharedBrain_Nervous_System.md`
> **摘要者**: @Worker-TraeCN
> **日期**: 2026-02-13
> **任务**: INB-TraeCN-002 / TC-1
> **最后优化**: 2026-02-14 (TC-4)

---

## §2 分层架构视角

### 5+1 分层模型

架构采用**分层 + 交叉关注点**的混合模式，共 6 层：

| 层级 | 名称 | 核心组件 | 职责 |
|:---|:---|:---|:---|
| **L5** | 界面层 | Chat Frontend, Dashboard | 用户交互入口 |
| **L4** | 智能层 | 混合检索, 置信度路由, 进化引擎 | 智能决策与优化 |
| **L3** | 自治层 | 5 个 Agent (Curator/Monitor/Checker/Analyst/Sync) | 后台自治运维 |
| **L2** | 核心服务层 | 推理引擎, 记忆系统, 状态存储, API 网关 | 核心业务能力 |
| **L1** | 基础设施层 | 模型运行时, 向量库, 调度器, 文件系统 | 底层支撑 |
| **L0** | 交叉关注层 | 安全织网, 可观测性, 治理桥接, 成本账本 | 横向渗透所有层 |

**关键设计**: L0 不是最底层，而是**横向渗透层**——所有其他层都依赖它提供的安全、可观测性和治理能力。

---

## §3 功能模块拆分

### 10 个功能模块

| 模块 | 名称 | 类型 | 核心技术 | Week 1 优先级 |
|:---|:---|:---|:---|:---|
| **M1** | 推理引擎 | 核心服务 | Ollama + Qwen2.5-3B + 置信度路由 | P1 |
| **M2** | 记忆系统 | 核心服务 | Qdrant + 三层缓存 + 增量索引 | P1 |
| **M3** | 混合检索 | 核心服务 | BM25 + 向量 + KG + RRF 融合 | P1 |
| **M4** | Agent 编排 | 核心服务 | 5 个自治 Agent + launchd 调度 | P1 |
| **M5** | 安全织网 | 交叉关注 | Keychain + SQLCipher + Macaroons | **P0** |
| **M6** | 可观测性 | 交叉关注 | OTel + Prometheus + Streamlit | **P0** |
| **M7** | 治理桥接 | 交叉关注 | OPA/Rego + RACI + 事件溯源 | **P0** |
| **M8** | 成本账本 | 交叉关注 | Token 计量 + Beancount 模式 | P1 |
| **M9** | 统一前端 | 界面 | Electron/Tauri + React | P2 |
| **M10** | 进化引擎 | 进化 | 反馈收集 + LightGBM 重排序 | P2 |

### Week 1 聚焦: M5/M6/M7

这三个模块是整个系统的**地基**，必须在核心服务之前完成：

- **M5 Security**: 认证、授权、加密、审计
- **M6 Observability**: 遥测、指标、追踪、告警
- **M7 Governance**: 策略引擎、RACI 执行、RFC 自动化

---

## §7 实施路径与优先级

### 三阶段路线图

| 阶段 | 时间 | 目标 | 工作量 |
|:---|:---|:---|:---|
| **Phase 0** | 1-2 天 | 技术验证 | ✅ 已完成 |
| **Phase 1** | 4-6 周 | 核心能力 + P0 交叉关注点 | 18-24 天 |
| **Phase 2** | 4-6 周 | 生产级质量 + 完整功能 | 27-42 天 |
| **Phase 3** | 持续 | 优化迭代 + 多设备支持 | 12-20 天 |

### Phase 1 Week 1 任务分配

| Track | 模块 | 执行者 | 工时 | 验收标准 |
|:---|:---|:---|:---|:---|
| Track 1 | M5 Security | @Worker-Claude | ~16h | Keychain + 加密 + 认证 + 审计 |
| Track 2 | M6 Observability | @Worker-Trae | ~17h | OTel + Prometheus + 埋点 + 仪表盘 |
| Track 3 | M7 Governance | @Worker-OpenCode | ~18h | RACI + OPA + 一致性映射 |

### 关键里程碑

| 里程碑 | 时间点 | 验收标准 |
|:---|:---|:---|
| M1: 安全基线就绪 | Week 1 | 加密 + 审计 + 认证可用 |
| M2: 核心服务上线 | Week 4 | M1+M2+M3 可用，延迟 <200ms |
| M3: Agent 自治运行 | Week 6 | M4 后台稳定，错误率 <10% |
| M4: Phase 1 验收 | Week 6 | 所有 P0+P1 任务完成 |

---

## 与现有体系融合

### 三界映射

| 三界 | 对应模块 |
|:---|:---|
| Divine (天界) | Blueprint + Cosmology + M7 Governance |
| World (地界) | M1-M4 核心服务 + M5-M8 交叉关注点 |
| Mortal (凡界) | M9 Chat Frontend |

### 六大功能系统融合

| 功能系统 | 生物隐喻 | 对应模块 |
|:---|:---|:---|
| Gateway | 感官系统 | M9 + M1 MCP API |
| Nexus | 神经系统 | M1 Confidence Router |
| Archive | 记忆/DNA | M2 Memory System |
| Crucible | 免疫系统 | M4 Consistency Checker |
| Genesis | 进化系统 | M10 Evolution Engine |

---

---

*摘要完成于 2026-02-13*
*格式优化于 2026-02-14*
