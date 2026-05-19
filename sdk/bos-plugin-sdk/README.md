---
Type: Document
Status: ACTIVE
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
# B-OS Plugin SDK

The official SDK for developing plugins for SharedBrain B-OS.

## Quick Start

### Installation

```bash
pip install bos-plugin-sdk
```

### Create a New Plugin

```bash
bos-plugin init my-awesome-plugin
cd my-awesome-plugin
bos-plugin dev
```

### Plugin Structure

```
my-awesome-plugin/
├── plugin.yaml          # Plugin manifest
├── __init__.py          # Plugin code
├── tests/              # Unit tests
└── README.md           # Documentation
```

### Example Plugin

```python
from bos_plugin_sdk import BosPlugin, plugin_context

class MyAwesomePlugin(BosPlugin):
    plugin_id = "my-awesome-plugin"
    plugin_version = "1.0.0"
    plugin_description = "Does awesome things"

    def execute(self, **kwargs):
        # Your plugin logic here
        return {"status": "success", "result": "awesome!"}
```

## Features

- **CLI Tools**: Scaffolding, testing, and packaging
- **Type Hints**: Full IDE support with type annotations
- **Testing Framework**: Built-in testing utilities
- **Local Development**: Run and test plugins locally
- **Packaging**: Create `.bosplug` packages for distribution

## Documentation

Full documentation: [https://docs.sharedbrain.io/plugins](https://docs.sharedbrain.io/plugins)

## Contributing

Contributions welcome! Please read our contributing guidelines.

## License

MIT License - see LICENSE file for details.
