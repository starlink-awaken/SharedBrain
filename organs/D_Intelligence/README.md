---
Type: Organ Documentation
Status: Active
Version: 1.0.0
Owner: @Prime
Layer: D-Intelligence
Constraint: Must validate perceived facts before reasoning
Summary: '智能域 - 提供意图分类、语义匹配、环境感知与多步推理能力'
Tags:
- intelligence
- intent
- reasoning
Authority: organs/D-Intelligence/AGENTS.md
---

# D-Intelligence - 智能域

**版本**: 1.0.0
**状态**: Active
**作者**: @Copilot
**日期**: 2026-04-20

---

## 概述

D-Intelligence 实现智能助手的核心认知能力。包含命令解析、意图分类、对话上下文管理、主动推荐等功能模块。通过多步推理引擎、假设检验管线、语义匹配器与环境感知管理器，构建从感知到推理到行动的完整认知链路。

所有感知到的事实在进入推理管线前必须经过验证（Perception Validation），确保推理基础的可靠性。Smart Assistant 子系统提供面向终端用户的对话式交互能力，支持治理集成与会话管理。

## 核心组件

| 组件 | 路径 | 说明 |
|------|------|------|
| IntentClassifier | `organs/intent_classifier.py` | 意图分类引擎 |
| PerceptionManager | `organs/perception_manager.py` | 环境感知管理器 |
| SemanticMatcher | `organs/semantic_matcher.py` | 语义相似度匹配 |
| ReasoningEngine | `organs/engine/reasoning_engine.py` | 多步推理引擎 |
| InferenceEngine | `organs/engine/inference_engine.py` | 推理执行器 |
| HypothesisPipeline | `organs/engine/hypothesis_pipeline.py` | 假设检验管线 |
| PerceptionValidation | `organs/engine/perception_validation.py` | 感知事实验证 |
| CommandParser | `organs/smart_assistant/command_parser.py` | 命令解析器 |
| ContextManager | `organs/smart_assistant/context_manager.py` | 对话上下文管理 |
| RecommendationEngine | `organs/smart_assistant/recommendation_engine.py` | 主动推荐引擎 |
| SessionManager | `organs/smart_assistant/session_manager.py` | 会话生命周期管理 |

## BOS-URI 接口

```
bos://intelligence/intent/classify     # 意图分类
bos://intelligence/perception/sense    # 环境感知采集
bos://intelligence/perception/validate # 感知事实验证
bos://intelligence/reasoning/infer     # 执行多步推理
bos://intelligence/hypothesis/test     # 假设检验
bos://intelligence/semantic/match      # 语义匹配查询
bos://intelligence/assistant/ask       # 智能助手对话
bos://intelligence/context/get         # 获取对话上下文
```

## 架构约束

- 感知事实必须经过 `PerceptionValidation` 验证后方可进入推理管线
- 意图分类器输出必须附带置信度分数
- 推理链长度受限于配置的最大步数，防止无限递归
- 语义匹配结果需标注相似度阈值来源
- Smart Assistant 的治理集成调用走 `bos://governance/` 通道

## 依赖关系

- **被依赖**: `D-Logos`（文档智能依赖意图分类）、`D-Voice`（语音意图识别）
- **依赖于**: `Z-Microkernel`（BOS-URI 路由）、`D-Memory`（上下文持久化）、`D-Governance`（治理审批）
