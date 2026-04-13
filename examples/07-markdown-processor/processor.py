"""
Markdown Processor - Core processing engine.
"""

from __future__ import annotations

import html
import re
from typing import Any


class MarkdownProcessor:
    """Process markdown text into HTML output."""

    extension_id = "markdown-processor"
    extension_version = "1.0.0"
    extension_tags = ["markdown", "rendering", "syntax-highlighting"]
    extension_author = "@Prime"
    extension_description = "Process and render markdown with syntax highlighting"

    def handle_task(self, task: dict[str, Any]) -> dict[str, Any]:
        """
        Handle a markdown processing task.

        Args:
            task: dict with keys:
                - text (str): markdown text to process
                - options (dict, optional): processing options

        Returns:
            dict with keys:
                - status: "SUCCESS" or "FAILED"
                - html: rendered HTML string
                - stats: dict with processing statistics
        """
        text = task.get("text", "")
        options = task.get("options", {})

        if not text:
            return {"status": "FAILED", "error": "No text provided"}

        try:
            html_output = self._render(text, options)
            stats = self._compute_stats(text)

            return {
                "status": "SUCCESS",
                "html": html_output,
                "stats": stats,
            }
        except (ValueError, TypeError, RuntimeError) as e:
            return {"status": "FAILED", "error": str(e)}

    def _render(self, text: str, options: dict[str, Any]) -> str:
        del options  # reserved for future options (e.g., extensions)
        """Render markdown to HTML."""
        # Escape HTML first
        text = html.escape(text, quote=False)

        # Code blocks (must be before other processing)
        text = self._render_code_blocks(text)

        # Inline code
        text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)

        # Headings
        for level in range(6, 0, -1):
            hashes = "#" * level
            text = re.sub(
                rf"^{hashes}\s+(.+)$", rf"<h{level}>\1</h{level}>", text, flags=re.MULTILINE
            )

        # Bold and italic
        text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
        text = re.sub(r"\*(.+?)\*", r"<em>\1</em>", text)

        # Links
        text = re.sub(
            r'\[([^\]]+)\]\(([^)]+)\)', r'<a href="\2">\1</a>', text
        )

        # Blockquotes
        text = re.sub(
            r"^&gt;\s+(.+)$", r"<blockquote>\1</blockquote>", text, flags=re.MULTILINE
        )

        # Horizontal rule
        text = re.sub(r"^---+$", "<hr>", text, flags=re.MULTILINE)

        # Unordered lists
        text = re.sub(
            r"^[-*+]\s+(.+)$", r"<li>\1</li>", text, flags=re.MULTILINE
        )
        text = re.sub(r"(<li>.*</li>\n?)+", r"<ul>\g<0></ul>", text)

        # Ordered lists
        text = re.sub(
            r"^\d+\.\s+(.+)$", r"<li>\1</li>", text, flags=re.MULTILINE
        )

        # Paragraphs
        lines = text.split("\n\n")
        paragraphs = []
        for para in lines:
            para = para.strip()
            if para and not para.startswith("<"):
                paragraphs.append(f"<p>{para}</p>")
            elif para:
                paragraphs.append(para)

        return "\n".join(paragraphs)

    def _render_code_blocks(self, text: str) -> str:
        """Render fenced code blocks with optional language tag."""
        pattern = r"```(\w*)\n(.*?)```"

        def replacer(match: re.Match) -> str:
            lang = match.group(1) or "text"
            code = match.group(2).rstrip()
            return (
                f'<pre><code class="language-{html.escape(lang)}">'
                f"{html.escape(code)}</code></pre>"
            )

        return re.sub(pattern, replacer, text, flags=re.DOTALL)

    def _compute_stats(self, text: str) -> dict[str, int]:
        """Compute statistics about the markdown text."""
        return {
            "chars": len(text),
            "words": len(text.split()),
            "lines": text.count("\n") + 1,
            "headings": len(re.findall(r"^#+\s+", text, re.MULTILINE)),
            "code_blocks": len(re.findall(r"```", text)),
            "links": len(re.findall(r"\[([^\]]+)\]\(([^)]+)\)", text)),
        }

    # Lifecycle methods (required by BosPlugin contract)
    def on_activate(self) -> None:
        """Called when plugin is activated."""
        pass

    def on_deactivate(self) -> None:
        """Called when plugin is deactivated."""
        pass
