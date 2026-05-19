from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.1.0
Owner: "@Builder"
Layer: L3
Summary: Tutorial step definitions and templates for bos learn command.
Tags:
  - tutorial
  - learning
  - onboarding
Authority: bin/bos_cli/tutorial.py
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================



import subprocess
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

# Dynamically resolve PROJECT_ROOT from file location (cross-platform compatible)
# __file__ is at .../bin/bos_cli/questions/__init__.py
# parents[0] = questions/, parents[1] = bos_cli/, parents[2] = bin/, parents[3] = project root
PROJECT_ROOT = Path(__file__).resolve().parents[3]
_TUTORIAL_STATUS_OPERATIONAL_ERRORS = (
    AttributeError,
    ImportError,
    LookupError,
    OSError,
    RuntimeError,
    TypeError,
    ValueError,
    subprocess.SubprocessError,
)
_TUTORIAL_STATUS_SUPPORTED_ERROR_MODULE_PREFIXES = (
    "bin.bos_cli.status",
    "builtins",
    "subprocess",
)
_TUTORIAL_DOCTOR_OPERATIONAL_ERRORS = (
    AttributeError,
    ImportError,
    LookupError,
    OSError,
    RuntimeError,
    TypeError,
    ValueError,
    subprocess.SubprocessError,
)
_TUTORIAL_DOCTOR_SUPPORTED_ERROR_MODULE_PREFIXES = (
    "bin.bos_cli.doctor",
    "builtins",
    "subprocess",
)


def _is_supported_tutorial_question_error(
    exc: BaseException,
    supported_prefixes: tuple[str, ...],
) -> bool:
    module_name = type(exc).__module__
    return any(
        module_name == prefix or module_name.startswith(f"{prefix}.")
        for prefix in supported_prefixes
    )


@dataclass
class TutorialStep:
    """单个教程步骤的数据结构"""

    id: str  # 步骤ID，用于进度跟踪
    title: str  # 步骤标题
    description: str  # 步骤描述
    action: Callable[[], bool]  # 执行步骤的函数，返回成功/失败
    default_accept: bool = True  # 是否默认接受（Enter键）
    skip_allowed: bool = True  # 是否允许跳过
    success_message: str = "✅ 完成！"  # 成功消息
    skip_message: str = "⏭️ 已跳过"  # 跳过消息


# ============================================================================
# 步骤动作函数（Value-First: 立即获得价值）
# ============================================================================


def _make_print_action(message: str) -> Callable[[], bool]:
    """创建打印教程消息的步骤动作。"""

    def _action() -> bool:
        print(message)
        return True

    return _action


def _step_welcome() -> bool:
    """欢迎与概览"""
    print("""
🎉 欢迎使用 SharedBrain B-OS！

B-OS 是一个分布式 AI 操作系统，通过能量单位(EU)、角色灵魂(Soul)和
器官(Organ)系统实现自主智能体协作。

本教程将带你 5 分钟快速上手核心功能！
""")
    return True


def _step_check_status() -> bool:
    """步骤1：检查系统状态"""
    try:
        from bin.bos_cli.status import _render_status_text, collect_system_status

        data = collect_system_status(verbose=False)
        _render_status_text(data, verbose=False)
        return True
    except _TUTORIAL_STATUS_OPERATIONAL_ERRORS as e:
        if not _is_supported_tutorial_question_error(
            e,
            _TUTORIAL_STATUS_SUPPORTED_ERROR_MODULE_PREFIXES,
        ):
            raise
        result = subprocess.run(
            ["python3", "-m", "bin.bos_cli.main", "status"],
            capture_output=True,
            text=True,
            cwd=PROJECT_ROOT,
        )
        print(result.stdout)
        if result.returncode != 0:
            print(f"Note: Status check had issues: {e}")
        return True


def _step_run_doctor() -> bool:
    """步骤2：运行系统诊断"""
    try:
        import argparse

        from bin.bos_cli.doctor import handle_doctor

        args = argparse.Namespace(json=False, fail_fast=False)
        handle_doctor(args)
        return True
    except _TUTORIAL_DOCTOR_OPERATIONAL_ERRORS as e:
        if not _is_supported_tutorial_question_error(
            e,
            _TUTORIAL_DOCTOR_SUPPORTED_ERROR_MODULE_PREFIXES,
        ):
            raise
        result = subprocess.run(
            ["python3", "-m", "bin.bos_cli.main", "doctor"],
            capture_output=True,
            text=True,
            cwd=PROJECT_ROOT,
        )
        print(result.stdout)
        if result.returncode != 0:
            print(f"Note: Doctor had issues: {e}")
        return True


def _step_explore_commands() -> bool:
    """步骤3：探索可用命令"""
    result = subprocess.run(
        ["python3", "-m", "bin.bos_cli.main", "--help"],
        capture_output=True,
        text=True,
        cwd=PROJECT_ROOT,
    )
    print(result.stdout)
    print("""
💡 常用命令速查：
  bos status          查看系统健康状态
  bos health         检查 CLI 依赖
  bos daemon start   启动守护进程
  bos task submit    提交任务
  bos swarm radar    查看 Worker 状态
  bos memory query   查询记忆图谱
  bos learn          学习教程（就是现在这个！）
""")
    return True


def _step_daemon_intro() -> bool:
    """步骤4：守护进程(daemon)介绍"""
    print("""
🔔 守护进程(daemon)是 B-OS 的核心运行时：

  bos daemon start   启动守护进程
  bos daemon stop    停止守护进程
  bos daemon status  查看守护进程状态
  bos daemon logs    查看守护进程日志

守护进程负责：
  • 任务队列管理
  • Worker 池调度
  • EU 经济系统结算
  • P2P 网络通信

⚠️  重要：大多数 B-OS 命令需要守护进程运行。
     提示: 先启动守护进程再使用其他命令！
""")
    return True


def _step_task_submit() -> bool:
    """步骤5：任务提交入门"""
    print("""
📋 任务(Task)是 B-OS 的工作单元：

  bos task submit --intent "你的任务描述"

示例:
  bos task submit --intent "分析当前目录的代码质量"
  bos task submit --intent "总结 docs/ 下的所有文档"

任务流程:
  1. 提交 → 2. 排队 → 3. Worker 拾取 → 4. 执行 → 5. 结果存储

高级选项:
  --priority      任务优先级 (1-10, 越高越优先)
  --timeout       超时时间（秒）
  --eu-budget     最大能量消耗预算

完成后用 bos results list 查看结果！
""")
    return True


def _step_swarm_intro() -> bool:
    """步骤6：Swarm 分布式 Worker"""
    print("""
🐝 Swarm 是 B-OS 的分布式 Worker 池：

  bos swarm radar    查看本地 Worker 状态
  bos swarm nodes    查看 P2P 网络节点

Swarm 特性：
  • 多 Worker 并行处理
  • 按能力(Capability)智能分发
  • EU 预算自动控制
  • P2P 去中心化网络

Worker 能力标签:
  • code - 代码编写/修改
  • analysis - 数据分析
  • research - 信息检索
  • memory - 知识管理
  • creative - 创意生成
""")
    return True


def _step_memory_intro() -> bool:
    """步骤7：HoloMemory 记忆系统"""
    print("""
🧠 HoloMemory 是 B-OS 的分布式知识图谱：

  bos memory query <实体>    查询实体的关联知识
  bos memory stats           查看记忆统计

核心概念:
  • FactGraph (事实图谱) - 实体-关系-实体三元组
  • HoloStorage (全息存储) - 多视角知识快照
  • SynapseRef (突触索引) - 跨域关联指针

示例:
  bos memory query "B-OS"
  bos memory query "SharedBrain" --depth 2

记忆自动持久化，支持多视角查询和时序追溯。
""")
    return True


def _step_federation_intro() -> bool:
    """步骤8：Federation P2P 网络"""
    print("""
🌐 Federation 是 B-OS 的 P2P 联邦网络：

  bos federation connect <节点地址>  连接其他节点
  bos federation disconnect           断开连接
  bos federation status               查看联邦状态
  bos federation ping                 测试节点连通性

    特性:
      • 去中心化节点发现
      • 跨节点任务协作
      • EU 跨域结算
      • 知识联邦共享
""")
    return True


def _step_economy_intro() -> bool:
    """步骤9：EU 经济系统"""
    print("""
⚡ EU (Energy Unit) 是 B-OS 的能量货币：

  bos economy balance    查看 EU 余额
  bos economy stats      查看经济统计
  bos economy transfer   EU 转账

EU 规则:
  • 每个任务消耗 EU
  • Worker 按能力挣取 EU
  • Tenant 有 EU 配额上限
  • 联邦节点可跨域结算
""")
    return True


def _step_advanced_features() -> bool:
    """步骤10：进阶功能探索"""
    print("""
🚀 进阶功能探索：

  bos genesis          创世系统 - 创建 Agent 原型
  bos committee        委员会治理 - 多人协作决策
  bos conductor        导体系统 - 循环与阶段管理
  bos workflow         工作流管理 - 思考路径编排
  bos dashboard        可视化面板 - 实时监控系统状态
  bos ask "自然语言"   自然语言接口 - NL → BOS-URI 路由

💡 提示：使用 'bos <command> --help' 查看详细帮助
""")
    return True


def _step_first_task_demo() -> bool:
    """步骤11：第一次实战任务（需要守护进程）"""
    print("""
🎯 尝试你的第一个任务！

启动守护进程后，运行：

  1. bos daemon start

  2. bos task submit --intent "列出当前目录下所有 Python 文件"

  3. bos results list

  4. bos swarm radar

这将展示 B-OS 的完整任务执行流程！
""")
    return True


def _step_cleanup() -> bool:
    """步骤12：完成与下一步"""
    print("""
🎉 恭喜完成 B-OS 基础教程！

📚 继续学习：
  bos learn --list                    查看所有教程
  bos learn daemon                    守护进程深度教程
  bos learn swarm                     Swarm 分布式教程
  bos learn memory                    HoloMemory 记忆教程
  bos learn federation                Federation 网络教程

📖 参考文档：
  docs/30-user-guides/                用户指南
  docs/50-reference/                  API 参考
  docs/20-architecture/               架构文档

🔗 社区与支持：
  • 查看 docs/30-user-guides/quick-start.md 快速入门
  • 查看 docs/30-user-guides/35-glossary.md  术语表
""")
    return True


# ============================================================================
# 基础教程（8+ 步骤，覆盖核心功能）
# ============================================================================

BASIC_TUTORIAL_STEPS: list[TutorialStep] = [
    TutorialStep(
        id="welcome",
        title="欢迎与概览",
        description="了解 B-OS 是什么以及本教程的目标",
        action=_step_welcome,
        default_accept=True,
        skip_allowed=False,
        success_message="✅ 欢迎！让我们开始探索 B-OS！",
    ),
    TutorialStep(
        id="status_check",
        title="检查系统状态",
        description="首先查看 B-OS 系统的整体健康状况",
        action=_step_check_status,
        default_accept=True,
        skip_allowed=False,
        success_message="✅ 系统状态检查完成！你已经看到了 B-OS 的整体视图。",
    ),
    TutorialStep(
        id="run_doctor",
        title="运行系统诊断",
        description="运行全面的系统健康检查，验证核心组件",
        action=_step_run_doctor,
        default_accept=True,
        skip_allowed=False,
        success_message="✅ 诊断完成！所有核心组件已验证。",
    ),
    TutorialStep(
        id="explore_commands",
        title="探索可用命令",
        description="查看 B-OS 提供的所有命令和功能",
        action=_step_explore_commands,
        default_accept=True,
        skip_allowed=True,
        success_message="✅ 现在你知道 B-OS 能做什么了！",
    ),
    TutorialStep(
        id="daemon_intro",
        title="守护进程(daemon)介绍",
        description="了解守护进程的角色和启动方法",
        action=_step_daemon_intro,
        default_accept=True,
        skip_allowed=True,
        success_message="✅ 理解守护进程的重要性和使用方式！",
    ),
    TutorialStep(
        id="task_submit",
        title="任务(Task)提交入门",
        description="学习如何在 B-OS 中提交和管理任务",
        action=_step_task_submit,
        default_accept=True,
        skip_allowed=True,
        success_message="✅ 学会提交第一个任务！",
    ),
    TutorialStep(
        id="swarm_intro",
        title="Swarm 分布式 Worker",
        description="了解 Swarm 分布式计算网络和 Worker 池",
        action=_step_swarm_intro,
        default_accept=True,
        skip_allowed=True,
        success_message="✅ 理解 Swarm 分布式架构！",
    ),
    TutorialStep(
        id="memory_intro",
        title="HoloMemory 记忆系统",
        description="学习 FactGraph 事实图谱和知识查询",
        action=_step_memory_intro,
        default_accept=True,
        skip_allowed=True,
        success_message="✅ 学会使用记忆系统查询知识！",
    ),
    TutorialStep(
        id="federation_intro",
        title="Federation P2P 网络",
        description="了解联邦网络和去中心化节点协作",
        action=_step_federation_intro,
        default_accept=True,
        skip_allowed=True,
        success_message="✅ 理解 P2P 联邦网络！",
    ),
    TutorialStep(
        id="economy_intro",
        title="EU 经济系统",
        description="了解能量单位(EU)作为 B-OS 的经济货币",
        action=_step_economy_intro,
        default_accept=True,
        skip_allowed=True,
        success_message="✅ 理解 EU 经济系统！",
    ),
    TutorialStep(
        id="first_task_demo",
        title="第一次实战任务",
        description="尝试提交并执行你的第一个 B-OS 任务",
        action=_step_first_task_demo,
        default_accept=True,
        skip_allowed=True,
        success_message="✅ 完成了第一次实战！",
    ),
    TutorialStep(
        id="cleanup",
        title="完成与下一步",
        description="查看后续学习路径和资源",
        action=_step_cleanup,
        default_accept=True,
        skip_allowed=False,
        success_message="🎉 恭喜！你已完成 B-OS 基础教程！",
    ),
]


# ============================================================================
# Daemon 教程（深度）
# ============================================================================

DAEMON_TUTORIAL_STEPS: list[TutorialStep] = [
    TutorialStep(
        id="daemon_overview",
        title="守护进程概述",
        description="守护进程在 B-OS 架构中的角色",
        action=_make_print_action("""
🔔 守护进程(daemon)是 B-OS 的核心运行时环境：

架构位置:
  CLI (bos 命令) → Daemon (REST API / RPC) → 内部服务

核心职责:
  • 任务队列管理 (TaskStore)
  • Worker 生命周期管理
  • EU 经济结算
  • P2P 网络通信
  • HoloMemory 持久化

启动方式:
  bos daemon start [--host 127.0.0.1] [--port 7420]
  PYTHONPATH="$PWD/nucleus/...:$PWD" uvicorn bos_daemon.api:app

健康检查:
  curl http://127.0.0.1:7420/health
"""),
        default_accept=True,
        skip_allowed=False,
        success_message="✅ 理解守护进程的架构和职责！",
    ),
    TutorialStep(
        id="daemon_start_stop",
        title="启动与停止",
        description="学习守护进程的启动、停止和重启",
        action=_make_print_action("""
🔄 守护进程生命周期管理：

启动:
  bos daemon start

停止:
  bos daemon stop

重启:
  bos daemon restart

查看日志:
  bos daemon logs
  tail -f analysis/analysis/logs/bos.log

查看状态:
  bos daemon status

守护进程默认端口: 7420
可通过 BOS_DAEMON_PORT 环境变量修改。
"""),
        default_accept=True,
        skip_allowed=True,
        success_message="✅ 掌握守护进程的生命周期管理！",
    ),
    TutorialStep(
        id="daemon_troubleshooting",
        title="故障排除",
        description="常见守护进程问题及解决方法",
        action=_make_print_action("""
🔧 常见守护进程问题：

1. 端口被占用:
   Error: [Errno 98] Address already in use
   解决: bos daemon stop 或 killall python3

2. 无法连接:
   Error: Cannot connect to daemon at 127.0.0.1:7420
   解决: bos daemon start

3. 启动失败:
   检查日志: bos daemon logs
   检查依赖: bos health --verbose

4. 性能问题:
   查看任务队列: bos task list
   查看 Worker: bos swarm radar
   系统诊断: bos doctor
"""),
        default_accept=True,
        skip_allowed=True,
        success_message="✅ 学会故障排除！",
    ),
]


# ============================================================================
# Swarm 教程（深度）
# ============================================================================

SWARM_TUTORIAL_STEPS: list[TutorialStep] = [
    TutorialStep(
        id="swarm_overview",
        title="Swarm 概述",
        description="了解 Swarm 分布式 Worker 池架构",
        action=_make_print_action("""
🐝 Swarm 是 B-OS 的分布式计算网络：

核心组件:
  • Worker Pool - Worker 实例池
  • TaskStore  - 任务队列存储
  • EU Ledger  - 能量结算账本
  • Radar      - Worker 状态监控

Worker 生命周期:
  1. 注册到 Pool (声明能力标签)
  2. 拾取任务 (TaskStore)
  3. 执行任务 (沙箱环境)
  4. 提交结果 (ResultBus)
  5. 结算 EU (Economy)

关键命令:
  bos swarm radar   查看 Worker 状态
  bos swarm nodes   查看 P2P 网络节点
  bos task list     查看任务队列
"""),
        default_accept=True,
        skip_allowed=False,
        success_message="✅ 理解 Swarm 架构！",
    ),
    TutorialStep(
        id="swarm_radar",
        title="使用 Radar 监控",
        description="学习使用 radar 命令监控系统",
        action=_make_print_action("""
📡 bos swarm radar 命令详解：

bos swarm radar

显示内容:
  • Worker ID      - Worker 唯一标识
  • State          - 当前状态 (ACTIVE/IDLE/BUSY)
  • EU Budget      - 分配的 EU 预算
  • Consumed       - 已消耗 EU
  • Caps           - 能力标签列表

State 状态说明:
  ACTIVE - 正常运行
  IDLE   - 空闲等待任务
  BUSY   - 执行任务中
  ERROR  - 异常状态

当 EU 消耗 > 80% 时考虑补充预算！
"""),
        default_accept=True,
        skip_allowed=True,
        success_message="✅ 学会使用 Radar 监控！",
    ),
    TutorialStep(
        id="swarm_task_flow",
        title="任务提交流程",
        description="完整掌握任务提交到结果的流程",
        action=_make_print_action("""
📋 完整任务流程：

1. 提交任务:
   bos task submit --intent "分析代码质量"

2. 查看队列:
   bos task list

3. 监控 Worker:
   bos swarm radar

4. 获取结果:
   bos results list
   bos results show <task-id>

5. 质量评估:
   查看 quality_score (0-1.0)

高级任务选项:
   --priority    优先级 1-10 (默认 5)
   --timeout     超时秒数 (默认 300)
   --eu-budget   最大 EU 消耗 (默认 100)
   --capability  指定 Worker 能力要求
"""),
        default_accept=True,
        skip_allowed=True,
        success_message="✅ 掌握完整任务流程！",
    ),
]


# ============================================================================
# Memory 教程（深度）
# ============================================================================

MEMORY_TUTORIAL_STEPS: list[TutorialStep] = [
    TutorialStep(
        id="memory_overview",
        title="HoloMemory 概述",
        description="了解三层记忆架构",
        action=_make_print_action("""
🧠 HoloMemory 三层记忆架构：

Layer 1: FactGraph (事实图谱)
  实体-关系-实体 三元组
  支持多跳推理查询
  自动关系发现

Layer 2: HoloStorage (全息存储)
  多视角知识快照
  时序变化追踪
  版本历史

Layer 3: SynapseRef (突触索引)
  跨域关联指针
  快速联想检索
  分布式引用

命令速查:
  bos memory query <实体>     FactGraph 查询
  bos memory stats            记忆统计
  bos memory backup           备份记忆
"""),
        default_accept=True,
        skip_allowed=False,
        success_message="✅ 理解三层记忆架构！",
    ),
    TutorialStep(
        id="memory_query",
        title="FactGraph 查询",
        description="学习如何查询知识图谱",
        action=_make_print_action("""
🔍 FactGraph 查询示例：

基础查询:
  bos memory query "SharedBrain"

深度查询 (多跳):
  bos memory query "SharedBrain" --depth 2

查询结果解读:
  • Entity     - 实体节点
  • Relations  - 关联关系类型
  • Edges     - 关系边

FactGraph API:
  POST bos://memory/fact_graph/query
  {
    "entity": "实体名",
    "depth": 跳数,
    "relation_filter": ["关系类型"]
  }

典型关系类型:
  knows, works_at, part_of, uses, depends_on
"""),
        default_accept=True,
        skip_allowed=True,
        success_message="✅ 学会 FactGraph 查询！",
    ),
]


# ============================================================================
# Federation 教程（深度）
# ============================================================================

FEDERATION_TUTORIAL_STEPS: list[TutorialStep] = [
    TutorialStep(
        id="federation_overview",
        title="Federation 概述",
        description="了解 P2P 联邦网络架构",
        action=_make_print_action("""
🌐 Federation P2P 联邦网络：

去中心化特性:
  • 无单点故障
  • 节点自主发现
  • 跨域任务协作
  • EU 联邦结算

节点类型:
  • Bootstrap Node  - 引导节点
  • Peer Node       - 普通节点
  • Gateway Node    - 网关节点

关键命令:
  bos federation connect <addr>    连接节点
  bos federation disconnect         断开
  bos federation status            联邦状态
  bos federation ping              连通性测试

安全机制:
  • Soul 签名验证
  • EU 配额控制
  • 双向 TLS
"""),
        default_accept=True,
        skip_allowed=False,
        success_message="✅ 理解 Federation 架构！",
    ),
    TutorialStep(
        id="federation_connect",
        title="节点连接与管理",
        description="学习如何连接和管理联邦节点",
        action=_make_print_action("""
🔗 连接联邦节点：

连接命令:
  bos federation connect node1.example.com:7420
  bos federation connect 192.168.1.100:7420

查看已连接节点:
  bos federation status

测试连通性:
  bos federation ping node1.example.com

断开连接:
  bos federation disconnect node1.example.com

引导节点:
  首次启动可用 --bootstrap 参数:
  bos init --bootstrap node1.example.com:7420
"""),
        default_accept=True,
        skip_allowed=True,
        success_message="✅ 掌握节点连接！",
    ),
]


# ============================================================================
# 基础概念教程（12域器官、URI路由）
# ============================================================================

CONCEPTS_TUTORIAL_STEPS: list[TutorialStep] = [
    TutorialStep(
        id="domains_overview",
        title="B-OS 12域器官概述",
        description="了解B-OS的12个域器官及其职责分工",
        action=_make_print_action("""
🧬 B-OS 12域器官架构：

域器官是B-OS的核心组织单元，每个器官负责特定能力域：

核心域（D-Core）：
  D-Genome   - 基因组与原型管理
  D-Microkernel - 微内核与执行引擎
  D-Logos    - 文档与知识管理

执行域（D-Execution）：
  D-Execution - 任务执行引擎
  D-Gateway  - 网关与P2P通信
  D-Swarm    - 分布式Worker池

认知域（D-Cognition）：
  D-Logos    - 逻辑推理与规划
  D-Memory   - 记忆与知识图谱
  D-Genesis  - 创世系统与Agent生成

管理域（D-Management）：
  D-Economy  - EU经济系统
  D-Governance - 治理与委员会
  D-Monitoring - 监控与指标

高级域（D-Advanced）：
  D-Immunity - 免疫与安全
  D-Federation - 联邦与去中心化

域器官间通过BOS-URI进行通信。
"""),
        default_accept=True,
        skip_allowed=False,
        success_message="✅ 理解12域器官架构！",
    ),
    TutorialStep(
        id="uri_routing",
        title="BOS-URI路由系统",
        description="学习BOS-URI格式和路由机制",
        action=_make_print_action("""
🔗 BOS-URI路由系统：

BOS-URI是B-OS的统一资源标识符，用于域间通信：

格式：bos://<域>/<资源>[/<参数>]

示例：
  bos://execution/task/list       - 列出任务
  bos://memory/fact_graph/query   - 查询知识图谱
  bos://economy/ledger/balance    - 查询EU余额
  bos://gateway/federation/ping   - P2P网络测试

路由流程：
  1. CLI解析URI
  2. Gateway路由到目标域
  3. 域执行请求并返回结果
  4. 结果通过ResultBus传递

特殊协议：
  bos:// - 内部域通信
  http:// - 外部API（联邦节点）
  file:// - 本地文件访问

使用 'bos call <uri>' 可以直接调用BOS-URI！
"""),
        default_accept=True,
        skip_allowed=False,
        success_message="✅ 掌握BOS-URI路由系统！",
    ),
    TutorialStep(
        id="domain_interaction",
        title="域间交互示例",
        description="通过实例学习域器官如何协作",
        action=_make_print_action("""
🔄 域间交互实战示例：

场景：用户提交任务

1. 用户输入：bos task submit --intent "分析代码"

2. 路由路径：
   CLI → bos://execution/task/submit
        ↓
   D-Gateway（验证权限）
        ↓
   D-Execution（创建任务）
        ↓
   D-Economy（扣除EU预算）
        ↓
   D-Swarm（分配Worker）
        ↓
   D-Memory（记录任务元数据）
        ↓
   Worker执行并返回结果
        ↓
   D-Memory（存储结果）
        ↓
   用户查看：bos results list

3. 跨域协作：
   多个域器官协同工作，通过BOS-URI传递消息。

💡 提示：每个命令背后都有多个域器官在协作！
"""),
        default_accept=True,
        skip_allowed=True,
        success_message="✅ 理解域间交互机制！",
    ),
]


# ============================================================================
# 教程注册表
# ============================================================================

TUTORIAL_REGISTRY: dict[str, dict[str, Any]] = {
    "basic": {
        "id": "basic",
        "name": "基础教程",
        "description": "5分钟快速了解 B-OS 核心功能（推荐新手）",
        "steps": BASIC_TUTORIAL_STEPS,
        "estimated_time": "5-8分钟",
    },
    "daemon": {
        "id": "daemon",
        "name": "守护进程教程",
        "description": "深入学习守护进程的生命周期、配置和故障排除",
        "steps": DAEMON_TUTORIAL_STEPS,
        "estimated_time": "5分钟",
    },
    "swarm": {
        "id": "swarm",
        "name": "Swarm 分布式教程",
        "description": "学习 Swarm 分布式 Worker 池和任务管理",
        "steps": SWARM_TUTORIAL_STEPS,
        "estimated_time": "5分钟",
    },
    "memory": {
        "id": "memory",
        "name": "HoloMemory 记忆教程",
        "description": "掌握 FactGraph 事实图谱和知识查询",
        "steps": MEMORY_TUTORIAL_STEPS,
        "estimated_time": "4分钟",
    },
    "federation": {
        "id": "federation",
        "name": "Federation 网络教程",
        "description": "学习 P2P 联邦网络和节点协作",
        "steps": FEDERATION_TUTORIAL_STEPS,
        "estimated_time": "4分钟",
    },
    "concepts": {
        "id": "concepts",
        "name": "基础概念教程",
        "description": "学习12域器官架构和BOS-URI路由系统（核心概念）",
        "steps": CONCEPTS_TUTORIAL_STEPS,
        "estimated_time": "4分钟",
    },
}


def get_tutorial(tutorial_id: str) -> dict[str, Any] | None:
    """获取指定教程"""
    return TUTORIAL_REGISTRY.get(tutorial_id)


def list_tutorials() -> list[dict[str, Any]]:
    """列出所有可用教程"""
    return [
        {
            "id": t["id"],
            "name": t["name"],
            "description": t["description"],
            "estimated_time": t["estimated_time"],
        }
        for t in TUTORIAL_REGISTRY.values()
    ]
