"""
Tests for MarkdownProcessor.
"""

from __future__ import annotations

from processor import MarkdownProcessor  # type: ignore


def test_heading_rendering() -> None:
    """Headings are rendered as h1-h6 tags."""
    processor = MarkdownProcessor()
    result = processor.handle_task({"text": "# Hello World"})

    assert result["status"] == "SUCCESS"
    assert "<h1>Hello World</h1>" in result["html"]


def test_bold_rendering() -> None:
    """Bold text is rendered as strong tags."""
    processor = MarkdownProcessor()
    result = processor.handle_task({"text": "This is **bold** text"})

    assert result["status"] == "SUCCESS"
    assert "<strong>bold</strong>" in result["html"]


def test_code_block_rendering() -> None:
    """Code blocks are rendered with language class."""
    processor = MarkdownProcessor()
    result = processor.handle_task({"text": "```python\nprint('hi')\n```"})

    assert result["status"] == "SUCCESS"
    assert "<pre><code" in result["html"]
    assert "language-python" in result["html"]


def test_inline_code() -> None:
    """Inline code is rendered as code tags."""
    processor = MarkdownProcessor()
    result = processor.handle_task({"text": "Use `print()` to output"})

    assert result["status"] == "SUCCESS"
    assert "<code>print()</code>" in result["html"]


def test_link_rendering() -> None:
    """Links are rendered as anchor tags."""
    processor = MarkdownProcessor()
    result = processor.handle_task({"text": "[B-OS](https://bos.example.com)"})

    assert result["status"] == "SUCCESS"
    assert '<a href="https://bos.example.com">B-OS</a>' in result["html"]


def test_stats_computed() -> None:
    """Stats are included in successful result."""
    processor = MarkdownProcessor()
    result = processor.handle_task({"text": "# Hello\n\nSome **bold** text."})

    assert result["status"] == "SUCCESS"
    assert "stats" in result
    assert result["stats"]["headings"] == 1
    assert result["stats"]["words"] >= 3


def test_empty_text_fails() -> None:
    """Empty text returns FAILED status."""
    processor = MarkdownProcessor()
    result = processor.handle_task({"text": ""})

    assert result["status"] == "FAILED"
    assert "error" in result


def test_missing_text_fails() -> None:
    """Missing text key returns FAILED."""
    processor = MarkdownProcessor()
    result = processor.handle_task({})

    assert result["status"] == "FAILED"


def test_lifecycle_methods_exist() -> None:
    """Plugin has required lifecycle methods."""
    processor = MarkdownProcessor()
    assert hasattr(processor, "on_activate")
    assert hasattr(processor, "on_deactivate")
    assert hasattr(processor, "handle_task")
