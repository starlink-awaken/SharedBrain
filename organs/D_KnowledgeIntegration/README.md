---
Type: Document
Status: ACTIVE
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
# D_KnowledgeIntegration

知识架构集成模块 - 将D_Harvest收割的外部知识集成到SharedBrain系统中。

## 目录结构

```
D_KnowledgeIntegration/
├── __init__.py              # 模块入口
├── core/                    # 核心数据模型和接口
├── services/                # 知识查询、时效性管理等服务
├── api/                     # RESTful API端点
├── tests/                   # 测试套件
│   ├── conftest.py          # pytest配置和fixtures
│   └── test_example.py      # 示例测试
└── README.md                # 本文件
```

## 测试

运行测试：
```bash
pytest organs/D_KnowledgeIntegration/tests/ -v
```

运行带覆盖率的测试：
```bash
pytest organs/D_KnowledgeIntegration/tests/ --cov=organs/D_KnowledgeIntegration --cov-report=html
```

## 开发状态

| 组件 | 状态 | 优先级 | 路径 |
|------|------|--------|------|
| 项目结构 | ✅ 完成 | - | - |
| 测试框架 | ✅ 完成 | - | - |
| KnowledgeQueryService | ✅ 完成 | P0 | services/knowledge_query_service.py |
| FreshnessManager | ✅ 完成 | P0 | services/freshness/freshness_manager.py |
| ContextInjector | ✅ 已有 | P0 | D-Execution/organs/engine/context_injector.py |
| PatternExtractor | ✅ 完成 | P1 | services/pattern/pattern_extractor.py |
| BehaviorOptimizer | ✅ 完成 | P1 | services/optimize/behavior_optimizer.py |
| FeedbackRecorder | ✅ 完成 | P2 | services/feedback/feedback_recorder.py |
| EvolutionLoopIntegrator | ✅ 完成 | P2 | services/integration/evolution_loop_integrator.py |

## 知识收割闭环

```
D-Harvest → KnowledgeStore → FactGraph
    ↓                          ↓
KnowledgeQueryService ←———————┤
    ↓                          ↓
FreshnessManager         ContextInjector
    ↓                          ↓
PatternExtractor ←———————┤
    ↓                          ↓
BehaviorOptimizer ←————————┘
    ↓
EvolutionLoop (D-Genesis)
    ↓
FeedbackRecorder → FactGraph (反馈循环)
    ↑
    └─ EvolutionLoopIntegrator (集成适配器)
```

## 快速开始

```python
from organs.D_KnowledgeIntegration.core.interfaces import (
    get_knowledge_query_service,
    get_freshness_manager,
    get_pattern_extractor,
    get_behavior_optimizer
)
from organs.D_Memory.organs.fact_graph import FactGraph

# 初始化
fg = FactGraph()
kqs = get_knowledge_query_service(fg)
fm = get_freshness_manager(fg)
pe = get_pattern_extractor(fg)
bo = get_behavior_optimizer(fg)
```
