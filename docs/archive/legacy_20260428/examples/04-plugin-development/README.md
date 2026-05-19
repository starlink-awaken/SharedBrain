# Plugin Development Examples

Examples for developing SharedBrain B-OS plugins.

## Examples

| File | Description | Difficulty |
|------|-------------|------------|
| `my_first_plugin.py` | Minimal plugin template | ⭐ |
| `organ_plugin.py` | Full organ implementation | ⭐⭐⭐ |
| `cli_plugin.py` | CLI command extension | ⭐⭐ |
| `api_plugin.py` | API endpoint extension | ⭐⭐⭐ |

## Plugin Architecture

```
my_plugin/
├── plugin.yaml          # Plugin manifest
├── __init__.py
├── organ.py            # Main organ implementation
├── commands.py         # CLI commands
└── tests/              # Tests
```

## Documentation

- [Extension Development Guide](../../../../02-developers/04-plugin-dev/extension-dev.md)
- [Plugin Migration Guide](../../../../02-developers/04-plugin-dev/plugin-migration.md)

## Getting Started

1. Copy `my_first_plugin.py` as starting point
2. Modify organ name and functionality
3. Test with `./bin/bos plugin load my_plugin.py`
4. Submit to extension market (optional)
