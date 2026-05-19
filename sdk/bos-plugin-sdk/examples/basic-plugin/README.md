---
Type: Document
Status: ACTIVE
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
# Basic Plugin Example

A minimal B-OS plugin demonstrating the basic structure.

## What it does

This is a "Hello World" style plugin that returns a greeting message.

## Structure

```
basic-plugin/
├── plugin.yaml    # Plugin manifest
├── __init__.py    # Plugin implementation
├── tests/         # Unit tests
└── README.md      # This file
```

## Usage

```python
from basic_plugin import BasicPlugin

plugin = BasicPlugin()
result = plugin.execute(name="World")
# Returns: {"status": "success", "message": "Hello, World!"}
```

## Key Concepts

1. **Plugin Manifest** (`plugin.yaml`): Metadata about the plugin
2. **Plugin Class**: Extends `BosPlugin` base class
3. **execute()**: Main plugin functionality
4. **Tests**: Unit tests in `tests/` directory

## Next Steps

- Explore the advanced plugin example for more features
- Read the plugin development documentation
- Try creating your own plugin with `bos-plugin init`
