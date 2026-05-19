#!/usr/bin/env python3
"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Closed Loop Orchestrator ≡ Orchestrator
# 内涵 ≝ {Closed, Loop, Orchestrator}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, ClosedLoopOrchestrator)}
# 功能 ⊢ {Closed_Loop, Loop_Orchestrator, Orchestrator_Init}
# =============================================================================

"""
Closed-Loop Orchestrator - 多任务并行编排器

启动方式:
    python3 bin/devtools/governance/closed_loop_orchestrator.py --parallel

功能:
- 多进程并行执行 Phase 1 任务
- 实时监控进度和指标
- 自动故障恢复
- 生成日报和周报
"""

import argparse
import json
import logging
import multiprocessing as mp
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from pathlib import Path

# Add project root to path
# [PB-5] sys.path.insert(0, str(Path(__file__).parent.parent.parent))

try:
    from organs.D_Logos.organs.quality_probe import QualityProbe
except ImportError:
    QualityProbe = None  # type: ignore[misc, assignment]

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
_log = logging.getLogger(__name__)


@dataclass
class TaskSpec:
    """任务规格定义"""

    task_id: str
    name: str
    week: int
    priority: str  # P0, P1, P2
    module_path: str
    function_name: str
    estimated_hours: float
    dependencies: list[str] = field(default_factory=list)
    status: str = "pending"  # pending, running, completed, failed
    started_at: datetime | None = None
    completed_at: datetime | None = None
    error_message: str | None = None
    retry_count: int = 0
    max_retries: int = 3


@dataclass
class ProgressReport:
    """进度报告"""

    total_tasks: int
    completed_tasks: int
    failed_tasks: int
    running_tasks: int
    pending_tasks: int
    overall_progress: float  # 0.0 - 1.0
    estimated_completion: datetime
    current_velocity: float  # tasks per hour
    quality_score: float


class ClosedLoopOrchestrator:
    """闭环系统编排器"""

    def __init__(self, config_path: str | None = None):
        self.config = self._load_config(config_path)
        self.tasks = self._initialize_tasks()
        self.task_results: dict[str, dict] = {}
        self.start_time = datetime.now()

        # 进程池配置
        self.max_workers = self.config.get("max_workers", mp.cpu_count())
        _log.info(f"Initialized orchestrator with {self.max_workers} workers")

    def _load_config(self, config_path: str | None) -> dict:
        """加载配置"""
        default_config = {
            "max_workers": mp.cpu_count(),
            "retry_delay_seconds": 60,
            "task_timeout_seconds": 3600,
            "progress_report_interval_minutes": 15,
            "output_dir": "analysis/analysis/logs/closed-loop-orchestrator",
        }

        if config_path and Path(config_path).exists():
            with open(config_path) as f:
                default_config.update(json.load(f))

        return default_config

    def _initialize_tasks(self) -> list[TaskSpec]:
        """初始化 Phase 1 所有任务"""
        tasks = [
            # Week 1: Quality Gate
            TaskSpec(
                task_id="W1T1",
                name="Quality Probe Core Implementation",
                week=1,
                priority="P0",
                module_path="organs.D_Logos.organs.quality_probe",
                function_name="create_quality_probe_module",
                estimated_hours=16,
                dependencies=[],
            ),
            TaskSpec(
                task_id="W1T2",
                name="GitHub Action Workflow Integration",
                week=1,
                priority="P0",
                module_path="organs.D_Logos.organs.ci_integration",
                function_name="setup_github_action_workflow",
                estimated_hours=8,
                dependencies=["W1T1"],
            ),
            TaskSpec(
                task_id="W1T3",
                name="Auto-Fix Engine Basic Features",
                week=1,
                priority="P0",
                module_path="organs.D_Logos.organs.auto_fix_engine",
                function_name="implement_auto_fix_strategies",
                estimated_hours=16,
                dependencies=["W1T1"],
            ),
            TaskSpec(
                task_id="W1T4",
                name="Tests and Documentation",
                week=1,
                priority="P1",
                module_path="organs.D_Logos.organs.test_generator",
                function_name="generate_tests_and_docs",
                estimated_hours=8,
                dependencies=["W1T2", "W1T3"],
            ),
            # Week 2: Meta-Validate
            TaskSpec(
                task_id="W2T1",
                name="Meta-Validate Closed Loop Core",
                week=2,
                priority="P0",
                module_path="organs.D_Logos.organs.meta_validate_closed_loop",
                function_name="implement_meta_validation",
                estimated_hours=16,
                dependencies=["W1T4"],
            ),
            TaskSpec(
                task_id="W2T2",
                name="Benchmark Suite Implementation",
                week=2,
                priority="P0",
                module_path="organs.D_Logos.organs.benchmark_suite",
                function_name="create_benchmark_tests",
                estimated_hours=8,
                dependencies=["W2T1"],
            ),
            TaskSpec(
                task_id="W2T3",
                name="Confidence Calculator & Dynamic Threshold",
                week=2,
                priority="P1",
                module_path="organs.D_Logos.organs.confidence_calculator",
                function_name="implement_confidence_system",
                estimated_hours=8,
                dependencies=["W2T1"],
            ),
            # Week 3: Authority Graph
            TaskSpec(
                task_id="W3T1",
                name="Authority Graph Core Implementation",
                week=3,
                priority="P0",
                module_path="organs.D_Logos.organs.authority_graph",
                function_name="build_authority_graph_system",
                estimated_hours=16,
                dependencies=["W2T3"],
            ),
            TaskSpec(
                task_id="W3T2",
                name="Visualization Tools",
                week=3,
                priority="P1",
                module_path="organs.D_Logos.organs.graph_visualizer",
                function_name="create_visualization_tools",
                estimated_hours=8,
                dependencies=["W3T1"],
            ),
            TaskSpec(
                task_id="W3T3",
                name="Orphan Resolver",
                week=3,
                priority="P1",
                module_path="organs.D_Logos.organs.orphan_resolver",
                function_name="implement_orphan_resolution",
                estimated_hours=8,
                dependencies=["W3T1"],
            ),
            # Week 4: Dashboard & Integration
            TaskSpec(
                task_id="W4T1",
                name="Metrics Dashboard v1.0",
                week=4,
                priority="P0",
                module_path="organs.D_Logos.organs.metrics_dashboard",
                function_name="build_metrics_dashboard",
                estimated_hours=16,
                dependencies=["W3T3"],
            ),
            TaskSpec(
                task_id="W4T2",
                name="End-to-End Integration Tests",
                week=4,
                priority="P0",
                module_path="tests.integration.test_closed_loop_system",
                function_name="run_integration_tests",
                estimated_hours=8,
                dependencies=["W4T1"],
            ),
        ]

        _log.info(f"Initialized {len(tasks)} tasks for Phase 1")
        return tasks

    def execute_task(self, task: TaskSpec) -> dict:
        """执行单个任务（在实际进程中运行）"""
        _log.info(f"Starting task {task.task_id}: {task.name}")
        task.status = "running"
        task.started_at = datetime.now()

        try:
            # 动态导入模块
            module = __import__(task.module_path, fromlist=[task.function_name])
            func = getattr(module, task.function_name)

            # 执行任务函数
            result = func()

            task.status = "completed"
            task.completed_at = datetime.now()

            _log.info(
                f"Completed task {task.task_id} in {(task.completed_at - task.started_at).total_seconds() / 60:.1f} minutes"
            )

            return {
                "task_id": task.task_id,
                "status": "completed",
                "duration_minutes": (task.completed_at - task.started_at).total_seconds() / 60,
                "result": result,
            }

        except Exception as e:
            task.error_message = str(e)
            task.retry_count += 1

            if task.retry_count >= task.max_retries:
                task.status = "failed"
                task.completed_at = datetime.now()
                _log.error(f"Task {task.task_id} failed after {task.retry_count} retries: {e}")

                return {
                    "task_id": task.task_id,
                    "status": "failed",
                    "error": str(e),
                    "retries": task.retry_count,
                }
            else:
                _log.warning(
                    f"Task {task.task_id} failed, will retry ({task.retry_count}/{task.max_retries}): {e}"
                )
                raise  # Re-raise for retry logic

    def get_ready_tasks(self) -> list[TaskSpec]:
        """获取可执行的任务（依赖已满足）"""
        ready = []
        for task in self.tasks:
            if task.status != "pending":
                continue

            # 检查依赖
            deps_met = all(
                any(t.task_id == dep and t.status == "completed" for t in self.tasks)
                for dep in task.dependencies
            )

            if deps_met:
                ready.append(task)

        return ready

    def generate_progress_report(self) -> ProgressReport:
        """生成进度报告"""
        total = len(self.tasks)
        completed = sum(1 for t in self.tasks if t.status == "completed")
        failed = sum(1 for t in self.tasks if t.status == "failed")
        running = sum(1 for t in self.tasks if t.status == "running")
        pending = sum(1 for t in self.tasks if t.status == "pending")

        progress = completed / total if total > 0 else 0

        # 估算完成时间
        elapsed = (datetime.now() - self.start_time).total_seconds() / 3600  # hours
        velocity = completed / elapsed if elapsed > 0 else 0
        remaining_tasks = total - completed - failed
        estimated_hours_remaining = remaining_tasks / velocity if velocity > 0 else 999
        estimated_completion = datetime.now() + timedelta(hours=estimated_hours_remaining)

        # 计算质量评分
        quality_score = self._calculate_quality_score()

        return ProgressReport(
            total_tasks=total,
            completed_tasks=completed,
            failed_tasks=failed,
            running_tasks=running,
            pending_tasks=pending,
            overall_progress=progress,
            estimated_completion=estimated_completion,
            current_velocity=velocity,
            quality_score=quality_score,
        )

    def _calculate_quality_score(self) -> float:
        """計算当前质量评分 by scanning docs with QualityProbe."""
        if QualityProbe is None:
            _log.warning("QualityProbe not available; returning baseline score")
            return 88.0

        try:
            probe = QualityProbe()
            docs_dir = Path("docs")
            if not docs_dir.exists():
                _log.warning("docs/ directory not found; returning baseline score")
                return 88.0

            results = probe.scan_directory(docs_dir)
            if not results:
                return 88.0

            avg_score = sum(r.score for r in results) / len(results)
            _log.info(f"Quality score calculated from {len(results)} docs: {avg_score:.1f}")
            return round(avg_score, 2)
        except (OSError, ValueError, RuntimeError) as e:
            _log.warning(f"Quality score calculation failed: {e}")
            return 88.0  # Fallback baseline

    def run_parallel(self) -> bool:
        """并行执行所有任务"""
        _log.info("=" * 80)
        _log.info("Starting Closed-Loop System Phase 1 - Parallel Execution Mode")
        _log.info("=" * 80)

        max_concurrent = min(self.max_workers, 4)  # 最多 4 个并发

        with ProcessPoolExecutor(max_workers=max_concurrent) as executor:
            futures = {}

            while True:
                # 提交就绪任务
                ready_tasks = self.get_ready_tasks()
                for task in ready_tasks:
                    if len(futures) < max_concurrent:
                        task.status = "queued"
                        future = executor.submit(self.execute_task, task)
                        futures[future] = task
                        _log.info(f"Queued task {task.task_id}")

                # 处理完成的任务
                done_futures = [f for f in futures if f.done()]
                for future in done_futures:
                    task = futures.pop(future)
                    try:
                        result = future.result(timeout=self.config["task_timeout_seconds"])
                        self.task_results[task.task_id] = result

                        if result["status"] == "failed":
                            # 重试逻辑
                            if task.retry_count < task.max_retries:
                                task.status = "pending"  # 重新进入队列
                                _log.info(f"Scheduled retry for {task.task_id}")
                            else:
                                _log.error(f"Task {task.task_id} permanently failed")

                    except (
                        AttributeError,
                        FileNotFoundError,
                        ImportError,
                        OSError,
                        RuntimeError,
                        TimeoutError,
                        TypeError,
                        ValueError,
                    ) as e:
                        _log.error(f"Task {task.task_id} exception: {e}")
                        task.status = "failed"

                # 检查是否全部完成
                all_done = all(t.status in ["completed", "failed"] for t in self.tasks)

                if all_done:
                    break

                # 等待一段时间
                time.sleep(5)

            # 最终报告
            report = self.generate_progress_report()
            self._print_final_report(report)

            return report.failed_tasks == 0

    def _print_final_report(self, report: ProgressReport):
        """打印最终报告"""
        print("\n" + "=" * 80)
        print("PHASE 1 EXECUTION COMPLETE")
        print("=" * 80)
        print(f"Total Tasks: {report.total_tasks}")
        print(f"✅ Completed: {report.completed_tasks}")
        print(f"❌ Failed: {report.failed_tasks}")
        print(f"📊 Overall Progress: {report.overall_progress * 100:.1f}%")
        print(f"⚡ Velocity: {report.current_velocity:.2f} tasks/hour")
        print(f"🎯 Quality Score: {report.quality_score:.2f}/100")
        print(f"⏰ Estimated Completion: {report.estimated_completion.strftime('%Y-%m-%d %H:%M')}")
        print("=" * 80)

        # 保存报告
        output_dir = Path(self.config["output_dir"])
        output_dir.mkdir(parents=True, exist_ok=True)

        report_file = (
            output_dir / f"phase1-final-report-{datetime.now().strftime('%Y%m%d-%H%M%S')}.json"
        )
        with open(report_file, "w") as f:
            json.dump(
                {
                    "completed_tasks": report.completed_tasks,
                    "failed_tasks": report.failed_tasks,
                    "overall_progress": report.overall_progress,
                    "quality_score": report.quality_score,
                    "completion_time": report.estimated_completion.isoformat(),
                    "task_results": self.task_results,
                },
                f,
                indent=2,
            )

        _log.info(f"Final report saved to {report_file}")


def main():
    parser = argparse.ArgumentParser(description="Closed-Loop Orchestrator")
    parser.add_argument("--parallel", action="store_true", help="Run in parallel mode")
    parser.add_argument("--config", type=str, help="Config file path")
    parser.add_argument("--workers", type=int, help="Number of worker processes")

    args = parser.parse_args()

    orchestrator = ClosedLoopOrchestrator(config_path=args.config)

    if args.workers:
        orchestrator.max_workers = args.workers

    if args.parallel:
        success = orchestrator.run_parallel()
        sys.exit(0 if success else 1)
    else:
        print("Use --parallel to start parallel execution")
        sys.exit(1)


if __name__ == "__main__":
    main()
