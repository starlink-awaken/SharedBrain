---
Type: Document
Status: ACTIVE
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-LG01-01_meta_rules.md
---
# Synapse Plugin Specification v1.0

---
Type: Specification
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Layer: L2-Law
Summary: Defines the SynapsePlugin interface contract, lifecycle, metadata schema, and sandbox execution model for B-OS extensibility.
Tags:
  - plugin
  - extensibility
  - sandbox
  - m5
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---

## Overview

SynapsePlugins extend B-OS with new capabilities. Each plugin is a Python package
installed in `~/.sharedbrain/plugins/<plugin-name>/` with an `__init__.py` exposing
a `plugin_class` attribute pointing to a `SynapsePlugin` subclass.

Plugins are loaded dynamically at runtime by `PluginLoader` and executed in
isolated subprocesses via `PluginSandbox` to ensure fault isolation and resource
limits enforcement.

---

## Interface Contract

### Required

- `name: str` — unique plugin identifier (kebab-case, e.g. `web-search`)
- `version: str` — semver string (e.g. `1.0.0`)
- `description: str` — human-readable one-liner
- `async def execute(task: dict) -> dict` — main entry point; called per task
- `async def init(config: dict) -> None` — called once on plugin load

### Optional

- `async def cleanup() -> None` — called on plugin unload (graceful teardown)
- `eu_cost_per_call: float = 0.1` — EU units deducted per `execute()` call
- `capabilities: list[str]` — capability identifiers, e.g. `["web_search", "file_read"]`
- `requires_network: bool = False` — declares network access requirement

---

## Task Schema

`execute()` receives a task dict:

```json
{
  "task_id": "uuid-string",
  "action": "string",
  "payload": {},
  "worker_context": {}
}
```

`execute()` must return a result dict:

```json
{
  "success": true,
  "output": "<any JSON-serializable value>",
  "error": null,
  "eu_consumed": 0.1
}
```

On failure, `success` must be `false` and `error` must be a non-empty string.

---

## Metadata File

Each plugin directory must include a `plugin.yaml`:

```yaml
name: my-plugin
version: 1.0.0
description: "Does something useful"
author: "Author Name"
capabilities: []
eu_cost_per_call: 0.1
requires_network: false
```

All fields except `author`, `capabilities`, and `requires_network` are **required**.

---

## Directory Layout

```
~/.sharedbrain/plugins/
└── my-plugin/
    ├── plugin.yaml       # metadata (required)
    ├── __init__.py       # exposes plugin_class = MyPlugin
    └── ...               # additional modules
```

Alternatively, plugins can reside in `config/plugins/` at the project root for local
development (previously `plugins/` at project root; moved to `config/plugins/` in P9 reorganization).

---

## Lifecycle

```
PluginLoader.load(name)
  └─ _load_from_path(dir)
       ├─ read plugin.yaml → PluginMetadata
       ├─ importlib load __init__.py
       ├─ instantiate plugin_class()
       └─ (async) plugin.init(config)

PluginSandbox.run(name, task)
  ├─ write task → temp JSON
  ├─ spawn: python3 -m nucleus.interfaces._plugin_runner <name> <task_file>
  ├─ wait with timeout (default 30 s); SIGKILL on exceed
  └─ parse stdout → result dict

PluginLoader.unload(name)
  └─ (async) plugin.cleanup()
```

---

## Sandbox Constraints

| Parameter          | Default | Notes                            |
|--------------------|---------|----------------------------------|
| `timeout_seconds`  | 30.0    | Wall-clock per `execute()` call  |
| `max_eu_cost`      | 10.0    | Max EU per sandbox invocation    |
| `allow_network`    | `true`  | Set `false` for air-gapped runs  |
| `memory_limit_mb`  | 256     | Best-effort; informational only  |

Subprocess stdout must be valid JSON. Anything written to stderr is captured for
logging but does not affect the result.

---

## Error Handling

- `ImportError` in the subprocess runner → result `{success: false, error: "ImportError: ..."}`
- Timeout exceeded → result `{success: false, error: "timeout after Xs"}`
- Non-zero exit code with empty stdout → result `{success: false, error: "runner exited <N>"}`
- Invalid JSON stdout → result `{success: false, error: "invalid JSON from runner"}`

---

## CLI Commands

```bash
bos plugin list                    # list all installed plugins
bos plugin install <path-or-url>   # install plugin from directory or URL
bos plugin remove <name>           # uninstall plugin
bos plugin info <name>             # show plugin metadata
```

---

## Versioning

This specification follows semver. Breaking changes to the interface contract
require a major version bump and a migration notice in `L2-Law/rules/`.
