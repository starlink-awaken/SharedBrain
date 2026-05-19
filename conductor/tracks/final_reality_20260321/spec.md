---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Track: Final Reality Singularity (TRK-031-FINAL)

## Overview
本 Track 是 SharedBrain B-OS 演化序列的“最后一公里”。我们将通过物理实装声誉反馈持久化、Cgroups 内存硬限制以及认知重排逻辑增强，彻底销项代码库中残余的所有 `TODO` 和逻辑占位符，达成 100% 的物理闭环。

## Functional Requirements
### 1. 反馈物理闭环 (Feedback Persistence)
- **Feedback Storage**: 修改 `D_Memory`，增加 `feedback_log` 表或通过 `FactGraph` 记录用户的点赞/踩。
- **Reputation Evolve**: 实装动态声誉演化公式，用户的反馈将直接影响相关 Agent 在联邦中的任务获取权重。

### 2. 物理防御硬化 (Hardened Shielding)
- **Cgroups v2 Implementation**: 实装基于 Linux Cgroups 的进程隔离逻辑，确保 `MetabolicMonitor` 能真正限制 Worker 的内存 RSS。
- **Permission Fallback**: 如果缺乏 Root 权限，系统应优雅地降级到 `nice` + `ionice` 逻辑。

### 3. 认知增强 (Rerank Enhancement)
- **Local Cross-Scoring**: 增强 `SemanticReranker` 的本地模式，利用关键词重叠度与重要性的加权算法提升排序精度。

## Acceptance Criteria
- [ ] `grep -r "TODO" .` 在核心器官目录下无返回（非文档/注释除外）。
- [ ] 用户执行 `bos association feedback -p` 后，相关 Agent 的声誉分在数据库中发生真实变化。
- [ ] 在具备权限的 Linux 环境下，Worker 的内存占用被硬限制在设定值以下。

## Out of Scope
- 本 Track 不涉及 UI 的交互逻辑修改。
- 本 Track 不涉及对 P2P 网络底层库的更换。
