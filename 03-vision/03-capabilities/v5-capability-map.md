---
Type: Capability
Status: ACTIVE
Version: 5.0
Owner: '@Prime'
Created: 2026-02-15
Layer: L1
---

# SharedBrain V5.0 能力地图与功能清单 (Capability Map & Feature List)

## 1. 核心基础设施 (Infrastructure)
- **TraceID 蜂巢事件总线 (Hive Event Bus)**: 支持跨界通信的发布/订阅机制，实现“通信即审计”。(RFC-001)
- **Sovereign Bridge**: 系统的唯一物理入口，支持基于 ZK-PoA 的握手协议。(RFC-003)
- **L0 独立审计回路 (L0 Audit Circuit)**: 脱离主执行线程的独立审计进程，监听 EventBus 上的所有操作，支持认知回滚。(RFC-009)

## 2. 动力与经济引擎 (Dynamics & Economy)
- **EU 质押与没收经济模型 (EU Staking & Slashing)**: 引入执行高风险任务前的 EU 质押机制，支持低保 (Welfare Baseline) 和动态通胀控制。(RFC-004)
- **共振预算 (Resonance Budget)**: 基于 Token Bucket 算法控制 Agent 的主动发声频率，平衡主动性与打扰率。(RFC-005)
- **对数声誉系统 (Logarithmic Reputation)**: 采用对数增长公式和基于时间的衰减机制，防止女巫攻击和马太效应。(RFC-006)

## 3. 认知与灵魂觉醒 (Cognition & Soul)
- **70/30 混合孵化 (Hybrid Incubation)**: 基于稳定熵种子生成混合 Prompt，结合硬逻辑与软特质，防止极端人格化。(RFC-002)
- **情感残差提取 (Emotional Residuals)**: 在 Agent 销毁时提取行为特质，注入下一代 Agent，实现情感连续性。(RFC-007)
- **引力场视觉隐喻 (Visual Metaphors)**: 提供系统相干图的 API，用物理隐喻（质量、引力、红移）直观展示系统状态。(RFC-008)
