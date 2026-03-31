# Markdown Processor

A B-OS plugin that processes and renders markdown content into HTML with syntax highlighting.

## Features

- Renders headings (H1-H6)
- Bold and italic text
- Code blocks with language detection
- Inline code
- Links
- Blockquotes
- Lists (ordered and unordered)
- Statistics about processed content

## Usage

```python
from processor import MarkdownProcessor

processor = MarkdownProcessor()
result = processor.handle_task({
    "text": "# Hello\n\nThis is **markdown** text.",
    "options": {}
})

print(result["html"])  # Rendered HTML
print(result["stats"]) # Processing statistics
```

## Lifecycle

- `on_activate()`: Initialize processor
- `handle_task(task)`: Process markdown task
- `on_deactivate()`: Cleanup resources
