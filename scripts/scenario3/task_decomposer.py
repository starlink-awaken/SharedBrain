#!/usr/bin/env python3
"""任务拆解器 — 将复杂问题拆解为 P0/P1/P2 阶段的任务 DAG。

复用 VisionParser 的 few-shot 模式，但独立实现避免 CognitiveBus 依赖。
"""
from __future__ import annotations

import json
import re
import uuid
from dataclasses import dataclass, field

# 尝试 LLM path
HAS_LLM = False
try:
    from organs.D_Execution.organs.llm.provider import LLMRequest
    from organs.D_Execution.organs.llm.provider_factory import LLMProviderFactory
    HAS_LLM = True
except ImportError:
    pass


@dataclass
class DecomposedTask:
    task_id: str
    description: str
    phase: str  # P0=规划, P1=执行, P2=验证
    dependencies: list[str] = field(default_factory=list)
    capability_hint: str = "general.task.*"


@dataclass
class DecompositionResult:
    original_question: str
    tasks: list[DecomposedTask]
    method: str = "deterministic"


FEW_SHOT_PROMPT = """You are a senior task-decomposition specialist.

Given a complex question, decompose it into atomic tasks organized in three phases:
- P0 (Planning/Design): Research, analysis, data gathering
- P1 (Execution): Implementation, processing, generation
- P2 (Verification): Validation, testing, review

Return ONLY a valid JSON array. Each element:
  "description": concise task description
  "capability_hint": one of "analysis.research.*", "knowledge.documentation.*",
                      "code.generation.*", "data.modeling.*", "general.task.*"
  "phase": "P0" | "P1" | "P2"
  "dependencies": list of zero-based indices this task depends on

Example: "How have my learning interests evolved this year?"
[
  {{"description": "查询FactGraph中今年的学习记录", "capability_hint": "analysis.research.*", "phase": "P0", "dependencies": []}},
  {{"description": "分析学习主题迁徙模式和频率变化", "capability_hint": "analysis.research.*", "phase": "P1", "dependencies": [0]}},
  {{"description": "生成结构化洞察报告", "capability_hint": "knowledge.documentation.*", "phase": "P2", "dependencies": [1]}}
]

Question: {question}
Return ONLY the JSON array."""


_KEYWORD_MAP: list[tuple[list[str], str]] = [
    (["分析", "趋势", "模式", "变迁", "比较", "对比"], "analysis.research.*"),
    (["查询", "检索", "查找", "搜索", "回忆"], "analysis.research.*"),
    (["总结", "报告", "文档", "记录", "笔记"], "knowledge.documentation.*"),
    (["生成", "创建", "编写", "构建", "实现"], "code.generation.*"),
    (["关系", "链接", "关联", "图谱", "连接"], "data.modeling.*"),
    (["验证", "检查", "确认", "测试"], "general.task.*"),
]


def _infer_capability(text: str) -> str:
    text_lower = text.lower()
    for keywords, cap in _KEYWORD_MAP:
        if any(kw in text_lower for kw in keywords):
            return cap
    return "general.task.*"


def _split_by_phase(question: str) -> list[str]:
    """基于规则的自然任务拆解 — 按 NLP 意图分割。"""
    patterns = [
        (r"分析(.+?)并(总结|生成|给出)", ["分析{0}", "总结{0}"]),
        (r"查询(.+?)然后(分析|比较)", ["查询{0}", "分析{0}"]),
        (r"比较(.+?)和(.+?)的(差异|关系|区别)", ["分析{0}", "分析{1}", "比较{0}和{1}"]),
    ]

    for pattern, template_parts in patterns:
        match = re.search(pattern, question)
        if match:
            tasks = []
            for part in template_parts:
                filled = part.format(*match.groups())
                if filled not in tasks:
                    tasks.append(filled)
            if tasks:
                return tasks

    # 默认拆解
    return [
        f"收集与「{question}」相关的现有知识",
        f"分析{question}的核心影响因素",
        "提取关键洞察并识别知识缺口",
        "生成结构化报告并更新知识图谱",
    ]


def _deterministic_decompose(question: str) -> DecompositionResult:
    task_texts = _split_by_phase(question)
    total = len(task_texts)
    tasks = []

    for i, text in enumerate(task_texts):
        fraction = i / max(total - 1, 1)
        if fraction < 0.25:
            phase = "P0"
        elif fraction > 0.75:
            phase = "P2"
        else:
            phase = "P1"

        dep_ids: list[str] = []
        if i > 0:
            dep_ids.append(tasks[i - 1].task_id)

        tasks.append(DecomposedTask(
            task_id=f"T-{uuid.uuid4().hex[:8].upper()}",
            description=text,
            phase=phase,
            dependencies=dep_ids,
            capability_hint=_infer_capability(text),
        ))

    return DecompositionResult(
        original_question=question, tasks=tasks, method="deterministic",
    )


def _llm_decompose(question: str) -> DecompositionResult | None:
    if not HAS_LLM:
        return None
    try:
        prompt = FEW_SHOT_PROMPT.format(question=question)
        factory = LLMProviderFactory()
        request = LLMRequest(prompt=prompt, temperature=0.3)
        response = factory.generate_resilient(request)

        json_match = re.search(r"\[.*?\]", response.content, re.DOTALL)
        if json_match:
            raw_tasks = json.loads(json_match.group())
            tasks = []
            id_map: dict[int, str] = {}
            for i, rt in enumerate(raw_tasks):
                tid = f"T-{uuid.uuid4().hex[:8].upper()}"
                id_map[i] = tid
                dep_ids = [id_map[d] for d in rt.get("dependencies", []) if d in id_map]
                tasks.append(DecomposedTask(
                    task_id=tid,
                    description=str(rt.get("description", "")),
                    phase=str(rt.get("phase", "P1")),
                    dependencies=dep_ids,
                    capability_hint=str(rt.get("capability_hint", "general.task.*")),
                ))
            if tasks:
                return DecompositionResult(
                    original_question=question, tasks=tasks, method="llm",
                )
    except (AttributeError, ImportError, json.JSONDecodeError, RuntimeError, TypeError, ValueError):
        pass
    return None


def decompose(question: str) -> DecompositionResult:
    result = _llm_decompose(question)
    if result:
        return result
    return _deterministic_decompose(question)


def format_decomposition(result: DecompositionResult) -> str:
    lines = [
        "# 任务拆解结果",
        "",
        f"**问题:** {result.original_question}",
        f"**方法:** {result.method}",
        f"**任务数:** {len(result.tasks)}",
        "",
        "## 任务 DAG",
        "",
        "| 任务 | 阶段 | 描述 | 依赖 | 能力 |",
        "|------|------|------|------|------|",
    ]
    for t in result.tasks:
        deps = ", ".join(t.dependencies) if t.dependencies else "—"
        lines.append(f"| {t.task_id} | {t.phase} | {t.description} | {deps} | {t.capability_hint} |")

    return "\n".join(lines)


def main() -> None:
    import sys
    question = sys.argv[1] if len(sys.argv) > 1 else "分析我对编程语言的学习模式"
    result = decompose(question)
    print(format_decomposition(result))


if __name__ == "__main__":
    main()
