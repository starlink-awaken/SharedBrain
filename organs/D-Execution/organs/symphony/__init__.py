"""
Symphony Protocol - 多 Agent 协同状态机

本模块实现了完整的 Symphony Protocol 四阶段状态机：
- ANCHORING: 上下文强制注入，基准真理锁定
- SCAFFOLDING: 架构边界推导，接口契约生成
- IMPLEMENTATION: Agent 并行注入，冲突检测
- POLISHING: 自博弈审查，测试验证
- COMPLETE: 完成

核心组件:
- SymphonyStateMachine: 形式化状态机
- StageManager: 阶段状态管理器
- TriggerEngine: 自动触发器引擎
- AgentMatcher: Agent 能力匹配算法

使用示例:
    ```python
    from organs.D_Execution.organs.symphony import (
        StageManager,
        SymphonyStage,
        TriggerEngine,
        AgentMatcher,
        setup_trigger_engine
    )

    # 创建阶段管理器
    stage_manager = StageManager(initial_context={'task': my_task})

    # 启动 Symphony Protocol
    stage_manager.start(task=my_task)

    # 设置触发器引擎
    trigger_engine = setup_trigger_engine(stage_manager)

    # 在各阶段更新上下文
    stage_manager.update_context({'context_completeness': 0.96})

    # 触发器会自动评估并执行阶段转换
    trigger_engine.evaluate_and_trigger()
    ```
"""

from .models import (
    SymphonyStage,
    StageTransition,
    TransitionCondition,
    StageInvariant,
    TransitionResult,
    StageOutput,
    StageHistoryEntry,
    AgentCapability,
    AgentProfile,
    TaskRequirement,
    TriggerType,
    Trigger,
    TriggerResult,
    MatchResult,
)

from .state_machine import SymphonyStateMachine

from .stage_manager import (
    StageManager,
    AnchoringStageHelper,
    ScaffoldingStageHelper,
    ImplementationStageHelper,
    PolishingStageHelper,
)

from .trigger_engine import (
    TriggerEngine,
    create_default_triggers,
    setup_trigger_engine,
)

from .agent_matcher import (
    AgentMatcher,
    create_agent_profile,
    create_task_requirement,
)

__all__ = [
    # Enums
    'SymphonyStage',
    'StageTransition',
    'AgentCapability',
    'TriggerType',
    # Data Classes
    'TransitionCondition',
    'StageInvariant',
    'TransitionResult',
    'StageOutput',
    'StageHistoryEntry',
    'AgentProfile',
    'TaskRequirement',
    'Trigger',
    'TriggerResult',
    'MatchResult',
    # Core Classes
    'SymphonyStateMachine',
    'StageManager',
    'TriggerEngine',
    'AgentMatcher',
    # Stage Helpers
    'AnchoringStageHelper',
    'ScaffoldingStageHelper',
    'ImplementationStageHelper',
    'PolishingStageHelper',
    # Factory Functions
    'create_default_triggers',
    'setup_trigger_engine',
    'create_agent_profile',
    'create_task_requirement',
]

__version__ = '1.0.0'
__author__ = 'SharedBrain Team'
