from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Ui Cli ≡ Test
# 内涵 ≝ {Test, Ui, Cli}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestUiCli)}
# 功能 ⊢ {Test_Ui, Ui_Cli, Cli_Init}
# =============================================================================

# ---
# domain: D-KnowledgeIntegration
# layer: unit test
# status: active
# ---
"""
Unit tests for the Knowledge Integration CLI.
"""


import argparse
from pathlib import Path
from types import SimpleNamespace

from organs.D_KnowledgeIntegration.ui import cli as knowledge_cli


def test_build_parser_exposes_expected_commands(tmp_path: Path) -> None:
    parser = knowledge_cli.build_parser()

    init_args = parser.parse_args(["--knowledge-dir", str(tmp_path), "init"])
    assert init_args.command == "init"
    assert init_args.knowledge_dir == str(tmp_path)

    search_args = parser.parse_args(
        ["--knowledge-dir", str(tmp_path), "search", "multi-agent"]
    )
    assert search_args.command == "search"
    assert search_args.query == "multi-agent"


def test_cmd_init_creates_knowledge_layout(tmp_path: Path, capsys) -> None:
    knowledge_cli.main(["--knowledge-dir", str(tmp_path), "init"])

    assert (tmp_path / "zhihu").is_dir()
    assert (tmp_path / "wechat").is_dir()
    assert (tmp_path / "github").is_dir()
    assert (tmp_path / "_meta" / "index.json").exists()
    assert (tmp_path / "_meta" / "stats.json").exists()

    output = capsys.readouterr().out
    assert "知识库初始化完成" in output


def test_cmd_add_and_search_delegate_to_services(tmp_path: Path, monkeypatch, capsys) -> None:
    article_path = tmp_path / "sample.md"
    article_path.write_text("Hello knowledge", encoding="utf-8")

    saved_calls: list[dict[str, object]] = []
    searched_queries: list[tuple[str, int, str]] = []

    class FakeStorageService:
        def __init__(self, knowledge_dir: str) -> None:
            self.knowledge_dir = knowledge_dir

        def save_article(self, **kwargs):  # noqa: ANN003
            saved_calls.append(kwargs)
            return str(article_path)

    class FakeSearchService:
        def __init__(self, knowledge_dir: str) -> None:
            self.knowledge_dir = knowledge_dir

        def search(self, query: str, top_k: int, search_type: str) -> list[dict]:
            searched_queries.append((query, top_k, search_type))
            return [
                {
                    "path": "docs/docs/knowledge/zhihu/agent/sample.md",
                    "score": 0.95,
                    "metadata": {"title": "Sample", "tags": ["agent", "cli"]},
                }
            ]

    monkeypatch.setattr(knowledge_cli, "_get_storage_service_class", lambda: FakeStorageService)
    monkeypatch.setattr(knowledge_cli, "_get_search_service_class", lambda: FakeSearchService)

    add_args = SimpleNamespace(
        knowledge_dir=str(tmp_path),
        file=str(article_path),
        title="Agent 框架",
        source="https://example.com/article",
        source_type="zhihu",
        category="agent",
        tags="agent,cli",
        author="Alice",
    )
    knowledge_cli.cmd_add(add_args)
    add_output = capsys.readouterr().out
    assert "文章已保存" in add_output
    assert saved_calls
    assert saved_calls[0]["title"] == "Agent 框架"
    assert saved_calls[0]["tags"] == ["agent", "cli"]

    search_args = argparse.Namespace(
        knowledge_dir=str(tmp_path),
        query="agent",
        top_k=3,
        method="hybrid",
    )
    knowledge_cli.cmd_search(search_args)
    search_output = capsys.readouterr().out
    assert "找到 1 个结果" in search_output
    assert "Sample" in search_output
    assert searched_queries == [("agent", 3, "hybrid")]
