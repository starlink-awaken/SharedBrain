"""
Markdown Processor Plugin

Processes and renders markdown content with syntax highlighting.
Supports common markdown features: headings, lists, code blocks, tables.
"""

from __future__ import annotations

__version__ = "1.0.0"
__author__ = "@Prime"

from processor import MarkdownProcessor  # type: ignore

# Plugin entry point
PLUGIN_CLASS = MarkdownProcessor
