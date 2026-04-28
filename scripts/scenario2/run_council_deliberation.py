"""Council 多智能体审议 — @Sage/@Devil/@Builder 辩论解决冲突。"""
from __future__ import annotations

import asyncio
import json
import sqlite3
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = str(PROJECT_ROOT / "data" / "db" / "organs" / "memory" / "fact_graph.db")
REPORT_DIR = PROJECT_ROOT / "data" / "scenario2"


async def run_llm_council(conflict: dict) -> dict[str, Any]:
    """通过 LLMProviderFactory 运行三角色辩论。"""
    from organs.D_Execution.organs.llm.provider import LLMRequest
    from organs.D_Execution.organs.llm.provider_factory import LLMProviderFactory

    sub = conflict["sub"]
    pred = conflict["pred"]
    facts = conflict["facts"]

    prompt_lines = [
        f"冲突检测: 实体 '{sub}' 在谓词 '{pred}' 上有 {len(facts)} 个不同断言。",
        "",
    ]
    for i, f in enumerate(facts, 1):
        prompt_lines.append(f"  断言 {i}: \"{f['obj']}\" (来源: {f['source']}, 置信度: {f['confidence']})")
    prompt_lines.extend([
        "",
        "@Builder (MVP/Execution): 提供最优的方案。说明每项适用的权重。",
        "@Devil (Critical/Risk): 质疑最不可靠的来源。指出被忽略的风险。",
        "@Sage (Strategic/Essence): 从全局视角给出融合建议。找出本质矛盾。",
        "",
        "请以JSON格式回复，包含 resolution(决议描述), weights(每个断言的权重0-1), rationale(推理过程)。",
    ])

    prompt = "\n".join(prompt_lines)
    factory = LLMProviderFactory()
    request = LLMRequest(prompt=prompt, temperature=0.7)
    response = factory.generate_resilient(request)
    content = response.content

    # 尝试从回复中提取 JSON
    import re
    json_match = re.search(r"\{.*\}", content, re.DOTALL)
    if json_match:
        try:
            result = json.loads(json_match.group())
            return {
                "sub": sub,
                "pred": pred,
                "method": "llm_council",
                "resolution": result.get("resolution", content[:300]),
                "weights": result.get("weights", {}),
                "rationale": result.get("rationale", ""),
            }
        except json.JSONDecodeError:
            pass

    return {
        "sub": sub, "pred": pred, "method": "llm_council",
        "resolution": content[:300], "weights": {}, "rationale": content[:200],
    }


def run_deterministic_council(conflict: dict) -> dict[str, Any]:
    """确定性规则裁决 — 基于置信度的 fallback。"""
    facts = conflict["facts"]
    total_confidence = sum(f.get("confidence", 0.5) for f in facts)

    weights: dict[str, float] = {}
    for i, f in enumerate(facts):
        label = f"断言{i+1}"
        weights[label] = round(f.get("confidence", 0.5) / total_confidence, 3)

    best = max(facts, key=lambda x: x.get("confidence", 0))

    confidence_details = ", ".join(
        f'{f["source"]}={f["confidence"]}' for f in facts
    )
    return {
        "sub": conflict["sub"], "pred": conflict["pred"],
        "method": "deterministic_fallback",
        "resolution": f"基于置信度加权: 最高权重断言为「{best['obj'][:50]}」(来源: {best['source']})",
        "weights": weights,
        "rationale": f"置信度: {confidence_details}。最高置信度来源优先。",
    }


async def deliberate_conflicts(conflicts: list[dict]) -> list[dict[str, Any]]:
    results = []
    for conflict in conflicts:
        print(f"\n\U0001f4cb 审议冲突: {conflict['sub']} — {conflict['pred']}")
        try:
            result = await run_llm_council(conflict)
            print("  ✅ LLM Council 完成")
        except (AttributeError, ImportError, OSError, RuntimeError, TypeError, ValueError) as exc:
            print(f"  ⚠️  LLM 不可用，回退到确定性裁决: {exc}")
            result = run_deterministic_council(conflict)
            print("  ✅ 确定性裁决完成")
        results.append(result)
    return results


def generate_report(results: list[dict[str, Any]]) -> str:
    timestamp = datetime.now(UTC).isoformat()
    lines = [
        "# @Council 审议报告: 个人知识冲突",
        "",
        f"**时间:** {timestamp}",
        f"**决议数:** {len(results)}",
        "",
        "---",
        "",
    ]

    for i, r in enumerate(results, 1):
        lines.extend([
            f"## 决议 {i}: {r['sub']} — {r['pred']}",
            "",
            f"**方法:** {r['method']}",
            f"**决议:** {r['resolution']}",
            "",
            "**权重分配:**",
        ])
        for label, weight in r.get("weights", {}).items():
            lines.append(f"- {label}: **{weight}**")
        lines.append("")
        if r.get("rationale"):
            lines.append(f"**推理过程:** {r['rationale']}")
        lines.append("")
        lines.append("---")
        lines.append("")

    return "\n".join(lines)


async def main() -> None:
    import sys as _sys
    _sys.path.insert(0, str(PROJECT_ROOT))

    from scripts.scenario2.detect_conflicts import get_conflict_via_definitions

    mode = _sys.argv[1] if len(_sys.argv) > 1 else "scenario"

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    if mode == "scenario":
        conflicts = get_conflict_via_definitions(conn)
    else:
        from scripts.scenario2.detect_conflicts import get_all_conflicts
        conflicts = get_all_conflicts(conn)

    conn.close()

    if not conflicts:
        print("✅ 无冲突需要审议。")
        return

    print(f"发现 {len(conflicts)} 个冲突，开始审议...")
    results = await deliberate_conflicts(conflicts)
    report = generate_report(results)

    report_path = REPORT_DIR / "council_deliberation_report.md"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(report, encoding="utf-8")
    print(f"\n\U0001f4c4 审议报告已保存: {report_path}")


if __name__ == "__main__":
    asyncio.run(main())
