# ---
# domain: workflows
# layer: tool
# status: active
# ---
"""Markdown 笔记解析器 — 将 Markdown 笔记解析为JSON-LD格式。"""
from __future__ import annotations

import json
import re
import uuid
from pathlib import Path
from typing import Any

CODE_BLOCK_PATTERN = re.compile(r"```(\w*)\n(.*?)```", re.DOTALL)


def parse_markdown(content: str, source_file: str = "") -> list[dict[str, Any]]:
    """解析 Markdown 内容，提取结构化知识点。"""
    facts: list[dict[str, Any]] = []
    lines = content.split("\n")
    current_topic = ""
    current_subtopic = ""

    i = 0
    while i < len(lines):
        line = lines[i]

        # 检测代码块
        if line.startswith("```"):
            code_lang = line[3:].strip() or "unknown"
            code_lines: list[str] = []
            i += 1
            while i < len(lines) and not lines[i].startswith("```"):
                code_lines.append(lines[i])
                i += 1
            code_content = "\n".join(code_lines).strip()
            if code_content:
                fact_id = str(uuid.uuid4())
                facts.append({
                    "id": fact_id,
                    "@type": "CodeSnippet",
                    "topic": current_topic or "General",
                    "pred": "contains_code",
                    "content": code_content,
                    "metadata": {
                        "source": source_file or "notes",
                        "language": code_lang,
                        "context": current_subtopic or "",
                    },
                })
            i += 1  # skip closing ```
            continue

        # H1: 主主题
        h1_match = re.match(r"^#\s+(.+)$", line)
        if h1_match:
            current_topic = h1_match.group(1).strip()
            current_subtopic = ""
            fact_id = str(uuid.uuid4())
            facts.append({
                "id": fact_id,
                "@type": "Topic",
                "topic": current_topic,
                "pred": "is_topic",
                "content": current_topic,
                "metadata": {"source": source_file or "notes", "level": "h1"},
            })
            i += 1
            continue

        # H2: 子主题
        h2_match = re.match(r"^##\s+(.+)$", line)
        if h2_match:
            current_subtopic = h2_match.group(1).strip()
            fact_id = str(uuid.uuid4())
            facts.append({
                "id": fact_id,
                "@type": "SubTopic",
                "topic": current_topic,
                "pred": "has_subtopic",
                "content": current_subtopic,
                "metadata": {"source": source_file or "notes", "level": "h2"},
            })
            i += 1
            continue

        # 列表项: 知识点
        list_match = re.match(r"^[\s]*[-*]\s+(.+)$", line)
        if list_match and current_topic:
            item = list_match.group(1).strip()
            fact_id = str(uuid.uuid4())
            facts.append({
                "id": fact_id,
                "@type": "KnowledgePoint",
                "topic": current_topic,
                "pred": "has_knowledge",
                "content": item,
                "metadata": {
                    "source": source_file or "notes",
                    "subtopic": current_subtopic,
                },
            })

        i += 1

    return facts


def parse_file(input_path: str | Path) -> list[dict[str, Any]]:
    """解析 Markdown 文件。"""
    path = Path(input_path)
    if not path.exists():
        raise FileNotFoundError(f"文件不存在: {input_path}")

    content = path.read_text(encoding="utf-8")
    return parse_markdown(content, source_file=str(path))


def to_jsonld(facts: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "@context": "https://sharedbrain.local/kg/personal/v1",
        "source": "markdown_notes",
        "facts": facts,
    }


if __name__ == "__main__":
    import sys
    input_file = sys.argv[1] if len(sys.argv) > 1 else "data/personal_ingest/sample_notes.md"
    output_file = sys.argv[2] if len(sys.argv) > 2 else "data/personal_ingest/notes_parsed.jsonld"

    facts = parse_file(input_file)
    jsonld = to_jsonld(facts)
    Path(output_file).parent.mkdir(parents=True, exist_ok=True)
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(jsonld, f, ensure_ascii=False, indent=2)

    print(f"解析完成: {len(facts)} 个知识点 → {output_file}")
