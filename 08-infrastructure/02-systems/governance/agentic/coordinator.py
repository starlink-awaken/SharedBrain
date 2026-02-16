"""
Agent Coordinator - 多智能体协作调度器
基于 RFC-20260216-AGENTIC-WORKFLOW 实现的多智能体协作系统

功能:
- 6 种协作模式 (顺序/并行/层级/辩论/专家/审查)
- 任务调度和分发
- 结果聚合和评估
"""

import asyncio
import json
import uuid
from typing import Any, Callable, Dict, List, Optional, Union
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime
from collections import Counter


class CollaborationMode(str, Enum):
    """协作模式"""
    SEQUENTIAL = "sequential"      # 顺序交接
    PARALLEL = "parallel"        # 并行处理
    HIERARCHICAL = "hierarchical" # 层级管理
    DEBATE = "debate"            # 辩论共识
    EXPERT_TEAM = "expert_team"  # 专家团队
    REVIEW = "review"            # 批评审查


class AgentStatus(str, Enum):
    """Agent 状态"""
    IDLE = "idle"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    WAITING = "waiting"


@dataclass
class Agent:
    """Agent 定义"""
    id: str
    name: str
    role: str = "worker"
    capabilities: List[str] = field(default_factory=list)
    domains: List[str] = field(default_factory=list)  # 领域专长
    handler: Optional[Callable] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Task:
    """任务定义"""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    description: str = ""
    input_data: Any = None
    priority: int = 0
    timeout: float = 60.0
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class TaskResult:
    """任务结果"""
    task_id: str
    agent_id: str
    status: AgentStatus
    output: Any = None
    error: Optional[str] = None
    duration_ms: float = 0.0
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class CollaborationResult:
    """协作结果"""
    mode: CollaborationMode
    task_id: str
    status: str
    results: List[TaskResult] = field(default_factory=list)
    final_output: Any = None
    duration_ms: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)


class AgentCoordinator:
    """
    多智能体协作调度器

    支持 6 种协作模式:
    - SEQUENTIAL: 顺序交接 (Agent1 → Agent2 → ... → AgentN)
    - PARALLEL: 并行处理 (所有 Agent 同时执行)
    - HIERARCHICAL: 层级管理 (Manager 分配任务给 Workers)
    - DEBATE: 辩论共识 (多轮讨论达成共识)
    - EXPERT_TEAM: 专家团队 (不同领域专家协作)
    - REVIEW: 批评审查 (生成 → 审查 → 修订)
    """

    def __init__(self, timeout: float = 60.0):
        """
        初始化协作调度器

        Args:
            timeout: 默认超时时间（秒）
        """
        self.timeout = timeout
        self.agents: Dict[str, Agent] = {}
        self.task_queue: asyncio.Queue = asyncio.Queue()
        self.execution_history: List[CollaborationResult] = []

    def register_agent(self, agent: Union[Agent, Dict]) -> bool:
        """
        注册 Agent

        Args:
            agent: Agent 对象或字典

        Returns:
            是否成功
        """
        try:
            if isinstance(agent, dict):
                agent = Agent(**agent)

            self.agents[agent.id] = agent
            return True

        except Exception as e:
            print(f"Error registering agent: {e}")
            return False

    def unregister_agent(self, agent_id: str) -> bool:
        """
        注销 Agent

        Args:
            agent_id: Agent ID

        Returns:
            是否成功
        """
        if agent_id in self.agents:
            del self.agents[agent_id]
            return True
        return False

    def get_agent(self, agent_id: str) -> Optional[Agent]:
        """获取 Agent"""
        return self.agents.get(agent_id)

    def list_agents(self, role: Optional[str] = None) -> List[Agent]:
        """
        列出 Agent

        Args:
            role: 角色过滤

        Returns:
            Agent 列表
        """
        agents = list(self.agents.values())

        if role:
            agents = [a for a in agents if a.role == role]

        return agents

    async def execute(
        self,
        mode: CollaborationMode,
        agents: List[Union[str, Agent, Dict]],
        task: Union[Task, Dict],
        **kwargs
    ) -> CollaborationResult:
        """
        根据指定模式执行协作

        Args:
            mode: 协作模式
            agents: Agent 列表 (可以是 ID、对象或字典)
            task: 任务
            **kwargs: 额外参数

        Returns:
            协作结果
        """
        import time
        start_time = time.time()

        # 解析 agents
        resolved_agents = []
        for a in agents:
            if isinstance(a, str):
                agent = self.agents.get(a)
                if agent:
                    resolved_agents.append(agent)
            elif isinstance(a, Agent):
                resolved_agents.append(a)
            elif isinstance(a, dict):
                resolved_agents.append(Agent(**a))

        if not resolved_agents:
            return CollaborationResult(
                mode=mode,
                task_id=task.get("id", ""),
                status="error",
                metadata={"error": "No valid agents"}
            )

        # 解析 task
        if isinstance(task, dict):
            task = Task(**task)

        # 执行对应模式
        if mode == CollaborationMode.SEQUENTIAL:
            result = await self._sequential_execute(resolved_agents, task, **kwargs)
        elif mode == CollaborationMode.PARALLEL:
            result = await self._parallel_execute(resolved_agents, task, **kwargs)
        elif mode == CollaborationMode.HIERARCHICAL:
            result = await self._hierarchical_execute(resolved_agents, task, **kwargs)
        elif mode == CollaborationMode.DEBATE:
            result = await self._debate_execute(resolved_agents, task, **kwargs)
        elif mode == CollaborationMode.EXPERT_TEAM:
            result = await self._expert_team_execute(resolved_agents, task, **kwargs)
        elif mode == CollaborationMode.REVIEW:
            result = await self._review_execute(resolved_agents, task, **kwargs)
        else:
            result = CollaborationResult(
                mode=mode,
                task_id=task.id,
                status="error",
                metadata={"error": f"Unknown mode: {mode}"}
            )

        result.duration_ms = (time.time() - start_time) * 1000
        self.execution_history.append(result)

        return result

    # ===== 协作模式实现 =====

    async def _sequential_execute(
        self,
        agents: List[Agent],
        task: Task,
        **kwargs
    ) -> CollaborationResult:
        """顺序交接: Agent1 → Agent2 → ... → AgentN"""
        results = []
        current_output = task.input_data

        for agent in agents:
            result = await self._execute_agent(agent, current_output, task.timeout)
            results.append(result)

            if not result.status == AgentStatus.COMPLETED:
                break

            current_output = result.output

        return CollaborationResult(
            mode=CollaborationMode.SEQUENTIAL,
            task_id=task.id,
            status="completed" if results[-1].status == AgentStatus.COMPLETED else "partial",
            results=results,
            final_output=current_output
        )

    async def _parallel_execute(
        self,
        agents: List[Agent],
        task: Task,
        **kwargs
    ) -> CollaborationResult:
        """并行处理: 所有 Agent 同时执行"""
        tasks = [
            self._execute_agent(agent, task.input_data, task.timeout)
            for agent in agents
        ]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        # 处理异常
        processed_results = []
        for i, r in enumerate(results):
            if isinstance(r, Exception):
                processed_results.append(TaskResult(
                    task_id=task.id,
                    agent_id=agents[i].id,
                    status=AgentStatus.FAILED,
                    error=str(r)
                ))
            else:
                processed_results.append(r)

        # 合并结果
        merged = self._merge_outputs([r.output for r in processed_results])

        return CollaborationResult(
            mode=CollaborationMode.PARALLEL,
            task_id=task.id,
            status="completed",
            results=processed_results,
            final_output=merged
        )

    async def _hierarchical_execute(
        self,
        agents: List[Agent],
        task: Task,
        **kwargs
    ) -> CollaborationResult:
        """层级管理: Manager 分配任务给 Workers"""
        if len(agents) < 2:
            return await self._sequential_execute(agents, task)

        manager = agents[0]
        workers = agents[1:]

        # Manager 分析任务并分配
        manager_result = await self._execute_agent(
            manager,
            {"task": task.description, "input": task.input_data, "worker_count": len(workers)},
            task.timeout
        )

        if manager_result.status != AgentStatus.COMPLETED:
            return CollaborationResult(
                mode=CollaborationMode.HIERARCHICAL,
                task_id=task.id,
                status="failed",
                results=[manager_result]
            )

        # 解析分配计划
        sub_tasks = manager_result.output.get("sub_tasks", [])
        if not sub_tasks:
            # 没有子任务，回退到顺序执行
            return await self._sequential_execute(workers, task)

        # 并行执行子任务
        worker_tasks = []
        for i, sub_task in enumerate(sub_tasks):
            worker = workers[i % len(workers)]
            worker_tasks.append(
                self._execute_agent(worker, sub_task, task.timeout)
            )

        sub_results = await asyncio.gather(*worker_tasks)

        # Manager 汇总结果
        final_result = await self._execute_agent(
            manager,
            {"task": "aggregate", "sub_results": [r.output for r in sub_results]},
            task.timeout
        )

        return CollaborationResult(
            mode=CollaborationMode.HIERARCHICAL,
            task_id=task.id,
            status="completed",
            results=[manager_result] + list(sub_results),
            final_output=final_result.output,
            metadata={"manager": manager.id, "worker_count": len(workers)}
        )

    async def _debate_execute(
        self,
        agents: List[Agent],
        task: Task,
        max_rounds: int = 3,
        consensus_threshold: float = 0.7
    ) -> CollaborationResult:
        """辩论共识: 多轮讨论达成共识"""
        current_context = {
            "description": task.description,
            "input": task.input_data
        }
        all_results = []

        for round_idx in range(max_rounds):
            # 所有 Agent 同时给出观点
            tasks = [
                self._execute_agent(agent, current_context, task.timeout)
                for agent in agents
            ]
            round_results = await asyncio.gather(*tasks)
            all_results.extend(round_results)

            # 汇总观点
            perspectives = [r.output for r in round_results if r.status == AgentStatus.COMPLETED]
            summary = self._summarize_perspectives(perspectives)

            # 检查是否达成共识
            consensus = self._check_consensus(perspectives, consensus_threshold)
            if consensus:
                return CollaborationResult(
                    mode=CollaborationMode.DEBATE,
                    task_id=task.id,
                    status="consensus",
                    results=all_results,
                    final_output=summary,
                    metadata={"rounds": round_idx + 1, "consensus": True}
                )

            # 未达成共识，继续下一轮
            current_context = {
                "description": task.description,
                "input": task.input_data,
                "previous_perspectives": perspectives,
                "summary": summary
            }

        # 最后一轮，取多数意见
        final = self._majority_vote(perspectives)
        return CollaborationResult(
            mode=CollaborationMode.DEBATE,
            task_id=task.id,
            status="completed",
            results=all_results,
            final_output=final,
            metadata={"rounds": max_rounds, "consensus": False}
        )

    async def _expert_team_execute(
        self,
        agents: List[Agent],
        task: Task,
        **kwargs
    ) -> CollaborationResult:
        """专家团队: 不同领域专家协作"""
        # 识别任务领域
        domains = self._identify_domains(task.description)

        # 选择相关领域的专家
        selected_agents = []
        for domain in domains:
            expert = self._select_expert(agents, domain)
            if expert and expert not in selected_agents:
                selected_agents.append(expert)

        if not selected_agents:
            # 没有匹配专家，使用所有 Agent
            selected_agents = agents

        # 并行获取专家意见
        tasks = [
            self._execute_agent(agent, task.input_data, task.timeout)
            for agent in selected_agents
        ]
        expert_results = await asyncio.gather(*tasks)

        # 综合专家意见
        opinions = [r.output for r in expert_results if r.status == AgentStatus.COMPLETED]
        synthesis = await self._synthesize_opinions(opinions, domains)

        return CollaborationResult(
            mode=CollaborationMode.EXPERT_TEAM,
            task_id=task.id,
            status="completed",
            results=expert_results,
            final_output=synthesis,
            metadata={"domains": domains, "expert_count": len(selected_agents)}
        )

    async def _review_execute(
        self,
        agents: List[Agent],
        task: Task,
        max_revisions: int = 3,
        **kwargs
    ) -> CollaborationResult:
        """批评审查: Generator → Reviewer → Revision"""
        if len(agents) < 2:
            return await self._sequential_execute(agents, task)

        generator = agents[0]
        reviewers = agents[1:]

        all_results = []

        # 第一轮: 生成
        gen_result = await self._execute_agent(generator, task.input_data, task.timeout)
        all_results.append(gen_result)

        current_output = gen_result.output
        revisions = 0

        for reviewer in reviewers:
            # 审查
            review_result = await self._execute_agent(
                reviewer,
                {"output": current_output, "task": task.description},
                task.timeout
            )
            all_results.append(review_result)

            # 检查是否需要修订
            if review_result.output.get("needs_revision", False):
                # 修订
                revision_result = await self._execute_agent(
                    generator,
                    {"original": current_output, "feedback": review_result.output},
                    task.timeout
                )
                all_results.append(revision_result)
                current_output = revision_result.output
                revisions += 1

                if revisions >= max_revisions:
                    break
            else:
                break

        return CollaborationResult(
            mode=CollaborationMode.REVIEW,
            task_id=task.id,
            status="completed",
            results=all_results,
            final_output=current_output,
            metadata={"revisions": revisions}
        )

    # ===== 辅助方法 =====

    async def _execute_agent(
        self,
        agent: Agent,
        input_data: Any,
        timeout: float
    ) -> TaskResult:
        """执行 Agent"""
        import time
        start_time = time.time()

        try:
            if agent.handler:
                # 使用自定义处理器
                if asyncio.iscoroutinefunction(agent.handler):
                    output = await asyncio.wait_for(agent.handler(input_data), timeout=timeout)
                else:
                    output = agent.handler(input_data)
            else:
                # 默认处理器
                output = {"status": "executed", "agent": agent.id, "input": input_data}

            duration_ms = (time.time() - start_time) * 1000

            return TaskResult(
                task_id="",
                agent_id=agent.id,
                status=AgentStatus.COMPLETED,
                output=output,
                duration_ms=duration_ms
            )

        except asyncio.TimeoutError:
            return TaskResult(
                task_id="",
                agent_id=agent.id,
                status=AgentStatus.FAILED,
                error=f"Timeout after {timeout}s",
                duration_ms=(time.time() - start_time) * 1000
            )

        except Exception as e:
            return TaskResult(
                task_id="",
                agent_id=agent.id,
                status=AgentStatus.FAILED,
                error=str(e),
                duration_ms=(time.time() - start_time) * 1000
            )

    def _merge_outputs(self, outputs: List[Any]) -> Any:
        """合并多个输出"""
        if not outputs:
            return None

        # 简单合并策略
        if all(isinstance(o, dict) for o in outputs):
            merged = {}
            for o in outputs:
                merged.update(o)
            return merged

        if all(isinstance(o, list) for o in outputs):
            result = []
            for o in outputs:
                result.extend(o if isinstance(o, list) else [o])
            return result

        return outputs

    def _summarize_perspectives(self, perspectives: List[Any]) -> str:
        """汇总多个观点"""
        if not perspectives:
            return ""

        if all(isinstance(p, str) for p in perspectives):
            return "\n\n".join(perspectives)

        return str(perspectives)

    def _check_consensus(self, perspectives: List[Any], threshold: float = 0.7) -> bool:
        """检查是否达成共识"""
        if len(perspectives) < 2:
            return True

        # 简化的共识检查：比较输出的相似度
        str_perspectives = [str(p) for p in perspectives]
        if len(set(str_perspectives)) == 1:
            return True

        # 检查多数一致
        counter = Counter(str_perspectives)
        most_common_count = counter.most_common(1)[0][1]
        return most_common_count / len(perspectives) >= threshold

    def _majority_vote(self, perspectives: List[Any]) -> Any:
        """多数投票"""
        if not perspectives:
            return None

        str_perspectives = [str(p) for p in perspectives]
        counter = Counter(str_perspectives)
        winner = counter.most_common(1)[0][0]

        # 尝试解析回原始类型
        for p in perspectives:
            if str(p) == winner:
                return p

        return winner

    def _identify_domains(self, description: str) -> List[str]:
        """识别任务领域"""
        description_lower = description.lower()

        domain_keywords = {
            "code": ["代码", "code", "编程", "开发", "function"],
            "design": ["设计", "design", "UI", "界面", "用户体验"],
            "security": ["安全", "security", "漏洞", "加密"],
            "data": ["数据", "data", "分析", "统计"],
            "research": ["研究", "research", "调研", "分析"],
            "document": ["文档", "document", "写作", "编辑"],
        }

        domains = []
        for domain, keywords in domain_keywords.items():
            if any(kw in description_lower for kw in keywords):
                domains.append(domain)

        return domains or ["general"]

    def _select_expert(self, agents: List[Agent], domain: str) -> Optional[Agent]:
        """选择领域专家"""
        for agent in agents:
            if domain in agent.domains:
                return agent

        # 回退到第一个匹配的
        for agent in agents:
            if agent.capabilities:
                return agent

        return agents[0] if agents else None

    async def _synthesize_opinions(
        self,
        opinions: List[Any],
        domains: List[str]
    ) -> Dict:
        """综合专家意见"""
        return {
            "domains": domains,
            "opinions": opinions,
            "synthesis": f"综合 {len(opinions)} 位专家意见",
            "summary": "已完成专家团队协作"
        }

    # ===== 统计和历史 =====

    def get_execution_history(
        self,
        mode: Optional[CollaborationMode] = None,
        limit: int = 100
    ) -> List[CollaborationResult]:
        """获取执行历史"""
        history = self.execution_history

        if mode:
            history = [h for h in history if h.mode == mode]

        return history[-limit:]


# ===== 便捷函数 =====

def create_coordinator(timeout: float = 60.0) -> AgentCoordinator:
    """创建协作调度器"""
    return AgentCoordinator(timeout=timeout)


def create_sample_agents() -> List[Dict]:
    """创建示例 Agents"""
    return [
        {
            "id": "architect",
            "name": "Architect Agent",
            "role": "architect",
            "capabilities": ["architecture", "design"],
            "domains": ["design"]
        },
        {
            "id": "engineer",
            "name": "Engineer Agent",
            "role": "engineer",
            "capabilities": ["coding", "implementation"],
            "domains": ["code"]
        },
        {
            "id": "reviewer",
            "name": "Reviewer Agent",
            "role": "reviewer",
            "capabilities": ["review", "quality"],
            "domains": ["security", "general"]
        }
    ]


# ===== 测试 =====

if __name__ == "__main__":
    async def test_coordinator():
        """测试协作调度器"""
        coordinator = AgentCoordinator()

        # 注册 Agents
        for agent_dict in create_sample_agents():
            coordinator.register_agent(agent_dict)

        # 定义处理器
        def architect_handler(input_data):
            return {
                "analysis": "Architecture analysis complete",
                "sub_tasks": [
                    {"description": "Implement API", "input": input_data.get("input")},
                    {"description": "Write tests", "input": input_data.get("input")}
                ]
            }

        def engineer_handler(input_data):
            return {"code": "Implementation complete", "input": input_data}

        def reviewer_handler(input_data):
            needs_revision = input_data.get("output", {}).get("code", "") == ""
            return {"approved": not needs_revision, "needs_revision": needs_revision}

        coordinator.get_agent("architect").handler = architect_handler
        coordinator.get_agent("engineer").handler = engineer_handler
        coordinator.get_agent("reviewer").handler = reviewer_handler

        # 测试顺序执行
        print("=== 测试顺序执行 ===")
        task = Task(
            description="Build a feature",
            input_data={"feature": "login"}
        )
        result = await coordinator.execute(
            CollaborationMode.SEQUENTIAL,
            ["architect", "engineer"],
            task
        )
        print(f"模式: {result.mode}")
        print(f"状态: {result.status}")
        print(f"结果数: {len(result.results)}")

        # 测试层级执行
        print("\n=== 测试层级执行 ===")
        task2 = Task(description="Build system", input_data={"input": "test"})
        result2 = await coordinator.execute(
            CollaborationMode.HIERARCHICAL,
            ["architect", "engineer", "engineer"],
            task2
        )
        print(f"模式: {result2.mode}")
        print(f"状态: {result2.status}")

        print("\n测试完成!")

    asyncio.run(test_coordinator())
