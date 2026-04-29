# ---
# domain: workflows
# layer: tool
# status: active
# ---
"""First Principles reasoning engine — decompose problems to fundamentals.

Concept: Instead of reasoning by analogy ("X is like Y, so do Z"),
reason from first principles ("What is X fundamentally? What are its
atomic components? What constraints are truly unchangeable?").
"""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = str(PROJECT_ROOT / "data" / "db" / "organs" / "memory" / "fact_graph.db")


# ── LLM-backed first principles (try LMStudio, fallback deterministic) ──

def _call_llm(prompt: str) -> str | None:
    try:
        import httpx
        payload = {
            "model": "qwen/qwen3.6-27b",
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.5,
            "max_tokens": 2048,
            "reasoning_effort": "none",
        }
        resp = httpx.post(
            "http://localhost:1234/v1/chat/completions",
            json=payload,
            timeout=60.0,
        )
        if resp.status_code == 200:
            return resp.json()["choices"][0]["message"]["content"]
    except (ImportError, OSError, RuntimeError, ValueError, TimeoutError):
        pass
    return None


def decompose(topic: str) -> dict[str, Any]:
    """Break a topic into its first principles.

    Returns:
        dict with: topic, fundamental_truths, constraints, assumptions,
                   rebuild_from_scratch, method
    """
    prompt = f"""你是一位第一性原理思维专家。请分析以下主题：

主题：{topic}

请按以下JSON格式回复：
{{
  "fundamental_truths": ["不可再分解的基本事实1", "基本事实2", ...],
  "constraints": ["物理/逻辑上不可突破的约束1", "约束2", ...],
  "assumptions": ["当前隐含假设1", "假设2", ...],
  "rebuild_from_scratch": "如果从零开始重新构建你会怎么做？"
}}"""

    # Try LLM
    content = _call_llm(prompt)
    if content:
        import re
        m = re.search(r"\{.*\}", content, re.DOTALL)
        if m:
            try:
                result = json.loads(m.group())
                result["topic"] = topic
                result["method"] = "llm_first_principles"
                return result
            except json.JSONDecodeError:
                pass

    # Deterministic fallback
    truths, constraints, assumptions = _deterministic_analyze(topic)

    return {
        "topic": topic,
        "fundamental_truths": truths,
        "constraints": constraints,
        "assumptions": assumptions,
        "rebuild_from_scratch": f"从FactGraph知识库和基本约束重新构建{topic}的解决方案",
        "method": "deterministic",
    }


def _deterministic_analyze(topic: str) -> tuple[list[str], list[str], list[str]]:
    """Fallback: use FactGraph to find fundamental relationships."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    truths: list[str] = []
    constraints: list[str] = []
    assumptions: list[str] = []

    try:
        rows = conn.execute(
            "SELECT sub, pred, obj FROM fact_triples WHERE sub LIKE ? OR obj LIKE ? LIMIT 10",
            (f"%{topic}%", f"%{topic}%"),
        ).fetchall()
        for r in rows:
            truths.append(f"{r['sub']} — {r['pred']} → {r['obj']}")

        if not truths:
            truths = [f"缺乏{topic}的直接数据，需要更多信息", f"{topic}是一个需要分析的复杂主题"]
        constraints = ["必须基于可验证数据", "不能产生自相矛盾的结论"]
        assumptions = ["当前知识库可能不完整", "需要更多数据源交叉验证"]
    finally:
        conn.close()

    return truths, constraints, assumptions


def run_first_principles(goal: str, auto: bool = True) -> bool:
    """STEPS entry point — analyze goal from first principles."""
    print("  ▶ [第一性原理分析]")
    result = decompose(goal)
    print(f"    Method: {result['method']}")
    print(f"    Fundamental truths: {len(result['fundamental_truths'])}")
    for t in result["fundamental_truths"][:3]:
        print(f"      • {t[:80]}")
    if result.get("rebuild_from_scratch"):
        print(f"    Rebuild: {result['rebuild_from_scratch'][:120]}...")
    return True


def format_result(result: dict[str, Any]) -> str:
    lines = [
        f"# 第一性原理分析: {result['topic']}",
        f"**Method:** {result.get('method', 'unknown')}",
        "",
        "## 基本真理",
    ]
    for i, t in enumerate(result.get("fundamental_truths", []), 1):
        lines.append(f"{i}. {t}")
    lines.append("")
    lines.append("## 不可突破的约束")
    for i, c in enumerate(result.get("constraints", []), 1):
        lines.append(f"{i}. {c}")
    lines.append("")
    lines.append("## 当前假设")
    for i, a in enumerate(result.get("assumptions", []), 1):
        lines.append(f"{i}. {a}")
    if result.get("rebuild_from_scratch"):
        lines.append("")
        lines.append(f"## 从零重建\n{result['rebuild_from_scratch']}")
    return "\n".join(lines)
