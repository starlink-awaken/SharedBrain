---
Type: Document
Status: ACTIVE
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
# B-OS Plugin SDK API Reference

Complete API reference for the B-OS Plugin SDK.

## Table of Contents

- [BosPlugin](#bosplugin)
- [PluginContext](#plugincontext)
- [Exceptions](#exceptions)

---

## BosPlugin

Base class for all B-OS plugins.

```python
from bos_plugin_sdk import BosPlugin
```

### Class Attributes

| Attribute | Type | Default | Description |
|-----------|------|---------|-------------|
| `plugin_id` | `str` | `""` | Unique plugin identifier (kebab-case) |
| `plugin_version` | `str` | `"1.0.0"` | Semantic version string |
| `plugin_name` | `str` | `""` | Human-readable name |
| `plugin_description` | `str` | `""` | Short description |
| `plugin_author` | `str` | `""` | Author name or contact |
| `plugin_tags` | `list[str]` | `[]` | Categorization tags |
| `plugin_capabilities` | `list[str]` | `[]` | Provided capabilities |

### Constructor

```python
BosPlugin(context: PluginContext | None = None)
```

**Parameters:**
- `context` - Optional execution context (injected by B-OS)

### Methods

#### execute

```python
@abstractmethod
def execute(self, **kwargs: Any) -> dict[str, Any]
```

Execute the plugin's primary functionality. **Must be implemented** by all plugins.

**Parameters:**
- `**kwargs` - Plugin-specific parameters

**Returns:**
- Dictionary containing execution results

**Example:**
```python
def execute(self, action: str, **kwargs) -> dict[str, Any]:
    if action == "greet":
        name = kwargs.get("name", "World")
        return {"status": "success", "message": f"Hello, {name}!"}
    return {"status": "error", "error": "Unknown action"}
```

#### configure

```python
def configure(self, config: dict[str, Any]) -> None
```

Configure the plugin with runtime settings.

**Parameters:**
- `config` - Configuration dictionary

**Example:**
```python
def configure(self, config: dict[str, Any]) -> None:
    self.api_key = config.get("api_key")
    self.timeout = config.get("timeout", 30)
```

#### validate

```python
def validate(self, **kwargs: Any) -> bool
```

Validate plugin inputs before execution.

**Parameters:**
- `**kwargs` - Inputs to validate

**Returns:**
- `True` if inputs are valid, `False` otherwise

**Example:**
```python
def validate(self, action: str, **kwargs) -> bool:
    if action == "send":
        return "message" in kwargs
    return True
```

#### health_check

```python
def health_check(self) -> dict[str, Any]
```

Return plugin health status.

**Returns:**
- Health status dictionary

**Default Response:**
```python
{
    "status": "healthy",
    "plugin_id": self.plugin_id,
    "version": self.plugin_version,
}
```

**Custom Example:**
```python
def health_check(self) -> dict[str, Any]:
    health = super().health_check()
    try:
        self._test_connection()
        health["api"] = "connected"
    except Exception as e:
        health["status"] = "degraded"
        health["api"] = f"error: {e}"
    return health
```

#### get_metadata

```python
def get_metadata(self) -> dict[str, Any]
```

Return plugin metadata.

**Returns:**
```python
{
    "id": self.plugin_id,
    "version": self.plugin_version,
    "name": self.plugin_name or self.plugin_id,
    "description": self.plugin_description,
    "author": self.plugin_author,
    "tags": self.plugin_tags,
    "capabilities": self.plugin_capabilities,
}
```

---

## PluginContext

Execution context for B-OS plugins.

```python
from bos_plugin_sdk import PluginContext
```

### Constructor

```python
PluginContext(
    plugin_id: str = "",
    workspace: str = "",
    workspace_path: str = "",
    config: dict[str, Any] | None = None,
    metadata: dict[str, Any] | None = None,
    services: dict[str, Any] | None = None
)
```

**Parameters:**
- `plugin_id` - ID of the executing plugin
- `workspace` / `workspace_path` - Path to current workspace
- `config` - Configuration dictionary
- `metadata` - Execution metadata (tenant, user, etc.)
- `services` - Available B-OS services

### Properties

#### environment

```python
@property
def environment(self) -> dict[str, Any]
```

Get system environment information.

**Returns:**
```python
{
    "timestamp": 1234567890.0,
    "os": "darwin",
    "python_version": "3.12.0",
    "arch": "arm64",
}
```

### Methods

#### get_config

```python
def get_config(self, key: str, default: Any = None) -> Any
```

Get a configuration value.

**Parameters:**
- `key` - Configuration key
- `default` - Default value if key not found

**Example:**
```python
timeout = context.get_config("timeout", 30)
```

#### get_metadata

```python
def get_metadata(self, key: str, default: Any = None) -> Any
```

Get metadata value.

**Parameters:**
- `key` - Metadata key
- `default` - Default value if key not found

**Example:**
```python
user_id = context.get_metadata("user_id")
```

#### get_service

```python
def get_service(self, name: str) -> Any
```

Get a B-OS service by name.

**Parameters:**
- `name` - Service name

**Returns:**
- Service instance or `None` if not found

**Example:**
```python
memory = context.get_service("memory")
if memory:
    memory.store("key", "value")
```

---

## Exceptions

### PluginError

Base exception for plugin-related errors.

```python
from bos_plugin_sdk.exceptions import PluginError

raise PluginError("Something went wrong")
```

### ConfigurationError

Raised when plugin configuration is invalid.

```python
from bos_plugin_sdk.exceptions import ConfigurationError

def configure(self, config):
    if "api_key" not in config:
        raise ConfigurationError("api_key is required")
```

### ExecutionError

Raised when plugin execution fails.

```python
from bos_plugin_sdk.exceptions import ExecutionError

def execute(self, action):
    try:
        result = self._call_api()
    except Exception as e:
        raise ExecutionError(f"API call failed: {e}")
```

---

## Best Practices

### Plugin Structure

```python
from __future__ import annotations

from typing import Any

from bos_plugin_sdk import BosPlugin


class MyPlugin(BosPlugin):
    """Short description of the plugin."""

    plugin_id = "my-plugin"
    plugin_version = "1.0.0"
    plugin_name = "My Plugin"
    plugin_description = "What this plugin does"
    plugin_author = "Your Name"
    plugin_tags = ["integration", "api"]

    def __init__(self):
        super().__init__()
        self._client = None

    def configure(self, config: dict[str, Any]) -> None:
        """Initialize with configuration."""
        self._client = APIClient(config["api_key"])

    def execute(self, action: str, **kwargs) -> dict[str, Any]:
        """Execute actions."""
        if self._client is None:
            return {"status": "error", "error": "Not configured"}

        actions = {
            "get": self._handle_get,
            "post": self._handle_post,
        }

        handler = actions.get(action)
        if not handler:
            return {"status": "error", "error": f"Unknown action: {action}"}

        try:
            return handler(**kwargs)
        except Exception as e:
            return {"status": "error", "error": str(e)}

    def health_check(self) -> dict[str, Any]:
        """Check plugin health."""
        health = super().health_check()
        if self._client:
            try:
                self._client.ping()
                health["api"] = "connected"
            except Exception as e:
                health["status"] = "degraded"
                health["api"] = str(e)
        return health

    def _handle_get(self, endpoint: str) -> dict[str, Any]:
        """Handle GET request."""
        data = self._client.get(endpoint)
        return {"status": "success", "data": data}

    def _handle_post(self, endpoint: str, data: dict) -> dict[str, Any]:
        """Handle POST request."""
        result = self._client.post(endpoint, data)
        return {"status": "success", "result": result}
```

### Error Handling

Always return structured error responses:

```python
# Good
return {"status": "error", "error": "API key not configured"}

# Bad
raise Exception("API key not configured")
```

### Async Support

For async plugins, use the async-compatible base:

```python
from bos_plugin_sdk import AsyncBosPlugin

class MyAsyncPlugin(AsyncBosPlugin):
    async def execute(self, action: str, **kwargs) -> dict[str, Any]:
        result = await self._async_call()
        return {"status": "success", "result": result}
```

---

## Version History

### 1.0.0 (Current)

- Initial release
- BosPlugin base class
- PluginContext
- CLI with init, test, validate, build commands
