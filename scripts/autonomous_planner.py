#!/usr/bin/env python3
# ---
# domain: scripts
# layer: tool
# status: active
# ---
"""自主规划器 — 统一入口，封装三场景全部能力。

Usage:
    # CLI single step
    python3 scripts/autonomous_planner.py step:analyze "Rust学习"

    # CLI full pipeline
    python3 scripts/autonomous_planner.py pipeline --goal "我的编程语言学习"

    # Python API
    result = plan_and_execute("分析我的Rust学习", steps=["analyze"])
"""

from __future__ import annotations

import json
import sys
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

# File lives at scripts/autonomous_planner.py, so parent.parent is the project root
PROJECT_ROOT = Path(__file__).resolve().parent.parent
REPORT_DIR = PROJECT_ROOT / "data" / "planning_results"
DEFAULT_PIPELINE_STEPS = ["ingest", "council", "analyze"]
FULL_PIPELINE_STEPS = ["ingest", "council", "analyze", "first_principles", "perceive", "reflect"]

# Ensure project root is on sys.path so direct imports of project modules work
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


# ── 步骤注册表 ──

STEPS: dict[str, dict[str, Any]] = {
    "ingest": {
        "name": "知识采集",
        "desc": "运行 personal_ingest 管道，解析数据源注入 FactGraph",
        "requires_goal": False,
        "run": lambda goal, auto: _run_ingest(auto),
    },
    "council": {
        "name": "冲突审议",
        "desc": "注入冲突→检测→Council辩论→加权合并→回忆验证",
        "requires_goal": False,
        "run": lambda goal, auto: _run_council(auto),
    },
    "analyze": {
        "name": "智能分析",
        "desc": "任务拆解→多源检索→洞察生成→图谱更新→闭环验证",
        "requires_goal": True,
        "run": lambda goal, auto: _run_analyze(goal, auto),
    },
    "reflect": {
        "name": "反思学习",
        "desc": "记录管道运行→提取经验→检测模式→反馈学习",
        "requires_goal": False,
        "run": lambda goal, auto: _run_reflect(auto),
    },
    "evolve": {
        "name": "进化学习",
        "desc": "ROI评估→模式提取→基因组写入→进化建议",
        "requires_goal": False,
        "enabled": False,
        "run": lambda goal, auto: _run_dgenesis(auto),
    },
    "perceive": {
        "name": "外部感知",
        "desc": "网页搜索→内容抓取→事实注入→知识增强",
        "requires_goal": True,
        "run": lambda goal, auto: _run_perceive(goal, auto),
    },
    "first_principles": {
        "name": "本质分析",
        "desc": "第一性原理拆解→基本真理→约束→假设→重构",
        "requires_goal": True,
        "run": lambda goal, auto: _run_first_principles(goal, auto),
    },
}


# ── 执行器 ──


def retry(max_attempts: int = 2, delay: float = 1.0, backoff: float = 2.0):
    """重试装饰器 — 失败后等待+重试，指数退避。"""

    def decorator(func):
        def wrapper(*args, **kwargs):
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except (ImportError, KeyError, OSError, RuntimeError, TypeError, ValueError) as exc:
                    if attempt < max_attempts:
                        wait = delay * (backoff ** (attempt - 1))
                        print(f"    ⚠️  retry {attempt}/{max_attempts} after {wait:.1f}s: {exc}")
                        time.sleep(wait)
                    else:
                        print(f"    ❌ failed after {max_attempts} attempts: {exc}")
                        return False
            return False

        return wrapper

    return decorator


@retry()
def _run_ingest(auto: bool = True) -> bool:
    from workflows.personal_ingest.run_pipeline import phase1_extract, phase2_ingest, phase3_verify

    print("\n  ▶ [个人知识采集管道]")
    ok1 = phase1_extract(auto)
    if not ok1:
        return False
    ok2 = phase2_ingest(auto)
    if not ok2:
        return False
    ok3 = phase3_verify(auto)
    return ok3


@retry()
def _run_council(auto: bool = True) -> bool:
    import asyncio
    import sqlite3

    from workflows.scenario2.apply_weighted_merge import apply_weights, load_and_weight
    from workflows.scenario2.detect_conflicts import get_conflict_via_definitions
    from workflows.scenario2.inject_personal_conflicts import inject_conflicts
    from workflows.scenario2.recall_verification import run_verification
    from workflows.scenario2.run_council_deliberation import (
        run_deterministic_council,
        run_llm_council,
    )

    DB_PATH = str(PROJECT_ROOT / "data" / "db" / "organs" / "memory" / "fact_graph.db")

    print("\n  ▶ [注入冲突]")
    inject_conflicts(DB_PATH)
    print("  ▶ [冲突检测]")
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        conflicts = get_conflict_via_definitions(conn)
    finally:
        conn.close()
    print(f"  ▶ [Council审议] ({len(conflicts)} conflicts)")
    for c in conflicts:
        try:
            result = asyncio.run(run_llm_council(c))
        except (AttributeError, ImportError, OSError, RuntimeError, TypeError, ValueError):
            result = run_deterministic_council(c)
        if result is None:
            result = run_deterministic_council(c)
        print(f"    {result['sub']}: {result['method']}")
    print("  ▶ [加权合并]")
    results = load_and_weight(DB_PATH)
    conn = sqlite3.connect(DB_PATH)
    try:
        stats = apply_weights(conn, results)
    finally:
        conn.close()
    print(f"    Updated {stats['updated']} facts")
    print("  ▶ [回忆验证]")
    verification = run_verification()
    print(f"    Hit rate: {verification['metrics']['hit_rate']:.0%}")
    return True


@retry()
def _run_analyze(goal: str, auto: bool = True) -> bool:
    import sqlite3

    from workflows.scenario3.insight_generator import analyze_facts, update_graph
    from workflows.scenario3.knowledge_retriever import retrieve
    from workflows.scenario3.task_decomposer import decompose

    print("  ▶ [任务拆解]")
    result = decompose(goal)
    print(f"    {len(result.tasks)} tasks, method={result.method}")
    print("  ▶ [知识检索]")
    retrieval = retrieve(goal)

    # — 回退链：LIKE检索 -> n-gram排序 -> 全局扫描
    facts = retrieval.get("graph_results", [])
    if not facts:
        try:
            from workflows.scenario3.knowledge_retriever import ranked_query

            conn = sqlite3.connect(
                str(PROJECT_ROOT / "data" / "db" / "organs" / "memory" / "fact_graph.db")
            )
            facts = ranked_query(conn, goal, limit=20, min_score=0.05)
            conn.close()
            if facts:
                retrieval["graph_results"] = facts
                print(f"    Fallback ranked: {len(facts)} hits")
        except (ImportError, OSError, RuntimeError, sqlite.Error, TypeError, ValueError) as exc:
            print(f"    ⚠️ ranked fallback failed: {exc}")

    if not facts:
        try:
            conn = sqlite3.connect(
                str(PROJECT_ROOT / "data" / "db" / "organs" / "memory" / "fact_graph.db")
            )
            rows = conn.execute(
                "SELECT id, sub, pred, obj FROM fact_triples ORDER BY id DESC LIMIT 30"
            ).fetchall()
            facts = [
                {"id": r[0], "sub": r[1], "pred": r[2], "obj": r[3], "source": "global", "confidence": 0.5}
                for r in rows
            ]
            conn.close()
            retrieval["graph_results"] = facts
            if facts:
                print(f"    Fallback broad: {len(facts)} hits")
        except (OSError, RuntimeError, sqlite.Error, TypeError, ValueError) as exc:
            print(f"    ⚠️ broad fallback failed: {exc}")

    print(
        f"    FactGraph: {retrieval['total_graph_hits']} hits, Raw: {retrieval['total_raw_hits']} hits"
    )
    print("  ▶ [洞察生成]")
    facts = retrieval.get("graph_results", [])
    if facts:
        insight = analyze_facts(facts, goal)
        graph_stats = update_graph(insight)
        print(
            f"    {insight['total_facts_analyzed']} facts, {graph_stats['relations_added']} new relations"
        )
    print("  ▶ [闭环验证]")
    try:
        conn = sqlite3.connect(
            str(PROJECT_ROOT / "data" / "db" / "organs" / "memory" / "fact_graph.db")
        )
        rows = conn.execute(
            "SELECT COUNT(*) FROM fact_triples WHERE source_node_id LIKE '%scenario3%'"
        ).fetchall()
        print(f"    ✅ 闭环验证: {rows[0][0]} 条场景三相关关系")
        conn.close()
    except sqlite3.Error as exc:
        print(f"    ⚠️ 闭环验证查询失败: {exc}")
    return True


@retry()
def _run_reflect(auto: bool = True) -> bool:
    try:
        from workflows.reflection.bridge import run_reflect
        return run_reflect(auto=auto)
    except ImportError as exc:
        print(f"    Reflection bridge unavailable: {exc}")
        return False


@retry()
def _run_dgenesis(auto: bool = True) -> bool:
    try:
        from workflows.dgenesis.bridge import execute
        return execute(auto=auto)
    except ImportError as exc:
        print(f"    D-Genesis bridge unavailable: {exc}")
        return False


@retry()
def _run_perceive(goal: str, auto: bool = True) -> bool:
    try:
        from workflows.perception.run_perception import run_perceive
        return run_perceive(goal, auto)
    except ImportError as exc:
        print(f"    Perception module unavailable: {exc}")
        return False


@retry()
def _run_first_principles(goal: str, auto: bool = True) -> bool:
    try:
        from workflows.first_principles.analyzer import run_first_principles
        return run_first_principles(goal, auto)
    except ImportError as exc:
        print(f"    First Principles unavailable: {exc}")
        return False


# ── 并发执行辅助 ──


def _execute_step(
    step_name: str,
    goal: str,
    auto: bool,
) -> tuple[str, bool]:
    """执行单个步骤，返回 (步骤名, 成功/失败)。供并发执行器调用。"""
    step = STEPS.get(step_name)
    if not step:
        print(f"  ❌ 未知步骤: {step_name}")
        return step_name, False
    if step.get("enabled", True) is False:
        print(f"  ⚠️ {step['name']} disabled: experimental step is not registered")
        return step_name, False

    print(f"\n--- [{step['name']}] {step['desc']} ---")
    try:
        ok = step["run"](goal, auto)
        status = "✅" if ok else "❌"
        print(f"  {status} {step['name']}")
        return step_name, ok
    except (OSError, KeyError, TypeError, ValueError) as exc:
        print(f"  ❌ {step['name']}: {exc}")
        return step_name, False


# ── 公共 API ──


def plan_and_execute(
    goal: str,
    steps: list[str] | None = None,
    auto: bool = True,
    concurrent: bool = False,
) -> dict[str, Any]:
    """执行自主规划流水线。

    Args:
        goal: 目标描述
        steps: 要执行的步骤，None=全链路
        auto: 是否跳过 HITL
        concurrent: 是否并发执行独立步骤（ingest+council 并行，analyze 在之后执行）

    Returns:
        执行结果统计。
    """
    if steps is None:
        steps = list(DEFAULT_PIPELINE_STEPS)

    print(f"\n{'=' * 60}")
    print("  自主规划器 v1.0")
    print(f"  目标: {goal}")
    print(f"  步骤: {', '.join(steps)}")
    print(f"  并发: {'开启' if concurrent else '关闭'}")
    print(f"  时间: {datetime.now(UTC).isoformat()}")
    print(f"{'=' * 60}")

    # State management: check for resume (sequential mode only)
    state = None
    if not concurrent:
        try:
            from workflows.planner_state import (
                checkpoint_step,
                clear_state,
                get_resume_state,
                save_pipeline_state,
            )
            remaining_steps, resume_state = get_resume_state(goal, steps)
            if resume_state:
                print(f"  Resuming: skipped {len(steps) - len(remaining_steps)} completed steps")
                steps = remaining_steps
                state = resume_state
            else:
                state = save_pipeline_state(goal, steps)
        except ImportError:
            pass

    results: dict[str, bool] = {}

    if concurrent:
        import concurrent.futures as futures

        # 将步骤分为两组：
        #   组A：不依赖 goal 的步骤（ingest, council）——可并发
        #   组B：依赖 goal 的步骤（analyze）——等待组A完成后顺序执行
        no_goal_steps = [
            sn for sn in steps
            if STEPS.get(sn, {}).get("requires_goal") is False
        ]
        goal_steps = [
            sn for sn in steps
            if STEPS.get(sn, {}).get("requires_goal") is not False
        ]

        # 组A：并发执行
        if no_goal_steps:
            max_workers = min(len(no_goal_steps), 4)
            with futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
                future_map = {
                    executor.submit(_execute_step, sn, goal, auto): sn
                    for sn in no_goal_steps
                }
                for future in futures.as_completed(future_map):
                    try:
                        sn, ok = future.result()
                        results[sn] = ok
                        if state and not concurrent:
                            try:
                                checkpoint_step(state, sn, "passed" if ok else "failed", None if ok else f"{sn} failed")
                            except (ImportError, NameError):
                                pass
                    except (ImportError, OSError, RuntimeError, TypeError, ValueError, KeyError) as exc:
                        sn = future_map[future]
                        print(f"  ❌ {sn}: {exc}")
                        results[sn] = False

        # 组B：顺序执行（需要等组A完成）
        for sn in goal_steps:
            sn_name, ok = _execute_step(sn, goal, auto)
            results[sn_name] = ok
            if state and not concurrent:
                try:
                    checkpoint_step(state, sn_name, "passed" if ok else "failed", None if ok else f"{sn_name} failed")
                except (ImportError, NameError):
                    pass
    else:
        # 顺序执行（原逻辑）
        for step_name in steps:
            step = STEPS.get(step_name)
            if not step:
                print(f"  ❌ 未知步骤: {step_name}")
                results[step_name] = False
                continue
            if step.get("enabled", True) is False:
                print(f"  ⚠️ {step['name']} disabled: experimental step is not registered")
                results[step_name] = False
                continue

            print(f"\n--- [{step['name']}] {step['desc']} ---")
            try:
                ok = step["run"](goal, auto)
                results[step_name] = ok
                status = "✅" if ok else "❌"
                print(f"  {status} {step['name']}")
                if state and not concurrent:
                    try:
                        checkpoint_step(state, step_name, "passed" if ok else "failed", None if ok else f"{step_name} failed")
                    except (ImportError, NameError):
                        pass
            except (OSError, KeyError, TypeError, ValueError) as exc:
                print(f"  ❌ {step['name']}: {exc}")
                results[step_name] = False
                if state and not concurrent:
                    try:
                        checkpoint_step(state, step_name, "failed", str(exc))
                    except (ImportError, NameError):
                        pass
                if not auto:
                    break

    summary = {
        "goal": goal,
        "steps_executed": steps,
        "results": results,
        "all_passed": all(results.values()),
        "completed_at": datetime.now(UTC).isoformat(),
    }

    print(f"\n{'=' * 60}")
    print(f"  {'✅ 全部通过' if summary['all_passed'] else '⚠️ 部分失败'}")
    for s, ok in results.items():
        print(f"  {'✅' if ok else '❌'} {s}: {STEPS[s]['name']}")
    print(f"{'=' * 60}")

    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    (REPORT_DIR / "last_result.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    if summary["all_passed"] and state and not concurrent:
        try:
            clear_state()
        except (ImportError, NameError):
            pass

    return summary


# ── CLI ──


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description="自主规划器 - 个人研究助手入口")
    parser.add_argument(
        "command", nargs="?", default="pipeline", help="step:name (单步) 或 pipeline (全链路)"
    )
    parser.add_argument(
        "extra", nargs="*", default=[], help="step:name 的 goal 参数或 pipeline 的 --goal 值"
    )
    parser.add_argument("--auto", action="store_true", default=True, help="自动模式（跳过HITL）")
    parser.add_argument("--full", action="store_true", default=False, help="运行全6步骤管线")
    parser.add_argument("--concurrent", action="store_true", default=False, help="并发执行独立步骤")

    args = parser.parse_args()

    goal = ""
    steps: list[str] = []

    if args.command.startswith("step:"):
        step_name = args.command.split(":", 1)[1]
        if step_name not in STEPS:
            print(f"❌ 未知步骤: {step_name}，可选: {', '.join(STEPS.keys())}")
            sys.exit(1)
        steps = [step_name]
        goal = " ".join(args.extra) if args.extra else "分析我的编程语言学习"
    elif args.command.startswith("scenario:"):
        scenario_name = args.command.split(":", 1)[1]
        try:
            from workflows.SCENARIOS import SCENARIOS  # noqa: PLC0415
        except ImportError:
            SCENARIOS = {}  # type: ignore[assignment]
        if scenario_name not in SCENARIOS:
            available = ", ".join(SCENARIOS.keys())
            print(f"❌ 未知场景: {scenario_name}，可选: {available}")
            sys.exit(1)
        s = SCENARIOS[scenario_name]
        goal = " ".join(args.extra) if args.extra else s["desc"]
        steps = list(s["steps"])
        print(f"场景: {s['name']} — {s['desc']}")
    else:
        # pipeline mode
        goal = " ".join(args.extra) if args.extra else "分析我的编程语言学习"
        steps = (
            list(FULL_PIPELINE_STEPS)
            if args.full
            else list(DEFAULT_PIPELINE_STEPS)
        )

    result = plan_and_execute(goal=goal, steps=steps, auto=args.auto, concurrent=args.concurrent)
    sys.exit(0 if result["all_passed"] else 1)


if __name__ == "__main__":
    main()
